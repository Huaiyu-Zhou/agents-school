"""generative_agents.storage.index"""

import os
import time
import threading
import numpy as np
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.core.indices.vector_store.retrievers import VectorIndexRetriever
from llama_index.core.schema import TextNode
from llama_index import core as index_core
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core import Settings
from llama_index.core.embeddings import BaseEmbedding

from modules import utils

# Cache for embedding models to avoid loading multiple times
_embedding_cache = {}
_cache_hits = 0
_cache_misses = 0
_cache_lock = threading.Lock()


class LlamaIndex:
    def __init__(self, embedding_config, path=None):
        self._config = {"max_nodes": 0}
        global _cache_hits, _cache_misses
        
        # Create cache key from provider and model
        cache_key = f"{embedding_config['provider']}:{embedding_config['model']}"
        print(f"[EMBEDDING CACHE DEBUG] Checking cache for key: {cache_key}")
        print(f"[EMBEDDING CACHE DEBUG] Current cache keys: {list(_embedding_cache.keys())}")
        print(f"[EMBEDDING CACHE DEBUG] Hits: {_cache_hits}, Misses: {_cache_misses}")
        
        # Thread-safe cache access with double-checked locking
        with _cache_lock:
            # Check cache again inside lock (double-checked locking pattern)
            if cache_key in _embedding_cache:
                _cache_hits += 1
                embed_model = _embedding_cache[cache_key]
                print(f"[EMBEDDING CACHE HIT #{_cache_hits}] Using cached embedding model: {cache_key}")
            else:
                embed_model = None  # Initialize to satisfy linter
                if embedding_config["provider"] == "hugging_face":
                    # Get token from config or environment
                    token = embedding_config.get("token") or os.environ.get("HF_TOKEN")
                    
                    # Prepare kwargs for HuggingFaceEmbedding
                    hf_kwargs = {"model_name": embedding_config["model"]}
                    if token and token.strip():  # Skip empty token
                        hf_kwargs["token"] = token.strip()
                        print(f"[EMBEDDING CACHE] Using HF_TOKEN for authentication")
                    
                    # Retry logic for HuggingFace model loading (common for rate limits/network issues)
                    max_retries = 3
                    retry_delay = 2  # seconds
                    
                    for attempt in range(max_retries):
                        try:
                            embed_model = HuggingFaceEmbedding(**hf_kwargs)
                            break  # Success, exit retry loop
                        except Exception as e:
                            if attempt < max_retries - 1:
                                wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                                print(f"[EMBEDDING CACHE WARNING] Failed to load HuggingFace model (attempt {attempt+1}/{max_retries}): {e}")
                                print(f"[EMBEDDING CACHE WARNING] Retrying in {wait_time} seconds...")
                                time.sleep(wait_time)
                            else:
                                print(f"[EMBEDDING CACHE ERROR] Failed to load HuggingFace model after {max_retries} attempts: {e}")
                                raise
                elif embedding_config["provider"] == "ollama":
                    embed_model = OllamaEmbedding(
                        model_name=embedding_config["model"],
                        base_url=embedding_config["base_url"],
                        ollama_additional_kwargs={"mirostat": 0},
                    )
                elif embedding_config["provider"] == "openai":
                    embed_model = OpenAIEmbedding(
                        model_name=embedding_config["model"],
                        api_base=embedding_config["base_url"],
                        api_key=embedding_config["api_key"],
                    )
                else:
                    raise NotImplementedError(
                        "embedding provider {} is not supported".format(embedding_config["provider"])
                    )
                _cache_misses += 1
                _embedding_cache[cache_key] = embed_model
                print(f"[EMBEDDING CACHE MISS #{_cache_misses}] Created and cached embedding model: {cache_key}")

        Settings.embed_model = embed_model
        Settings.node_parser = SentenceSplitter(chunk_size=512, chunk_overlap=64)
        Settings.num_output = 1024
        Settings.context_window = 4096
        if path and os.path.exists(path):
            # Check if index files exist
            docstore_path = os.path.join(path, "docstore.json")
            if os.path.exists(docstore_path):
                try:
                    self._index = index_core.load_index_from_storage(
                        index_core.StorageContext.from_defaults(persist_dir=path),
                        show_progress=True,
                    )
                    config_path = os.path.join(path, "index_config.json")
                    if os.path.exists(config_path):
                        self._config = utils.load_dict(config_path)
                    else:
                        self._config = {"max_nodes": 0}
                except Exception as e:
                    print(f"Warning: Failed to load index from {path}: {e}")
                    print("Creating new index instead.")
                    self._index = index_core.VectorStoreIndex([], show_progress=True)
                    self._config = {"max_nodes": 0}
            else:
                self._index = index_core.VectorStoreIndex([], show_progress=True)
                self._config = {"max_nodes": 0}
        else:
            self._index = index_core.VectorStoreIndex([], show_progress=True)
            self._config = {"max_nodes": 0}
        self._path = path

    def add_node(
        self,
        text,
        metadata=None,
        exclude_llm_keys=None,
        exclude_embedding_keys=None,
        id=None,
    ):
        max_retries = 10
        base_delay = 5  # seconds
        
        for attempt in range(max_retries):
            try:
                metadata = metadata or {}
                exclude_llm_keys = exclude_llm_keys or list(metadata.keys())
                exclude_embedding_keys = exclude_embedding_keys or list(metadata.keys())
                id = id or "node_" + str(self._config["max_nodes"])
                self._config["max_nodes"] += 1
                node = TextNode(
                    text=text,
                    id_=id,
                    metadata=metadata,
                    excluded_llm_metadata_keys=exclude_llm_keys,
                    excluded_embed_metadata_keys=exclude_embedding_keys,
                )
                self._index.insert_nodes([node])
                return node
            except Exception as e:
                import traceback
                error_msg = str(e)
                print(f"LlamaIndex.add_node() caused an error (attempt {attempt+1}/{max_retries}): {error_msg}")
                
                # Check if it's a 404 error (likely HuggingFace rate limiting)
                if "404" in error_msg or "rate limit" in error_msg.lower():
                    # Longer delay for rate limiting
                    delay = base_delay * (2 ** attempt)  # Exponential backoff
                    print(f"Rate limit or 404 error detected. Waiting {delay} seconds before retry...")
                else:
                    delay = base_delay
                    
                if attempt < max_retries - 1:
                    print(f"Full traceback:")
                    traceback.print_exc()
                    print(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    print(f"LlamaIndex.add_node() failed after {max_retries} retries")
                    raise RuntimeError(f"LlamaIndex.add_node() failed after {max_retries} retries: {error_msg}")
        
        # Should never reach here (either return or raise above)
        raise RuntimeError(f"LlamaIndex.add_node() failed unexpectedly")

    def has_node(self, node_id):
        return node_id in self._index.docstore.docs

    def find_node(self, node_id):
        return self._index.docstore.docs[node_id]

    def get_nodes(self, filter=None):
        def _check(node):
            if not filter:
                return True
            return filter(node)

        return [n for n in self._index.docstore.docs.values() if _check(n)]

    def remove_nodes(self, node_ids, delete_from_docstore=True):
        self._index.delete_nodes(node_ids, delete_from_docstore=delete_from_docstore)

    def cleanup(self):
        now, remove_ids = utils.get_timer().get_date(), []
        for node_id, node in self._index.docstore.docs.items():
            create = utils.to_date(node.metadata["create"])
            expire = utils.to_date(node.metadata["expire"])
            if create > now or expire < now:
                remove_ids.append(node_id)
        self.remove_nodes(remove_ids)
        return remove_ids

    def retrieve(
        self,
        text,
        similarity_top_k=5,
        filters=None,
        node_ids=None,
        retriever_creator=None,
    ):
        try:
            retriever_creator = retriever_creator or VectorIndexRetriever
            return retriever_creator(
                self._index,
                similarity_top_k=similarity_top_k,
                filters=filters,
                node_ids=node_ids,
            ).retrieve(text)
        except Exception as e:
            # print(f"LlamaIndex.retrieve() caused an error: {e}")
            return []

    def query(
        self,
        text,
        similarity_top_k=5,
        text_qa_template=None,
        refine_template=None,
        filters=None,
        query_creator=None,
    ):
        kwargs = {
            "similarity_top_k": similarity_top_k,
            "text_qa_template": text_qa_template,
            "refine_template": refine_template,
            "filters": filters,
        }
        for _ in range(10):
            try:
                if query_creator:
                    query_engine = query_creator(retriever=self._index.as_retriever(**kwargs))
                else:
                    query_engine = self._index.as_query_engine(**kwargs)
                return query_engine.query(text)
            except Exception as e:
                print(f"LlamaIndex.query() caused an error: {e}")
                time.sleep(5)
        raise RuntimeError(f"LlamaIndex.query() failed after 10 retries")

    def save(self, path=None):
        path = path or self._path
        self._index.storage_context.persist(path)
        utils.save_dict(self._config, os.path.join(path, "index_config.json"))

    @property
    def nodes_num(self):
        return len(self._index.docstore.docs)
