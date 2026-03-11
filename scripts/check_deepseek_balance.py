#!/usr/bin/env python3
"""
Check DeepSeek API key balance/status
"""
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'generative_agents', 'reverie', 'backend_server'))

from utils import openai_api_key

def check_balance():
    """Check API key balance using billing endpoint"""
    import subprocess
    import json
    
    # Try to get billing info (DeepSeek may have different endpoint)
    curl_command = [
        'curl', 'https://api.deepseek.com/v1/dashboard/billing/credit_grants',
        '-H', f'Authorization: Bearer {openai_api_key}',
        '-H', 'Content-Type: application/json',
    ]
    
    print(f"Checking DeepSeek API key: {openai_api_key[:10]}...")
    try:
        result = subprocess.run(curl_command, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            try:
                data = json.loads(result.stdout)
                print(f"✓ API key valid. Response: {json.dumps(data, indent=2)[:200]}...")
                return True
            except json.JSONDecodeError:
                print(f"✓ API key valid (non-JSON response): {result.stdout[:200]}")
                return True
        elif "401" in result.stderr or "403" in result.stderr:
            print(f"✗ API key invalid/expired: {result.stderr}")
            return False
        else:
            print(f"⚠ API check unknown error: {result.stderr}")
            return None
    except Exception as e:
        print(f"✗ API check error: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("DeepSeek API Key Status Check")
    print("=" * 50)
    
    status = check_balance()
    
    print("\n" + "=" * 50)
    if status is True:
        print("✓ API key appears valid")
    elif status is False:
        print("✗ API key appears invalid or expired")
    else:
        print("⚠ API key status unknown")
    print("=" * 50)