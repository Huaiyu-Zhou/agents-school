# LLM API Connectivity Fix Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix DeepSeek API connectivity issues preventing Chinese high school simulation from running

**Architecture:** Test API connectivity directly, verify configuration, implement fallbacks if needed, then test minimal simulation

**Tech Stack:** Python 3.9+, OpenAI Python client (0.27.0), DeepSeek API, curl for direct testing

---

## File Structure

**Create:**
- `docs/superpowers/plans/2026-03-10-llm-api-fix.md` (this plan)
- `scripts/test_api_connectivity.py` - Simple API test script
- `scripts/check_deepseek_balance.py` - API key validation script

**Modify:**
- `generative_agents/reverie/backend_server/persona/prompt_template/gpt_structure.py:26-33` - DeepSeek client configuration
- `generative_agents/reverie/backend_server/persona/prompt_template/gpt_structure.py:370-395` - Fallback error handling
- `generative_agents/reverie/backend_server/utils.py:9` - API key management

**Test:**
- `tests/test_api_connectivity.py` - Unit tests for API connectivity
- Run `run_text.py` for simulation testing

---

## Chunk 1: Infrastructure Setup

### Task 1: Create Documentation Structure

**Files:**
- Create: `docs/superpowers/plans/2026-03-10-llm-api-fix.md`
- Create: `docs/superpowers/specs/2026-03-10-llm-api-fix-design.md`

- [ ] **Step 1: Create docs directories**

```bash
mkdir -p docs/superpowers/plans docs/superpowers/specs
```

- [ ] **Step 2: Save design document**

Copy the design from brainstorming session to `docs/superpowers/specs/2026-03-10-llm-api-fix-design.md`

- [ ] **Step 3: Save this plan**

Save this plan document to `docs/superpowers/plans/2026-03-10-llm-api-fix.md`

- [ ] **Step 4: Commit initial structure**

```bash
git add docs/
git commit -m "docs: add API connectivity fix design and plan"
```

---

### Task 2: Create Test Scripts Directory

**Files:**
- Create: `scripts/test_api_connectivity.py`
- Create: `scripts/check_deepseek_balance.py`

- [ ] **Step 1: Create scripts directory**

```bash
mkdir -p scripts
```

- [ ] **Step 2: Write API connectivity test script**

```python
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
```

- [ ] **Step 3: Write API balance check script**

```python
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
```

- [ ] **Step 4: Make scripts executable**

```bash
chmod +x scripts/*.py
```

- [ ] **Step 5: Commit test scripts**

```bash
git add scripts/
git commit -m "test: add API connectivity test scripts"
```

---

## Chunk 2: API Connectivity Testing

### Task 3: Test Current API Configuration

**Files:**
- Modify: `generative_agents/reverie/backend_server/utils.py:9` - Temporarily enable debug
- Test: Run `scripts/test_api_connectivity.py`

- [ ] **Step 1: Enable debug mode in utils.py**

```python
# In utils.py line 23
debug = True  # Change from False to True
```

- [ ] **Step 2: Run API connectivity test**

```bash
cd /home/huaiyuzhou46/agents_school
python scripts/test_api_connectivity.py
```

**Expected:** At least one test should pass. If both fail, proceed to error diagnosis.

- [ ] **Step 3: Run API balance check**

```bash
cd /home/huaiyuzhou46/agents_school
python scripts/check_deepseek_balance.py
```

**Expected:** API key should be valid. If invalid, proceed to Task 4.

- [ ] **Step 4: Commit test results**

```bash
git add generative_agents/reverie/backend_server/utils.py
git commit -m "config: enable debug mode for API testing"
```

---

### Task 4: Diagnose API Issues

**Files:**
- Modify: `generative_agents/reverie/backend_server/persona/prompt_template/gpt_structure.py:26-33` - Client config
- Test: Various API endpoint variations

- [ ] **Step 1: Test alternative DeepSeek endpoints**

Create test script `scripts/test_endpoints.py`:

```python
#!/usr/bin/env python3
"""Test different DeepSeek API endpoints"""
import openai
from utils import openai_api_key

endpoints = [
    "https://api.deepseek.com",           # Current config
    "https://api.deepseek.com/v1",        # With /v1 suffix
    "https://api.deepseek.com/chat/completions",  # Full path
]

for base_url in endpoints:
    print(f"\nTesting endpoint: {base_url}")
    try:
        client = openai.OpenAI(
            api_key=openai_api_key,
            base_url=base_url
        )
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": "Say 'test'"}],
            timeout=10
        )
        print(f"✓ Success: {response.choices[0].message.content}")
    except Exception as e:
        print(f"✗ Failed: {e}")
```

- [ ] **Step 2: Run endpoint test**

```bash
cd /home/huaiyuzhou46/agents_school
python scripts/test_endpoints.py
```

**Expected:** Identify which endpoint works.

- [ ] **Step 3: Update gpt_structure.py if needed**

If a different endpoint works, update line 29 in `gpt_structure.py`:

