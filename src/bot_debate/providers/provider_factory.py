"""Factory for creating LLM providers."""

from typing import Dict, Any, Optional
from .base_provider import BaseProvider
from .perplexity_provider import PerplexityProvider


class ProviderFactory:
    """Factory for creating LLM providers based on configuration."""
    
    @staticmethod
    def create_provider(provider_name: str, config: Dict[str, Any]) -> BaseProvider:
        """Create a provider based on name and configuration."""
        
        if provider_name.lower() == "perplexity":
            api_key = config.get("api_key")
            if not api_key:
                raise ValueError("Perplexity API key is required")
            
            return PerplexityProvider(
                api_key=api_key,
                model=config.get("model", "sonar-reasoning")
            )
        
        else:
            raise ValueError(f"Unknown provider: {provider_name}")
    
    @staticmethod
    def create_from_env(provider_name: str, 
                       api_key: str, 
                       model: Optional[str] = None) -> BaseProvider:
        """Create a provider from environment variables."""
        
        config = {
            "api_key": api_key,
            "model": model
        }
        
        return ProviderFactory.create_provider(provider_name, config)
