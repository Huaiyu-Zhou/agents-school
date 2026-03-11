#!/usr/bin/env python3
"""
Test DeepSeek API connectivity
"""
import os
import sys
import json

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'generative_agents', 'reverie', 'backend_server'))

from utils import openai_api_key

def test_deepseek_direct():
    """Test DeepSeek API with direct curl command"""
    import subprocess
    
    curl_command = [
        'curl', 'https://api.deepseek.com/v1/chat/completions',
        '-H', f'Authorization: Bearer {openai_api_key}',
        '-H', 'Content-Type: application/json',
        '-d', '{"model": "deepseek-chat", "messages": [{"role": "user", "content": "Hello"}]}'
    ]
    
    print(f"Testing DeepSeek API with key: {openai_api_key[:10]}...")
    try:
        result = subprocess.run(curl_command, capture_output=True, text=True, timeout=30)
        print(f"Status: {result.returncode}")
        print(f"Response: {result.stdout[:200]}")
        
        if result.returncode == 0:
            response = json.loads(result.stdout)
            print(f"✓ API test successful: {response.get('choices', [{}])[0].get('message', {}).get('content', 'No content')[:50]}...")
            return True
        else:
            print(f"✗ API test failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ API test error: {e}")
        return False

def test_gpt_structure():
    """Test GPT structure module"""
    from persona.prompt_template.gpt_structure import ChatGPT_single_request
    
    print("Testing gpt_structure.ChatGPT_single_request...")
    try:
        response = ChatGPT_single_request("Say 'Hello' in Chinese.")
        print(f"✓ GPT structure test: {response[:100]}...")
        return True
    except Exception as e:
        print(f"✗ GPT structure error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("DeepSeek API Connectivity Test")
    print("=" * 50)
    
    direct_ok = test_deepseek_direct()
    gpt_ok = test_gpt_structure()
    
    print("\n" + "=" * 50)
    print("Summary:")
    print(f"  Direct API test: {'✓ PASS' if direct_ok else '✗ FAIL'}")
    print(f"  GPT structure test: {'✓ PASS' if gpt_ok else '✗ FAIL'}")
    print("=" * 50)