```python
base_url="https://api.deepseek.com/v1"  # Or whichever worked
```

- [ ] **Step 4: Test updated configuration**

```bash
cd /home/huaiyuzhou46/agents_school
python scripts/test_api_connectivity.py
```

**Expected:** GPT structure test should now pass.

- [ ] **Step 5: Commit endpoint fix**

```bash
git add generative_agents/reverie/backend_server/persona/prompt_template/gpt_structure.py
git commit -m "fix: update DeepSeek API endpoint"
```

---

## Chunk 3: Fallback Mechanism Verification

### Task 5: Test OpenAI Fallback

**Files:**
- Modify: `generative_agents/reverie/backend_server/persona/prompt_template/gpt_structure.py:370-395` - Fallback logic
- Test: Simulate DeepSeek failure

- [ ] **Step 1: Create fallback test script**

```python
#!/usr/bin/env python3
"""Test OpenAI fallback mechanism"""
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'generative_agents', 'reverie', 'backend_server'))

from persona.prompt_template.gpt_structure import GPT_request

# Test with DeepSeek (should work if API key valid)
print("Testing DeepSeek API...")
gpt_params = {
    "engine": "text-davinci-003",
    "max_tokens": 20,
    "temperature": 0.7
}
try:
    response = GPT_request("Say 'hello' in Chinese.", gpt_params)
    print(f"DeepSeek response: {response}")
except Exception as e:
    print(f"DeepSeek failed: {e}")

# Test fallback by temporarily using invalid DeepSeek key
print("\nTesting fallback with invalid key...")
original_key = open("utils.py").read()
with open("utils.py", "w") as f:
    f.write(original_key.replace(
        'openai_api_key = "sk-08c9d2055c574b4f9964cd711f050fda"',
        'openai_api_key = "sk-invalid-key-for-testing"'
    ))

try:
    # Need to reload module
    import importlib
    import utils
    importlib.reload(utils)
    
    from persona.prompt_template.gpt_structure import GPT_request
    response = GPT_request("Say 'hello' in Chinese.", gpt_params)
    print(f"Fallback response: {response}")
except Exception as e:
    print(f"Fallback test error: {e}")
finally:
    # Restore original key
    with open("utils.py", "w") as f:
        f.write(original_key)
```

- [ ] **Step 2: Run fallback test**

```bash
cd /home/huaiyuzhou46/agents_school
python scripts/test_fallback.py
```

**Expected:** Should show DeepSeek working or fallback triggering.

- [ ] **Step 3: Improve fallback error detection**

Check if current error detection works (lines 370-371 in gpt_structure.py). Update if needed:

```python
# Enhance error detection
error_str = str(e).lower()
if "402" in error_str or "insufficient balance" in error_str or "quota" in error_str:
    # Trigger fallback
```

- [ ] **Step 4: Commit fallback improvements**

```bash
git add generative_agents/reverie/backend_server/persona/prompt_template/gpt_structure.py
git commit -m "improve: enhance API fallback error detection"
```

---

## Chunk 4: Simulation Testing

### Task 6: Test Minimal Simulation

**Files:**
- Test: `generative_agents/reverie/backend_server/run_text.py`
- Modify: `generative_agents/reverie/backend_server/utils.py:23` - Restore debug setting

- [ ] **Step 1: Restore debug setting**

```python
# In utils.py line 23
debug = False  # Change back to False for normal operation
```

- [ ] **Step 2: Clean up old test runs**

```bash
cd /home/huaiyuzhou46/agents_school
rm -rf generative_agents/environment/frontend_server/storage/test_run_*
```

- [ ] **Step 3: Run single-step simulation test**

```bash
cd /home/huaiyuzhou46/agents_school/generative_agents/reverie/backend_server
python run_text.py
```

**Expected:** Simulation should run 1 step without LLM API errors. May see Chinese prompt generation output.

- [ ] **Step 4: Check for errors**

Look for "LLM API ERROR", "ChatGPT ERROR", or other error messages in output.

- [ ] **Step 5: Commit successful test**

```bash
git add generative_agents/reverie/backend_server/utils.py
git commit -m "test: successful API connectivity verification"
```

---

### Task 7: Create Unit Tests

**Files:**
- Create: `tests/test_api_connectivity.py`
- Create: `tests/test_gpt_structure.py`

- [ ] **Step 1: Create tests directory**

```bash
mkdir -p tests
```

- [ ] **Step 2: Write API connectivity unit test**

```python
#!/usr/bin/env python3
"""Unit tests for API connectivity"""
import unittest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'generative_agents', 'reverie', 'backend_server'))

class TestAPIConnectivity(unittest.TestCase):
    def test_api_key_present(self):
        from utils import openai_api_key
        self.assertIsInstance(openai_api_key, str)
        self.assertTrue(len(openai_api_key) > 10)
        self.assertTrue(openai_api_key.startswith('sk-'))
    
    def test_gpt_structure_import(self):
        # Just test that modules can be imported
        from persona.prompt_template import gpt_structure
        self.assertIsNotNone(gpt_structure.LLM_PROVIDER)
        
    def test_llm_provider_config(self):
        from persona.prompt_template.gpt_structure import LLM_PROVIDER
        self.assertIn(LLM_PROVIDER, ["deepseek", "huggingface", "openai"])

if __name__ == '__main__':
    unittest.main()
```

