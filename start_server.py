#!/usr/bin/env python3
"""
Startup script for the Ollama MCP server.
This script helps check dependencies and start the server properly.
"""

import os
import sys
import subprocess
import asyncio


def check_ollama():
    """Check if Ollama is running and has models."""
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Ollama is running")
            models = result.stdout.strip().split('\n')[1:]  # Skip header
            if models and models[0].strip():
                print(f"✅ Found {len(models)} model(s):")
                for model in models[:3]:  # Show first 3 models
                    name = model.split()[0]
                    print(f"   - {name}")
                return True
            else:
                print("⚠️  No models found")
                return False
        else:
            print("❌ Ollama not responding")
            return False
    except subprocess.TimeoutExpired:
        print("❌ Ollama command timed out")
        return False
    except FileNotFoundError:
        print("❌ Ollama not installed or not in PATH")
        return False
    except Exception as e:
        print(f"❌ Error checking Ollama: {e}")
        return False


def check_api_key():
    """Check if API key is available."""
    api_key = os.getenv('OLLAMA_API_KEY')
    if api_key:
        print("✅ OLLAMA_API_KEY found (web search/fetch enabled)")
        return True
    else:
        print("ℹ️  No OLLAMA_API_KEY (local models only)")
        return False


def suggest_setup():
    """Suggest setup steps if needed."""
    print("\n📝 Setup suggestions:")
    print("1. Install Ollama: https://ollama.com/download")
    print("2. Pull a model: ollama pull qwen3:4b")
    print("3. (Optional) Set OLLAMA_API_KEY for web search")
    print("4. Configure Cursor IDE with the MCP config")


def main():
    """Check environment and start server."""
    print("🚀 Ollama MCP Server Startup\n")
    
    # Check environment
    ollama_ok = check_ollama()
    api_key_ok = check_api_key()
    
    if not ollama_ok:
        suggest_setup()
        return 1
    
    print("\n🎯 Starting MCP server...")
    
    # Import and run server
    try:
        from ollamamcp.server import main as server_main
        server_main()
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
        return 0
    except Exception as e:
        print(f"\n❌ Server error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())