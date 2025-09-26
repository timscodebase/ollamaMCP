#!/usr/bin/env python3
"""
Diagnostic script to help troubleshoot Cursor MCP setup issues.
"""

import os
import json
import subprocess
import platform
from pathlib import Path


def check_cursor_config():
    """Check if Cursor configuration exists and is valid."""
    system = platform.system()
    
    if system == "Darwin":  # macOS
        config_path = Path.home() / "Library/Application Support/Cursor/User/settings.json"
    elif system == "Windows":
        config_path = Path.home() / "AppData/Roaming/Cursor/User/settings.json"
    else:  # Linux
        config_path = Path.home() / ".config/Cursor/User/settings.json"
    
    print(f"🔍 Checking Cursor config at: {config_path}")
    
    if not config_path.exists():
        print("❌ Cursor settings.json not found")
        print(f"   Expected location: {config_path}")
        return False
    
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        if 'mcpServers' not in config:
            print("❌ No 'mcpServers' section found in settings.json")
            return False
        
        mcp_servers = config['mcpServers']
        ollama_server = None
        
        for name, server_config in mcp_servers.items():
            if 'ollama' in name.lower() or 'qwen' in name.lower():
                ollama_server = server_config
                print(f"✅ Found MCP server config: {name}")
                break
        
        if not ollama_server:
            print("❌ No Ollama MCP server config found")
            return False
        
        # Check required fields
        required_fields = ['type', 'command', 'args']
        for field in required_fields:
            if field not in ollama_server:
                print(f"❌ Missing required field: {field}")
                return False
        
        if 'cwd' not in ollama_server:
            print("⚠️  WARNING: 'cwd' field missing - this is often the cause of connection issues")
            return False
        
        cwd_path = Path(ollama_server['cwd'])
        if not cwd_path.exists():
            print(f"❌ Working directory doesn't exist: {cwd_path}")
            return False
        
        print("✅ Cursor configuration looks correct")
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in settings.json: {e}")
        return False
    except Exception as e:
        print(f"❌ Error reading config: {e}")
        return False


def check_project_setup():
    """Check if the project is set up correctly."""
    project_dir = Path(__file__).parent
    print(f"\n🔍 Checking project setup in: {project_dir}")
    
    # Check if we're in the right directory
    pyproject = project_dir / "pyproject.toml"
    if not pyproject.exists():
        print("❌ pyproject.toml not found - wrong directory?")
        return False
    
    # Check if server module exists
    server_module = project_dir / "ollamamcp" / "server.py"
    if not server_module.exists():
        print("❌ ollamamcp/server.py not found")
        return False
    
    # Check if uv is available
    try:
        result = subprocess.run(['uv', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ uv found: {result.stdout.strip()}")
        else:
            print("❌ uv command failed")
            return False
    except FileNotFoundError:
        print("❌ uv not found - install with: curl -LsSf https://astral.sh/uv/install.sh | sh")
        return False
    
    # Test if server can be imported
    try:
        import ollamamcp.server
        print("✅ Server module can be imported")
    except ImportError as e:
        print(f"❌ Cannot import server module: {e}")
        return False
    
    print("✅ Project setup looks correct")
    return True


def check_ollama():
    """Check if Ollama is running."""
    print("\n🔍 Checking Ollama...")
    
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Ollama is running")
            lines = result.stdout.strip().split('\n')
            if len(lines) > 1:  # Has header + models
                print(f"✅ Found {len(lines) - 1} model(s)")
            else:
                print("⚠️  No models installed")
            return True
        else:
            print("❌ Ollama command failed")
            return False
    except FileNotFoundError:
        print("❌ Ollama not found - install from https://ollama.com")
        return False
    except subprocess.TimeoutExpired:
        print("❌ Ollama command timed out")
        return False


def main():
    """Run all diagnostic checks."""
    print("🩺 Cursor MCP Diagnostic Tool\n")
    
    checks = [
        ("Project Setup", check_project_setup),
        ("Ollama Status", check_ollama), 
        ("Cursor Config", check_cursor_config),
    ]
    
    all_passed = True
    for name, check_func in checks:
        try:
            passed = check_func()
            all_passed = all_passed and passed
        except Exception as e:
            print(f"❌ {name} check failed with error: {e}")
            all_passed = False
    
    print(f"\n{'🎉 All checks passed!' if all_passed else '🔧 Some issues found - see above for fixes'}")
    
    if not all_passed:
        print("\n📋 Quick fixes:")
        print("1. Ensure uv is installed and in PATH")
        print("2. Make sure Ollama is running: ollama serve")
        print("3. Add 'cwd' field to Cursor MCP config")
        print("4. Restart Cursor after config changes")
        print("5. Check Cursor Developer Tools (Help → Toggle Developer Tools)")


if __name__ == "__main__":
    main()