#!/usr/bin/env python3
"""
Test script with API key to verify web search functionality.
"""

import os
import sys
import asyncio

# Set API key for testing
os.environ['OLLAMA_API_KEY'] = '7e63e108d19e4126b0727066f2d73c6b.xBQZFdhyZzaqORNWpKriTzzA'

# Add package to path
sys.path.insert(0, os.path.dirname(__file__))

from ollamamcp.server import model_manager, _get_available_models_impl, _web_search_impl


async def test_with_api_key():
    """Test functionality with API key."""
    print("🔑 Testing Ollama MCP Server with API Key\n")
    
    # Initialize model manager
    print("🔧 Initializing model manager...")
    await model_manager.initialize()
    
    print(f"✅ Selected model: {model_manager.available_model}")
    print(f"   Cloud available: {model_manager.cloud_available}")
    print(f"   API key available: {model_manager.api_key_available}")
    
    # Test model info
    print("\n📋 Getting model information...")
    models_info = _get_available_models_impl()
    print(f"   Current model: {models_info.get('current_model')}")
    print(f"   Local models: {len(models_info.get('local_models', []))}")
    print(f"   Cloud available: {models_info.get('cloud_available')}")
    
    # Test web search if API key is available
    if model_manager.api_key_available:
        print("\n🔍 Testing web search...")
        try:
            search_result = _web_search_impl("Ollama latest updates", max_results=2)
            print("✅ Web search successful!")
            results = search_result.get('results', [])
            print(f"   Found {len(results)} results")
            if results:
                print(f"   First result: {results[0].get('title', 'No title')}")
        except Exception as e:
            print(f"❌ Web search failed: {e}")
    else:
        print("\n⚠️  No API key detected for web search testing")
    
    print("\n🎯 Setup Complete!")
    print("📌 Your MCP server is ready for Cursor IDE with web search capabilities")


if __name__ == "__main__":
    asyncio.run(test_with_api_key())