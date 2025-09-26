#!/usr/bin/env python3
"""
Test chat completion with cloud model.
"""

import os
import sys
import asyncio

# Set API key
os.environ['OLLAMA_API_KEY'] = '7e63e108d19e4126b0727066f2d73c6b.xBQZFdhyZzaqORNWpKriTzzA'

sys.path.insert(0, os.path.dirname(__file__))

from ollamamcp.server import model_manager, _chat_impl


async def test_cloud_chat():
    """Test chat with cloud model."""
    print("💬 Testing Cloud Model Chat\n")
    
    await model_manager.initialize()
    print(f"Using model: {model_manager.available_model}")
    print(f"Cloud available: {model_manager.cloud_available}")
    
    # Test simple chat
    messages = [
        {"role": "user", "content": "Hello! Please write a simple Python function that adds two numbers."}
    ]
    
    print("\n🤖 Sending message to cloud model...")
    try:
        result = _chat_impl(messages=messages, temperature=0.3)
        print("✅ Chat successful!")
        
        if 'message' in result:
            message = result['message']
            if hasattr(message, 'content'):
                print(f"\nResponse:\n{message.content}")
            else:
                print(f"\nResponse: {message}")
        else:
            print(f"\nResult: {result}")
            
    except Exception as e:
        print(f"❌ Chat failed: {e}")
        print("Note: This might happen if the cloud model needs specific setup")


if __name__ == "__main__":
    asyncio.run(test_cloud_chat())