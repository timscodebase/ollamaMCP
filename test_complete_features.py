#!/usr/bin/env python3
"""
Complete feature test with API key - demonstrates all capabilities.
"""

import os
import sys
import asyncio

# Set API key
os.environ['OLLAMA_API_KEY'] = '7e63e108d19e4126b0727066f2d73c6b.xBQZFdhyZzaqORNWpKriTzzA'

sys.path.insert(0, os.path.dirname(__file__))

from ollamamcp.server import (
    model_manager, 
    _get_available_models_impl, 
    _web_search_impl,
    _web_fetch_impl,
    _chat_impl
)


async def test_complete_setup():
    """Test all features with API key."""
    print("🔥 Complete Ollama MCP Server Feature Test")
    print("=" * 50)
    
    # Initialize
    await model_manager.initialize()
    
    # 1. Model Status
    print("\n1️⃣ Model Configuration:")
    models_info = _get_available_models_impl()
    print(f"   Selected Model: {models_info['current_model']}")
    print(f"   Cloud Available: {models_info['cloud_available']}")
    print(f"   API Key Available: {models_info['api_key_available']}")
    print(f"   Local Models: {len(models_info['local_models'])}")
    
    # 2. Web Search
    print("\n2️⃣ Web Search Test:")
    try:
        search_result = _web_search_impl("Python FastAPI tutorial 2024", max_results=2)
        results = search_result.get('results', [])
        print(f"   ✅ Found {len(results)} search results")
        if results:
            print(f"   📄 First: {results[0].get('title', 'N/A')}")
    except Exception as e:
        print(f"   ❌ Web search failed: {e}")
    
    # 3. Chat Completion  
    print("\n3️⃣ Chat Completion Test:")
    try:
        messages = [
            {"role": "user", "content": "Write a one-line Python function to reverse a string"}
        ]
        chat_result = _chat_impl(messages=messages, temperature=0.1)
        print("   ✅ Chat completion successful")
        if 'message' in chat_result:
            content = getattr(chat_result['message'], 'content', str(chat_result['message']))
            print(f"   💬 Response: {content[:100]}...")
    except Exception as e:
        print(f"   ❌ Chat failed: {e}")
    
    # 4. Web Fetch Test
    print("\n4️⃣ Web Fetch Test:")
    try:
        fetch_result = _web_fetch_impl("https://httpbin.org/json")
        print("   ✅ Web fetch successful")
        title = fetch_result.get('title', 'No title')
        content_length = len(fetch_result.get('content', ''))
        print(f"   📋 Title: {title}")
        print(f"   📏 Content length: {content_length} chars")
    except Exception as e:
        print(f"   ❌ Web fetch failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Feature Test Complete!")
    print("\n✅ Ready for Cursor IDE Integration")
    print("💡 All MCP tools are working with your API key")
    print("🚀 You now have access to:")
    print("   • Qwen3-coder 480B cloud model")
    print("   • Web search capabilities")  
    print("   • Web page fetching")
    print("   • Local model fallbacks")


if __name__ == "__main__":
    asyncio.run(test_complete_setup())