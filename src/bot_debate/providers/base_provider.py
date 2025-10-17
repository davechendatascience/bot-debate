"""Base LLM provider interface."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseProvider(ABC):
    """Abstract base class for LLM providers."""
    
    def __init__(self, api_key: str, model: str = None):
        self.api_key = api_key
        self.model = model
    
    @abstractmethod
    async def generate(self, 
                      prompt: str, 
                      max_tokens: int = 1000,
                      temperature: float = 0.7,
                      **kwargs) -> str:
        """
        Generate text using the LLM.
        
        Args:
            prompt: The input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            **kwargs: Additional provider-specific parameters
            
        Returns:
            Generated text
        """
        pass
    
    @abstractmethod
    async def generate_with_reasoning(self, 
                                    prompt: str,
                                    max_tokens: int = 1000,
                                    temperature: float = 0.7,
                                    **kwargs) -> Dict[str, Any]:
        """
        Generate text with reasoning (for sonar-reasoning models).
        
        Args:
            prompt: The input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            **kwargs: Additional provider-specific parameters
            
        Returns:
            Dictionary with 'text' and 'reasoning' keys
        """
        pass
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model."""
        return {
            "provider": self.__class__.__name__,
            "model": self.model,
            "api_key_set": bool(self.api_key)
        }
