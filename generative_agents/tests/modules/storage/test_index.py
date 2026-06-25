"""Tests for embedding cache in modules/storage/index.py"""

import sys
import os
from unittest.mock import Mock, patch, MagicMock, call

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..'))

from modules.storage.index import LlamaIndex


def test_embedding_cache_hit_same_config():
    """Two LlamaIndex instances with same config should share embedding model."""
    
    # Mock HuggingFaceEmbedding to avoid actual model load
    mock_embedding = Mock()
    mock_embedding.return_value = Mock()  # The embedding model instance
    
    config = {"provider": "hugging_face", "model": "BAAI/bge-small-zh-v1.5"}
    
    # Patch where it's imported from
    with patch('llama_index.embeddings.huggingface.HuggingFaceEmbedding', mock_embedding):
        # Clear any existing cache (module-level variable)
        from modules.storage.index import _embedding_cache
        _embedding_cache.clear()
        
        # Create first instance
        print("Creating first LlamaIndex instance...")
        index1 = LlamaIndex(config, path="/tmp/test1")
        
        # Create second instance with same config
        print("Creating second LlamaIndex instance...")
        index2 = LlamaIndex(config, path="/tmp/test2")
        
        # Debug: print mock calls
        print(f"Mock call count: {mock_embedding.call_count}")
        print(f"Mock calls: {mock_embedding.call_args_list}")
        
        # Assert HuggingFaceEmbedding was called only once
        assert mock_embedding.call_count == 1, \
            f"HuggingFaceEmbedding should be called once, but was called {mock_embedding.call_count} times"
        
        # Assert both instances use the same cached model
        # The embed_model is stored in Settings.embed_model, but we can check cache
        cache_key = f"{config['provider']}:{config['model']}"
        print(f"Cache key: {cache_key}")
        print(f"Cache contents: {list(_embedding_cache.keys())}")
        assert cache_key in _embedding_cache, "Cache key should be present"
        assert len(_embedding_cache) == 1, f"Should have exactly one cached model, got {len(_embedding_cache)}"


def test_embedding_cache_miss_different_config():
    """Different configs should create separate embedding models."""
    
    mock_embedding = Mock()
    mock_embedding.return_value = Mock()
    
    config1 = {"provider": "hugging_face", "model": "BAAI/bge-small-zh-v1.5"}
    config2 = {"provider": "hugging_face", "model": "sentence-transformers/all-MiniLM-L6-v2"}
    
    with patch('modules.storage.index.HuggingFaceEmbedding', mock_embedding):
        from modules.storage.index import _embedding_cache
        _embedding_cache.clear()
        
        index1 = LlamaIndex(config1, path="/tmp/test1")
        index2 = LlamaIndex(config2, path="/tmp/test2")
        
        # Should be called twice for different models
        assert mock_embedding.call_count == 2, \
            f"HuggingFaceEmbedding should be called twice, but was called {mock_embedding.call_count} times"
        
        # Should have two cache entries
        assert len(_embedding_cache) == 2, f"Should have 2 cached models, got {len(_embedding_cache)}"


def test_embedding_cache_with_ollama_config():
    """Test cache works with Ollama provider."""
    
    mock_ollama = Mock()
    mock_ollama.return_value = Mock()
    
    config = {
        "provider": "ollama",
        "model": "qwen3-embedding:0.6b-q8_0",
        "base_url": "http://127.0.0.1:11434"
    }
    
    with patch('modules.storage.index.OllamaEmbedding', mock_ollama):
        from modules.storage.index import _embedding_cache
        _embedding_cache.clear()
        
        index1 = LlamaIndex(config, path="/tmp/test1")
        index2 = LlamaIndex(config, path="/tmp/test2")
        
        # Should be called only once
        assert mock_ollama.call_count == 1, \
            f"OllamaEmbedding should be called once, but was called {mock_ollama.call_count} times"


if __name__ == "__main__":
    # Run tests manually
    print("Running embedding cache tests...")
    try:
        test_embedding_cache_hit_same_config()
        print("✓ test_embedding_cache_hit_same_config passed")
    except AssertionError as e:
        print(f"✗ test_embedding_cache_hit_same_config failed: {e}")
        
    try:
        test_embedding_cache_miss_different_config()
        print("✓ test_embedding_cache_miss_different_config passed")
    except AssertionError as e:
        print(f"✗ test_embedding_cache_miss_different_config failed: {e}")
        
    print("\nNote: These tests mock HuggingFaceEmbedding to avoid downloading models.")