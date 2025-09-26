# Setting Up Ollama MCP Server with Cursor IDE

## Quick Start Guide

### 1. Install Dependencies

```bash
# In the project directory
uv sync
```

### 2. Test the Server Works

```bash
# Run diagnostic tool to check everything
uv run python diagnose_cursor.py

# Simple test
uv run python simple_test.py

# Test with API key (web search + cloud model)
OLLAMA_API_KEY=7e63e108d19e4126b0727066f2d73c6b.xBQZFdhyZzaqORNWpKriTzzA uv run python test_with_api.py
```

### 3. Configure Cursor IDE

#### Method 1: Using Settings UI (Recommended)
1. Open Cursor IDE
2. Go to Settings (Cmd/Ctrl + ,)
3. Search for "MCP" 
4. Click "Edit in settings.json" for MCP settings
5. Add this configuration:

```json
{
  "mcpServers": {
    "ollama-qwen-mcp": {
      "type": "stdio",
      "command": "uv",
      "args": ["run", "python", "-m", "ollamamcp.server"],
      "cwd": "/Users/tithos/Dev/Python/ollamaMCP",
      "env": {
        "OLLAMA_API_KEY": "7e63e108d19e4126b0727066f2d73c6b.xBQZFdhyZzaqORNWpKriTzzA",
        "OLLAMA_HOST": "http://localhost:11434"
      }
    }
  }
}
```

#### Method 2: Direct File Edit (Alternative)
If the UI method doesn't work, edit the file directly:

**macOS:** `~/Library/Application Support/Cursor/User/settings.json`
**Windows:** `%APPDATA%\Cursor\User\settings.json`  
**Linux:** `~/.config/Cursor/User/settings.json`

**⚠️ Critical Requirements:**
- The `cwd` field is **REQUIRED** - it must point to your project directory
- Use absolute paths only (no ~ or relative paths)
- On Windows, use forward slashes or escaped backslashes in paths

### 4. Restart Cursor IDE

After adding the configuration, restart Cursor IDE to load the MCP server.

## What You'll Get

With this configuration, you now have access to:

✅ **Qwen3-coder:480b-cloud** - Powerful 480B parameter cloud model for coding
✅ **Web Search** - Search the web for latest information  
✅ **Web Fetch** - Retrieve content from specific URLs
✅ **Local Fallbacks** - Automatic fallback to local models if needed

## Available Features in Cursor

Once configured, you can use natural language commands like:

- **Advanced Code Generation**: "Write a FastAPI endpoint with async database operations"
- **Web Search**: "Search for the latest Python asyncio best practices"  
- **Web Fetch**: "Fetch the content from https://docs.python.org/3/library/asyncio.html"
- **Combined Search & Chat**: "Search for recent FastAPI 0.100+ changes and explain the breaking changes"
- **Code Review**: "Review this code and suggest improvements based on current best practices"

## Troubleshooting

### MCP Server Not Connecting

**1. Check Configuration Location**
Cursor settings can be in different locations:
- **Settings UI:** Preferences → Features → Model Context Protocol → "Edit in settings.json"
- **Direct file:** See paths in Method 2 above

**2. Verify Configuration Syntax**
```bash
# Validate your settings.json syntax
python -m json.tool ~/Library/Application\ Support/Cursor/User/settings.json
```

**3. Check Required Fields**
```json
{
  "mcpServers": {
    "ollama-qwen-mcp": {
      "type": "stdio",                                    ✅ Required
      "command": "uv",                                    ✅ Required  
      "args": ["run", "python", "-m", "ollamamcp.server"], ✅ Required
      "cwd": "/Users/tithos/Dev/Python/ollamaMCP",        ✅ CRITICAL - Must be absolute path
      "env": { ... }                                      ✅ Required for API features
    }
  }
}
```

**4. Test the Configuration**
```bash
# Test if the server starts manually from the correct directory
cd /Users/tithos/Dev/Python/ollamaMCP
uv run python -m ollamamcp.server

# Test with environment variables
OLLAMA_API_KEY=your_key_here uv run python test_with_api.py
```

**5. Common Issues & Fixes**