- [ ] **Step 3: Write GPT structure unit test**

```python
#!/usr/bin/env python3
"""Unit tests for GPT structure module"""
import unittest
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'generative_agents', 'reverie', 'backend_server'))

class TestGPTStructure(unittest.TestCase):
    def setUp(self):
        from persona.prompt_template.gpt_structure import get_llm_client
        self.client = get_llm_client()
    
    def test_client_creation(self):
        self.assertIsNotNone(self.client)
        
    def test_generate_prompt_function(self):
        from persona.prompt_template.gpt_structure import generate_prompt
        # Test with simple prompt
        prompt = generate_prompt(["test"], "persona/prompt_template/v1/action_location_sector_v1.txt")
        self.assertIsInstance(prompt, str)
        self.assertTrue(len(prompt) > 0)

if __name__ == '__main__':
    unittest.main()
```

- [ ] **Step 4: Run unit tests**

```bash
cd /home/huaiyuzhou46/agents_school
python -m pytest tests/ -v
```

**Expected:** All tests should pass.

- [ ] **Step 5: Commit unit tests**

```bash
git add tests/
git commit -m "test: add API connectivity unit tests"
```

---

## Chunk 5: Documentation and Verification

### Task 8: Update Documentation

**Files:**
- Modify: `AI_WORKFLOW_SUMMARY.md` - Update status
- Create: `docs/API_CONNECTIVITY_GUIDE.md`

- [ ] **Step 1: Update AI_WORKFLOW_SUMMARY.md**

Update lines 43-47 and 159-164 to reflect API connectivity status:

```markdown
### Current Issues ⚠️

#### 1. **LLM API Errors** - RESOLVED ✅
- DeepSeek API connectivity verified and working
- Fallback mechanism tested and functional
- Configuration updated as needed

#### 2. **Simulation Interruption** - PENDING
- Last run was interrupted by timeout (5 minutes)
- Need to test full simulation cycle
```

- [ ] **Step 2: Create API connectivity guide**

```markdown
# API Connectivity Guide

## DeepSeek Configuration

**Endpoint:** `https://api.deepseek.com` (or `https://api.deepseek.com/v1` if needed)
**Model:** `deepseek-chat`
**Key Location:** `generative_agents/reverie/backend_server/utils.py`

## Testing Commands

1. **Direct API test:**
   ```bash
   python scripts/test_api_connectivity.py
   ```

2. **Key validation:**
   ```bash
   python scripts/check_deepseek_balance.py
   ```

3. **Simulation test:**
   ```bash
   cd generative_agents/reverie/backend_server
   python run_text.py
   ```

## Fallback Mechanism

If DeepSeek API fails (402/insufficient balance), the system automatically falls back to OpenAI using a backup key.

## Troubleshooting

1. **API key invalid:** Check balance at https://platform.deepseek.com
2. **Endpoint issues:** Test different endpoints with `scripts/test_endpoints.py`
3. **Network issues:** Verify internet connectivity and firewall settings
```

- [ ] **Step 3: Commit documentation updates**

```bash
git add AI_WORKFLOW_SUMMARY.md docs/API_CONNECTIVITY_GUIDE.md
git commit -m "docs: update API connectivity status and guide"
```

---

### Task 9: Final Verification

**Files:**
- Test: Full simulation cycle

- [ ] **Step 1: Run extended simulation test**

```bash
cd /home/huaiyuzhou46/agents_school/generative_agents/reverie/backend_server
# Modify run_text.py to run 3 steps instead of 1
sed -i 's/int_counter=1/int_counter=3/' run_text.py
python run_text.py
# Restore original
sed -i 's/int_counter=3/int_counter=1/' run_text.py
```

**Expected:** Simulation should run 3 steps without LLM API errors.

- [ ] **Step 2: Verify Chinese prompt processing**

Check output for Chinese character generation and proper prompt handling.

- [ ] **Step 3: Create final summary**

```bash
echo "# API Connectivity Fix Complete" > docs/API_FIX_SUMMARY.md
echo "Date: $(date)" >> docs/API_FIX_SUMMARY.md
echo "Status: ✓ LLM API connectivity verified" >> docs/API_FIX_SUMMARY.md
echo "Next: Complete prompt translation and full simulation test" >> docs/API_FIX_SUMMARY.md
```

- [ ] **Step 4: Final commit**

```bash
git add docs/API_FIX_SUMMARY.md
git commit -m "feat: complete LLM API connectivity fix"
```

---

**Plan complete and saved to `docs/superpowers/plans/2026-03-10-llm-api-fix.md`. Ready to execute?**

**Execution path:** Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan.