#!/usr/bin/env python3
"""
MCP server exposing Ollama web_search, web_fetch, and chat capabilities with Qwen3-coder.

This server provides:
1. Web search capabilities using Ollama's hosted search API
2. Web page fetching for specific URLs
3. Chat completion using qwen3-coder:480b-cloud (cloud) or qwen3:4b (local fallback)
4. Model availability checking and automatic fallback

Environment:
- OLLAMA_API_KEY (optional): If set, enables cloud models and web search/fetch
- OLLAMA_HOST (optional): Ollama server host (default: http://localhost:11434)
"""

from __future__ import annotations

import asyncio
import os
import logging
from typing import Any, Dict, List, Optional

from ollama import Client, ResponseError

try:
    # Preferred high-level API (if available)
    from mcp.server.fastmcp import FastMCP  # type: ignore
    _FASTMCP_AVAILABLE = True
except Exception:
    _FASTMCP_AVAILABLE = False

if not _FASTMCP_AVAILABLE:
    # Fallback to the low-level stdio server API
    from mcp.server import Server  # type: ignore
    from mcp.server.stdio import stdio_server  # type: ignore

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Ollama client
ollama_host = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
client = Client(host=ollama_host)

# Model configuration with fallback strategy
CLOUD_MODEL = "qwen3-coder:480b-cloud"
LOCAL_FALLBACK_MODELS = [
    "qwen3:4b",
    "qwen3:7b", 
    "qwen3:14b",
    "qwen2.5-coder:7b",
    "qwen2.5-coder:3b",
    "qwen2.5-coder:1.5b",
    # Add currently available models as additional fallbacks
    "llama3.1:8b",
    "svelte-dev-llama:latest",
    "tinyllama:latest"
]

class ModelManager:
    def __init__(self):
        self.available_model: Optional[str] = None
        self.cloud_available = False
        self.api_key_available = bool(os.getenv('OLLAMA_API_KEY'))
        
    async def initialize(self):
        """Initialize and find the best available model."""
        if self.api_key_available:
            # Try cloud model first
            if await self._check_model_availability(CLOUD_MODEL):
                self.available_model = CLOUD_MODEL
                self.cloud_available = True
                logger.info(f"Using cloud model: {CLOUD_MODEL}")
                return
        
        # Fall back to local models
        for model in LOCAL_FALLBACK_MODELS:
            if await self._check_model_availability(model):
                self.available_model = model
                logger.info(f"Using local model: {model}")
                return
        
        # If no models are available, use the first fallback anyway
        # (Ollama will auto-pull if needed)
        self.available_model = LOCAL_FALLBACK_MODELS[0]
        logger.warning(f"No models found, will try to use: {self.available_model}")
    
    async def _check_model_availability(self, model_name: str) -> bool:
        """Check if a model is available locally or in cloud."""
        try:
            # For cloud models, just check if we have an API key
            if model_name.endswith("-cloud"):
                return self.api_key_available
            
            # Check local models
            models = await asyncio.to_thread(client.list)
            available_models = []
            
            # Handle different response formats
            if hasattr(models, 'models'):
                available_models = [getattr(m, 'name', str(m)) for m in models.models]
            elif hasattr(models, 'model_dump'):
                model_dict = models.model_dump()
                if 'models' in model_dict:
                    available_models = [m.get('name', str(m)) for m in model_dict['models']]
            else:
                # Fallback: try to convert to dict
                model_dict = dict(models) if models else {}
                available_models = [m.get('name', str(m)) for m in model_dict.get('models', [])]
            
            logger.debug(f"Available models: {available_models}")
            logger.debug(f"Checking for model: {model_name}")
            
            # Check for exact match or partial match
            for available in available_models:
                if (model_name == available or 
                    model_name in available or 
                    available.startswith(model_name.split(':')[0])):
                    logger.debug(f"Model match found: {available}")
                    return True
                
            return False
        except Exception as e:
            logger.debug(f"Error checking model {model_name}: {e}")
            return False

# Initialize model manager
model_manager = ModelManager()

def _web_search_impl(query: str, max_results: int = 3) -> Dict[str, Any]:
    """Implementation of web search using Ollama's API."""
    if not model_manager.api_key_available:
        raise ValueError("Web search requires OLLAMA_API_KEY environment variable")
    
    try:
        res = client.web_search(query=query, max_results=max_results)
        return res.model_dump()
    except Exception as e:
        logger.error(f"Web search failed: {e}")
        raise

