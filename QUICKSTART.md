# Quick Start: Ollama MCP Server for Cursor IDE

## 🚀 5-Minute Setup

### 1. Install & Test (2 minutes)
```bash
# In project directory
uv sync
uv run python test_with_api.py
```

### 2. Configure Cursor IDE (2 minutes)  
1. Open Cursor IDE → Settings → Search "MCP"
2. Click "Edit in settings.json" 
3. Add this config:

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

### 3. Restart Cursor IDE (1 minute)

## ✨ You're Ready with Premium Features!

### 🎯 What You Now Have:
- **Qwen3-coder:480b-cloud** (480 billion parameters!)
- **Web Search** (latest information from the web)
- **Web Fetch** (grab content from any URL)
- **Smart Fallbacks** (local models if cloud is down)

### 💡 Try These Advanced Commands in Cursor:
- **"Search for the latest Python asyncio patterns and write me an example"**
- **"Fetch the FastAPI docs and explain dependency injection"**
- **"What are the breaking changes in React 19? Search and summarize"**
- **"Write a production-ready FastAPI app with proper error handling"**

## 🔧 Troubleshooting

**MCP not connecting?**
- Check the `cwd` path matches your project location
- Ensure Ollama is running: `ollama serve`
- Test manually: `uv run python test_with_api.py`

**Want local-only mode?**
- Remove the `OLLAMA_API_KEY` line from config
- Will use local models like `llama3.1:8b`

---
*You now have enterprise-grade AI coding assistance! 🎯*