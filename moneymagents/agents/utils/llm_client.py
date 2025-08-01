"""LLM Client abstraction for multiple providers."""

from typing import List, Dict, Any, Optional
from openai import OpenAI
import json


class LLMClient:
    """Unified client for different LLM providers."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.provider = config["llm_provider"].lower()
        self.base_url = config["backend_url"]
        
        # Initialize the appropriate client
        self.client = self._initialize_client()
        
    def _initialize_client(self):
        """Initialize the appropriate client based on provider."""
        import os
        
        # Most providers are OpenAI-compatible
        openai_compatible = [
            "gemini", "gemini api", "openrouter", "groq", "cerebras", 
            "mistral", "cloudflare", "chutes", "voidai", "together", 
            "together ai", "huggingface", "github", "github models api", "ollama"
        ]
        
        if self.provider == "google":
            # For Google/Gemini, we still need a client for embeddings
            # Use a dummy OpenAI client that will fallback to dummy embeddings
            return OpenAI(api_key="dummy", base_url="https://api.openai.com/v1")
        elif self.provider in openai_compatible:
            # For Gemini, use Google API key if available
            if self.provider in ["gemini", "gemini api"]:
                api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
                if api_key:
                    return OpenAI(api_key=api_key, base_url=self.base_url)
                else:
                    # Fallback to dummy client if no API key
                    return OpenAI(api_key="dummy", base_url="https://api.openai.com/v1")
            else:
                api_key = os.getenv("OPENAI_API_KEY") or "dummy"
                return OpenAI(api_key=api_key, base_url=self.base_url)
        elif self.provider == "anthropic":
            # For Anthropic, we'll still use OpenAI client with their base URL
            # as most providers now support OpenAI-compatible APIs
            api_key = os.getenv("ANTHROPIC_API_KEY") or "dummy"
            return OpenAI(api_key=api_key, base_url=self.base_url)
        else:
            # Default to OpenAI-compatible
            api_key = os.getenv("OPENAI_API_KEY") or "dummy"
            return OpenAI(api_key=api_key, base_url=self.base_url)
    
    def get_embeddings(self, text: str, model: Optional[str] = None) -> List[float]:
        """Get embeddings for text using the configured provider."""
        if model is None:
            # Set default embedding model based on provider
            if self.provider == "ollama":
                model = "nomic-embed-text"
            elif self.provider in ["gemini", "gemini api", "google"]:
                model = "text-embedding-004"
            elif self.provider == "openrouter":
                model = "text-embedding-3-small"
            elif self.provider == "together":
                model = "togethercomputer/m2-bert-80M-8k-retrieval"
            elif self.provider == "huggingface":
                model = "sentence-transformers/all-MiniLM-L6-v2"
            else:
                model = "text-embedding-3-small"  # Default fallback
        
        try:
            response = self.client.embeddings.create(
                model=model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            # Fallback for providers that might not support embeddings
            print(f"Warning: Embeddings not supported for {self.provider}, using dummy embeddings")
            # Return a dummy embedding vector
            return [0.0] * 1536
    
    def create_completion(self, messages: List[Dict[str, str]], model: str, **kwargs) -> str:
        """Create a chat completion using the configured provider."""
        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                **kwargs
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error creating completion with {self.provider}: {e}")
            return "Error: Unable to generate response"
    
    def create_search_response(self, query: str, model: str) -> str:
        """Create a search-based response (for providers that support web search)."""
        # This is a simplified version - in practice, you'd need to implement
        # provider-specific search capabilities
        messages = [
            {
                "role": "system",
                "content": "You are a helpful assistant that can search for information. Please provide a comprehensive response based on the query."
            },
            {
                "role": "user",
                "content": query
            }
        ]
        
        return self.create_completion(messages, model)