"""
Multi-provider API handler for LLM services.

Supports OpenAI, native Gemini API, Gemini via OpenRouter, and OpenRouter with unified interface.
Auto-detects provider from API key format.
"""

import os
import time
from typing import Dict, Any, Optional
from openai import OpenAI

try:
    import google.generativeai as genai
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False


class APIHandler:
    """Unified interface for multiple LLM API providers."""
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        max_retries: int = 3,
        retry_delay: float = 1.0
    ):
        """
        Initialize API handler.
        
        Args:
            api_key: API key (defaults to LLM_API_KEY env var)
            base_url: API base URL (defaults to LLM_BASE_URL env var, not needed for native Gemini)
            model: Model name (defaults to LLM_MODEL env var)
            max_retries: Maximum retry attempts for failed requests
            retry_delay: Initial delay between retries in seconds
        """
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.base_url = base_url or os.getenv("LLM_BASE_URL")
        self.model = model or os.getenv("LLM_MODEL", "gemini-1.5-flash")
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        if not self.api_key:
            raise ValueError("API key must be provided via parameters or LLM_API_KEY environment variable")
        
        # Detect provider from API key
        self.provider = self._detect_provider()
        
        # Initialize appropriate client based on provider
        if self.provider == "gemini":
            if not GENAI_AVAILABLE:
                raise ImportError("google-generativeai package required for native Gemini API. Install with: pip install google-generativeai")
            genai.configure(api_key=self.api_key)
            self.client = None  # Use genai directly
        else:
            if not self.base_url:
                raise ValueError("Base URL must be provided for OpenAI/OpenRouter APIs")
            # Initialize OpenAI client (works for OpenAI, OpenRouter)
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
    
    def _detect_provider(self) -> str:
        """
        Auto-detect provider from API key or base URL.
        
        Returns:
            Provider name: 'openai', 'openrouter', 'gemini', or 'unknown'
        """
        # Check for native Gemini API key first (AIzaSy... format)
        if self.api_key.startswith("AIza"):
            return "gemini"
        
        # Check base URL if provided
        if self.base_url:
            if "openrouter" in self.base_url.lower():
                return "openrouter"
            elif "openai" in self.base_url.lower():
                return "openai"
        
        # Check API key format
        if self.api_key.startswith("sk-or-"):
            return "openrouter"
        elif self.api_key.startswith("sk-proj-") or self.api_key.startswith("sk-"):
            return "openai"
        
        return "unknown"
    
    def call_llm(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 4000
    ) -> Optional[str]:
        """
        Call LLM API with retry logic and error handling.
        
        Args:
            system_prompt: System message for the LLM
            user_prompt: User prompt/query
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
        
        Returns:
            LLM response text, or None if all retries failed
        """
        for attempt in range(self.max_retries):
            try:
                if self.provider == "gemini":
                    # Use native Gemini API
                    model = genai.GenerativeModel(self.model)
                    # Combine system and user prompts for Gemini
                    combined_prompt = f"{system_prompt}\n\n{user_prompt}"
                    response = model.generate_content(
                        combined_prompt,
                        generation_config=genai.types.GenerationConfig(
                            temperature=temperature,
                            max_output_tokens=max_tokens,
                        )
                    )
                    return response.text
                else:
                    # Use OpenAI-compatible API (OpenAI, OpenRouter)
                    response = self.client.chat.completions.create(
                        model=self.model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=temperature,
                        max_tokens=max_tokens
                    )
                    return response.choices[0].message.content
            
            except Exception as e:
                error_msg = str(e)
                
                # Check for rate limit errors
                if "rate_limit" in error_msg.lower() or "429" in error_msg or "quota" in error_msg.lower():
                    wait_time = self.retry_delay * (2 ** attempt)  # Exponential backoff
                    print(f"Rate limit hit. Waiting {wait_time}s before retry {attempt + 1}/{self.max_retries}...")
                    time.sleep(wait_time)
                    continue
                
                # Check for other retryable errors
                elif attempt < self.max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)
                    print(f"API error: {error_msg}. Retrying in {wait_time}s ({attempt + 1}/{self.max_retries})...")
                    time.sleep(wait_time)
                    continue
                
                # Non-retryable error or max retries reached
                else:
                    print(f"API call failed after {self.max_retries} attempts: {error_msg}")
                    return None
        
        return None
    
    def get_provider_info(self) -> Dict[str, str]:
        """
        Get information about the current provider configuration.
        
        Returns:
            Dictionary with provider, model, and base_url
        """
        return {
            "provider": self.provider,
            "model": self.model,
            "base_url": self.base_url
        }