def _web_fetch_impl(url: str) -> Dict[str, Any]:
    """Implementation of web page fetching using Ollama's API."""
    if not model_manager.api_key_available:
        raise ValueError("Web fetch requires OLLAMA_API_KEY environment variable")
    
    try:
        res = client.web_fetch(url=url)
        return res.model_dump()
    except Exception as e:
        logger.error(f"Web fetch failed: {e}")
        raise

def _chat_impl(
    messages: List[Dict[str, Any]], 
    model: Optional[str] = None,
    stream: bool = False,
    **kwargs
) -> Dict[str, Any]:
    """Implementation of chat completion using available Ollama model."""
    if not model_manager.available_model:
        raise ValueError("No Ollama model available")
    
    use_model = model or model_manager.available_model
    
    # Filter out unsupported parameters for Ollama
    supported_params = ['tools', 'format', 'options', 'keep_alive']
    chat_kwargs = {}
    
    # Handle temperature parameter specifically
    if 'temperature' in kwargs:
        if 'options' not in chat_kwargs:
            chat_kwargs['options'] = {}
        chat_kwargs['options']['temperature'] = kwargs['temperature']
    
    # Handle max_tokens parameter  
    if 'max_tokens' in kwargs:
        if 'options' not in chat_kwargs:
            chat_kwargs['options'] = {}
        chat_kwargs['options']['num_predict'] = kwargs['max_tokens']
    
    # Add other supported parameters
    for param in supported_params:
        if param in kwargs:
            chat_kwargs[param] = kwargs[param]
    
    try:
        response = client.chat(
            model=use_model,
            messages=messages,
            stream=stream,
            **chat_kwargs
        )
        
        if hasattr(response, 'model_dump'):
            return response.model_dump()
        else:
            # Handle streaming or different response types
            return {"message": response}
    except ResponseError as e:
        if "not found" in str(e).lower() and use_model in LOCAL_FALLBACK_MODELS:
            # Try to pull the model automatically
            logger.info(f"Model {use_model} not found, attempting to pull...")
            try:
                client.pull(use_model)
                response = client.chat(
                    model=use_model,
                    messages=messages,
                    stream=stream,
                    **chat_kwargs
                )
                if hasattr(response, 'model_dump'):
                    return response.model_dump()
                else:
                    return {"message": response}
            except Exception as pull_error:
                logger.error(f"Failed to pull model {use_model}: {pull_error}")
                raise
        else:
            logger.error(f"Chat completion failed: {e}")
            raise

def _get_available_models_impl() -> Dict[str, Any]:
    """Get list of available models and current configuration."""
    try:
        models_response = client.list()
        local_models = []
        
        # Handle different response formats
        if hasattr(models_response, 'models'):
            local_models = [getattr(m, 'name', str(m)) for m in models_response.models]
        elif hasattr(models_response, 'model_dump'):
            model_dict = models_response.model_dump()
            if 'models' in model_dict:
                local_models = [m.get('name', str(m)) for m in model_dict['models']]
        else:
            # Fallback: try to convert to dict
            model_dict = dict(models_response) if models_response else {}
            local_models = [m.get('name', str(m)) for m in model_dict.get('models', [])]
        
        return {
            "current_model": model_manager.available_model,
            "cloud_available": model_manager.cloud_available,
            "api_key_available": model_manager.api_key_available,
            "local_models": local_models,
            "cloud_model": CLOUD_MODEL,
            "fallback_models": LOCAL_FALLBACK_MODELS
        }
    except Exception as e:
        logger.error(f"Failed to get models: {e}")
        return {
            "current_model": model_manager.available_model,
            "cloud_available": model_manager.cloud_available,
            "api_key_available": model_manager.api_key_available,
            "error": str(e)
        }

