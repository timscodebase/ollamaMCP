#!/usr/bin/env python3
"""
Test script for the Ollama MCP server.
"""

import asyncio
import json
import sys
import os

# Add the package to path for testing
sys.path.insert(0, os.path.dirname(__file__))

from ollamamcp.server import model_manager, _get_available_models_impl, _chat_impl


async def test_model_initialization():
    """Test model manager initialization."""
    print("🔧 Testing model manager initialization...")
    await model_manager.initialize()
    
    print(f"✅ Available model: {model_manager.available_model}")
    print(f"   Cloud available: {model_manager.cloud_available}")
    print(f"   API key available: {model_manager.api_key_available}")


def test_get_models():
    """Test getting available models."""
    print("\n📋 Testing get_available_models...")
    try:
        result = _get_available_models_impl()
        print("✅ Models info retrieved:")
        print(f"   Current model: {result.get('current_model')}")
        print(f"   Cloud available: {result.get('cloud_available')}")
        print(f"   API key available: {result.get('api_key_available')}")
        if 'local_models' in result:
            print(f"   Local models count: {len(result['local_models'])}")
    except Exception as e:
        print(f"⚠️  Error getting models: {e}")


def test_chat():
    """Test chat functionality with a simple message."""
    print("\n💬 Testing chat completion...")
    try:
        messages = [
            {"role": "user", "content": "Hello! Can you tell me what you are in one sentence?"}
        ]
        
        result = _chat_impl(messages=messages, temperature=0.7)
        print("✅ Chat completion successful:")
        if 'message' in result and hasattr(result['message'], 'content'):
            print(f"   Response: {result['message'].content[:200]}...")
        elif 'message' in result:
            print(f"   Response: {str(result['message'])[:200]}...")
        else:
            print(f"   Result type: {type(result)}")
            
    except Exception as e:
        print(f"⚠️  Error in chat: {e}")
        print("   This is expected if no Ollama models are available locally.")


async def main():
    """Run all tests."""
    print("🚀 Starting Ollama MCP Server Tests\n")
    
    # Test model initialization
    await test_model_initialization()
    
    # Test model listing
    test_get_models()
    
    # Test chat (might fail if no models available)
    test_chat()
    
    print("\n✨ Tests completed!")
    print("\n📝 Next steps:")
    print("1. If no models are available, run: ollama pull qwen3:4b")
    print("2. Configure Cursor IDE with the provided JSON config")
    print("3. Set OLLAMA_API_KEY for web search capabilities")


if __name__ == "__main__":
    asyncio.run(main())