| Issue | Solution |
|-------|----------|
| "Module not found" | Add `"cwd": "/full/path/to/project"` |
| "Command not found: uv" | Install uv: `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| "No MCP servers" | Restart Cursor completely after config changes |
| "Connection refused" | Ensure Ollama is running: `ollama serve` |
| JSON syntax error | Validate JSON format, check commas and quotes |

### API Key Issues
- Verify the API key in the environment variable
- Test web search: `uv run python -c "from ollamamcp.server import _web_search_impl; print(_web_search_impl('test'))"`

### Model Issues
- Check available models: `ollama list`
- The server automatically falls back to local models if cloud is unavailable

### Debug Steps
1. **Run diagnostics:** `uv run python diagnose_cursor.py`
2. **Check Cursor logs:** Help → Toggle Developer Tools → Console tab
3. **Test server manually:** `uv run python test_with_api.py` 
4. **Verify paths:** Ensure `cwd` points to the project root
5. **Restart Cursor:** Always restart after configuration changes

## Model Priority (With Your Setup)

The server automatically selects models in this order:
1. ✅ `qwen3-coder:480b-cloud` (cloud - **ACTIVE with your API key**)
2. `llama3.1:8b` (local fallback)
3. `svelte-dev-llama:latest` (local fallback)  
4. `tinyllama:latest` (local fallback)

## Testing Individual Components

```bash
# Test model selection
uv run python -c "
import asyncio
from ollamamcp.server import model_manager
async def test(): 
    await model_manager.initialize()
    print(f'Selected: {model_manager.available_model}')
    print(f'Cloud: {model_manager.cloud_available}')
asyncio.run(test())
"

# Test web search
uv run python -c "
import os
os.environ['OLLAMA_API_KEY'] = '7e63e108d19e4126b0727066f2d73c6b.xBQZFdhyZzaqORNWpKriTzzA'
from ollamamcp.server import _web_search_impl
result = _web_search_impl('Python FastAPI latest')
print(f'Found {len(result.get(\"results\", []))} results')
"

# Test chat completion  
uv run python test_chat_cloud.py
```

You're now ready to use the full power of Qwen3-coder with web search in Cursor IDE! 🚀

## Still Not Working? Step-by-Step Checklist

If you're still having issues, follow this exact checklist:

### ✅ Step 1: Verify Everything Works Locally
```bash
cd /Users/tithos/Dev/Python/ollamaMCP
uv run python diagnose_cursor.py
```
All checks should pass except possibly the Cursor config.

### ✅ Step 2: Add Configuration to Cursor
1. Open Cursor IDE
2. Press `Cmd+,` (or go to Cursor → Preferences)
3. In the search box, type "MCP"
4. You should see "Model Context Protocol" section
5. Click "Edit in settings.json" next to "MCP Servers"
6. This opens your settings.json file
7. Add the configuration (replace existing content if needed):

```json
{
  "mcpServers": {
    "ollama-qwen-mcp": {
      "type": "stdio",
      "command": "uv",
      "args": ["run", "python", "-m", "ollamamcp.server"],
      "cwd": "/Users/tithos/Dev/Python/ollamaMCP",
      "env": {
        "OLLAMA_API_KEY": "7e63e108d19e4126b0727066f2d73c6b.xBQZFdhyZzaqORNWpKriTzzA",
        "OLLAMA_HOST": "http://localhost:11434"
      }
    }
  }
}
```

### ✅ Step 3: Save and Restart
1. Save the settings.json file (`Cmd+S`)
2. **Completely quit Cursor** (`Cmd+Q`)
3. **Restart Cursor** 
4. Wait 10-15 seconds for MCP server to initialize

### ✅ Step 4: Verify Connection
1. Open any file in Cursor
2. Start a chat (button in top right or `Cmd+I`)
3. You should see your MCP server listed as available
4. Try: "Search the web for latest Python news"

### ✅ Step 5: Final Verification
```bash
cd /Users/tithos/Dev/Python/ollamaMCP
uv run python diagnose_cursor.py
```
All checks should now pass!

**Need more help?** Check the Cursor Developer Tools:
`Help → Toggle Developer Tools → Console tab` for any error messages.