if _FASTMCP_AVAILABLE:
    app = FastMCP('ollama-qwen-mcp')

    @app.tool()
    def web_search(query: str, max_results: int = 3) -> Dict[str, Any]:
        """
        Perform a web search using Ollama's hosted search API.
        
        Requires OLLAMA_API_KEY environment variable to be set.

        Args:
            query: The search query to run.
            max_results: Maximum results to return (default: 3, max: 20).

        Returns:
            JSON-serializable dict with search results including titles, URLs, and content snippets.
        """
        return _web_search_impl(query=query, max_results=max_results)

    @app.tool()
    def web_fetch(url: str) -> Dict[str, Any]:
        """
        Fetch the content of a web page for the provided URL.
        
        Requires OLLAMA_API_KEY environment variable to be set.

        Args:
            url: The absolute URL to fetch.

        Returns:
            JSON-serializable dict with page title, content, and links.
        """
        return _web_fetch_impl(url=url)

    @app.tool()
    def chat_completion(
        messages: List[Dict[str, Any]], 
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate a chat completion using Qwen3-coder (cloud preferred, local fallback).

        Args:
            messages: List of message objects with 'role' and 'content' keys.
            model: Optional model override (default: auto-selected best available).
            temperature: Sampling temperature (0.0 to 2.0, default: 0.7).
            max_tokens: Maximum tokens to generate.
            **kwargs: Additional parameters for the chat API.

        Returns:
            JSON-serializable dict with the model response.
        """
        chat_kwargs = {"temperature": temperature, **kwargs}
        if max_tokens:
            chat_kwargs["max_tokens"] = max_tokens
            
        return _chat_impl(messages=messages, model=model, **chat_kwargs)

    @app.tool()
    def get_available_models() -> Dict[str, Any]:
        """
        Get information about available models and current configuration.

        Returns:
            JSON-serializable dict with model availability information.
        """
        return _get_available_models_impl()

    @app.tool() 
    def search_and_chat(
        query: str, 
        search_results: int = 3,
        model: Optional[str] = None,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        Perform web search and then generate a response based on the search results.
        
        This is a convenience tool that combines web_search and chat_completion.
        Requires OLLAMA_API_KEY environment variable to be set for web search.

        Args:
            query: The search query and question to answer.
            search_results: Number of search results to include (default: 3).
            model: Optional model override.
            temperature: Sampling temperature for chat completion.

        Returns:
            JSON-serializable dict with search results and AI response.
        """
        try:
            # Perform web search
            search_response = _web_search_impl(query=query, max_results=search_results)
            
            # Prepare context for chat
            search_context = ""
            if search_response.get('results'):
                search_context = "\n\n".join([
                    f"Title: {result.get('title', 'N/A')}\n"
                    f"URL: {result.get('url', 'N/A')}\n" 
                    f"Content: {result.get('content', 'N/A')}"
                    for result in search_response['results']
                ])
            
            # Generate chat response
            messages = [
                {
                    "role": "system", 
                    "content": "You are a helpful AI assistant. Use the following web search results to answer the user's question. Provide accurate information based on the search results and cite sources when possible."
                },
                {
                    "role": "user",
                    "content": f"Question: {query}\n\nWeb Search Results:\n{search_context}"
                }
            ]
            
            chat_response = _chat_impl(messages=messages, model=model, temperature=temperature)
            
            return {
                "search_results": search_response,
                "chat_response": chat_response,
                "query": query
            }
            
        except Exception as e:
            logger.error(f"Search and chat failed: {e}")
            return {
                "error": str(e),
                "query": query
            }

def main():
    """Entry point for the MCP server."""
    if _FASTMCP_AVAILABLE:
        # Initialize model manager before running
        asyncio.run(model_manager.initialize())
        app.run()
    else:
        # Fallback implementation using low-level MCP API
        server = Server('ollama-qwen-mcp')  # type: ignore[name-defined]

        @server.tool()  # type: ignore[attr-defined]
        async def web_search(query: str, max_results: int = 3) -> Dict[str, Any]:
            """Perform a web search using Ollama's hosted search API."""
            return await asyncio.to_thread(_web_search_impl, query, max_results)

        @server.tool()  # type: ignore[attr-defined] 
        async def web_fetch(url: str) -> Dict[str, Any]:
            """Fetch the content of a web page for the provided URL."""
            return await asyncio.to_thread(_web_fetch_impl, url)

        @server.tool()  # type: ignore[attr-defined]
        async def chat_completion(
            messages: List[Dict[str, Any]], 
            model: Optional[str] = None,
            **kwargs
        ) -> Dict[str, Any]:
            """Generate a chat completion using available Ollama model."""
            return await asyncio.to_thread(_chat_impl, messages, model, **kwargs)

        @server.tool()  # type: ignore[attr-defined]
        async def get_available_models() -> Dict[str, Any]:
            """Get information about available models."""
            return await asyncio.to_thread(_get_available_models_impl)

        async def _main() -> None:
            # Initialize model manager
            await model_manager.initialize()
            
            async with stdio_server() as (read, write):  # type: ignore[name-defined]
                await server.run(read, write)  # type: ignore[attr-defined]
        
        asyncio.run(_main())


if __name__ == '__main__':
    main()