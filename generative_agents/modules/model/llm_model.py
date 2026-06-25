"""generative_agents.model.llm_model"""

import time
import re
import requests
import hashlib
import threading
from magentic import prompt

# Cache for LLM responses to avoid redundant API calls
_llm_cache = {}
_cache_hits = 0
_cache_misses = 0
_cache_lock = threading.Lock()


def _make_cache_key(prompt, return_type, temperature, model_name):
    """Create a cache key from prompt, return type, temperature, and model."""
    # Hash the prompt for compact key
    prompt_hash = hashlib.sha256(prompt.encode('utf-8')).hexdigest()[:16]
    return_type_name = return_type.__name__ if return_type else "None"
    # Temperature is rounded to 2 decimal places to handle float precision
    temp_key = f"{temperature:.2f}" if isinstance(temperature, (int, float)) else str(temperature)
    return f"{prompt_hash}:{return_type_name}:{temp_key}:{model_name}"


def _log_cache_stats():
    """Log cache statistics for debugging."""
    total = _cache_hits + _cache_misses
    if total > 0:
        hit_rate = (_cache_hits / total) * 100
        print(f"[LLM CACHE STATS] Hits: {_cache_hits}, Misses: {_cache_misses}, Hit rate: {hit_rate:.1f}%")


class LLMModel:
    def __init__(self, config):
        self._api_key = config["api_key"]
        self._base_url = config["base_url"]
        self._model = config["model"]
        self._summary = {"total": [0, 0, 0]}

        self._handle = self.setup(config)
        self._enabled = True

    def setup(self, config):
        raise NotImplementedError(
            "setup is not support for " + str(self.__class__)
        )

    def completion(
        self,
        prompt,
        retry=3,
        callback=None,
        failsafe=None,
        return_type=None,
        caller="llm_normal",
        **kwargs
    ):
        # Extract temperature for cache key (default 0.5)
        temperature = kwargs.get('temperature', 0.5)
        cache_key = _make_cache_key(prompt, return_type, temperature, self._model)
        
        # Check cache with thread-safe locking
        global _cache_hits, _cache_misses
        cached_output = None
        with _cache_lock:
            cached_output = _llm_cache.get(cache_key)
            if cached_output is not None:
                # Cache hit
                _cache_hits += 1
                print(f"[LLM CACHE HIT] hits: {_cache_hits}")
                self._summary.setdefault(caller, [0, 0, 0])
                self._summary["total"][0] += 1
                self._summary[caller][0] += 1
                if callback:
                    response = callback(cached_output)
                else:
                    response = cached_output
                self._summary["total"][1] += 1
                self._summary[caller][1] += 1
                return response or failsafe
            else:
                # Cache miss
                _cache_misses += 1
                print(f"[LLM CACHE MISS] misses: {_cache_misses}")
        
        # Proceed with API call (cache missed)
        response = None
        self._summary.setdefault(caller, [0, 0, 0])
        for _ in range(retry):
            try:
                output = self._completion(prompt, return_type, **kwargs)
                # Store successful output in cache (before callback)
                with _cache_lock:
                    _llm_cache[cache_key] = output
                self._summary["total"][0] += 1
                self._summary[caller][0] += 1
                if callback:
                    response = callback(output)
                else:
                    response = output
            except Exception as e:
                print(f"LLMModel.completion() caused an error: {e}")
                time.sleep(2)
                response = None
                continue
            if response is not None:
                break
        pos = 2 if response is None else 1
        self._summary["total"][pos] += 1
        self._summary[caller][pos] += 1
        return response or failsafe

    def _completion(self, prompt, return_type, **kwargs):
        raise NotImplementedError(
            "_completion is not support for " + str(self.__class__)
        )

    def is_available(self):
        return self._enabled  # and self._summary["total"][2] <= 10

    def get_summary(self):
        des = {}
        for k, v in self._summary.items():
            des[k] = "S:{},F:{}/R:{}".format(v[1], v[2], v[0])
        return {"model": self._model, "summary": des}

    def disable(self):
        self._enabled = False


class OpenAILLMModel(LLMModel):
    def setup(self, config):
        from magentic import OpenaiChatModel

        return OpenaiChatModel(self._model, api_key=self._api_key, base_url=self._base_url)

    def _completion(self, _prompt, return_type, temperature=0.5, **kwargs):
        @prompt(
            "{_prompt}",
            model=self._handle
        )
        def response(_prompt: str) -> return_type: ...
        output = response(_prompt).res
        return output


class OllamaLLMModel(LLMModel):
    def setup(self, config):
        return None

    def ollama_chat(self, messages, temperature, response_format=None):
        headers = {
            "Content-Type": "application/json"
        }
        params = {
            "model": self._model,
            "messages": messages,
            "temperature": temperature,
            "stream": False,
        }
        if response_format:
            params["response_format"] = response_format

        response = requests.post(
            url=f"{self._base_url}/chat/completions",
            headers=headers,
            json=params,
            stream=False,
            timeout=300
        )
        return response.json()

    def _completion(self, prompt, return_type, temperature=0.5, **kwargs):
        import json
        
        # Generate JSON schema from the Pydantic model for structured output
        response_format = None
        if return_type is not None:
            try:
                schema = return_type.model_json_schema()
                response_format = {
                    "type": "json_schema",
                    "json_schema": {
                        "name": return_type.__name__,
                        "strict": True,
                        "schema": schema
                    }
                }
            except Exception:
                pass
        
        messages = [{"role": "user", "content": prompt}]
        response = self.ollama_chat(messages=messages, temperature=temperature, response_format=response_format)
        
        if response and len(response.get("choices", [])) > 0:
            ret = response["choices"][0]["message"]["content"]
            # 从输出结果中过滤掉<think>标签内的文字，以免影响后续逻辑
            ret = re.sub(r"<think>.*</think>", "", ret, flags=re.DOTALL)
            
            # Parse and validate the response using the Pydantic model
            if return_type is not None:
                try:
                    # Try to parse as JSON and validate with Pydantic
                    parsed = json.loads(ret)
                    validated = return_type.model_validate(parsed)
                    return validated.res
                except json.JSONDecodeError:
                    # If JSON parsing fails, try to extract JSON from the text
                    json_match = re.search(r'\{.*\}', ret, re.DOTALL)
                    if json_match:
                        try:
                            parsed = json.loads(json_match.group())
                            validated = return_type.model_validate(parsed)
                            return validated.res
                        except (json.JSONDecodeError, Exception):
                            pass
                    # If all parsing fails, return the raw text
                    return ret
                except Exception as e:
                    print(f"OllamaLLMModel: Failed to validate response: {e}")
                    return ret
            return ret
        return ""


def create_llm_model(llm_config):
    """Create llm model"""

    if llm_config["provider"] == "ollama":
        return OllamaLLMModel(llm_config)

    elif llm_config["provider"] == "openai":
        return OpenAILLMModel(llm_config)
    else:
        raise NotImplementedError(
            "llm provider {} is not supported".format(llm_config["provider"])
        )
    return None
