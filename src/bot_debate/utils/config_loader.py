"""Configuration loading and environment variable management."""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv


class ConfigLoader:
    """Handles configuration loading from files and environment variables."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or "config/default.yaml"
        self.env_path = ".env"
        self._load_environment()
    
    def _load_environment(self) -> None:
        """Load environment variables from .env file if it exists."""
        env_file = Path(self.env_path)
        if env_file.exists():
            load_dotenv(env_file)
            print(f"Loaded environment variables from {self.env_path}")
        else:
            print(f"No {self.env_path} file found, using system environment variables")
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file and environment variables."""
        config = {}
        
        # Load from YAML file if it exists
        if Path(self.config_path).exists():
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f) or {}
        
        # Override with environment variables
        config = self._apply_env_overrides(config)
        
        return config
    
    def _apply_env_overrides(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Apply environment variable overrides to configuration."""
        env_mappings = {
            'PERPLEXITY_API_KEY': 'providers.perplexity.api_key',
            'OPENAI_API_KEY': 'providers.openai.api_key',
            'ANTHROPIC_API_KEY': 'providers.anthropic.api_key',
            'DEBATE_MAX_ROUNDS': 'debate.max_rounds',
            'DEBATE_SCORE_THRESHOLD': 'debate.score_threshold',
            'DEBATE_TOPIC': 'debate.topic',
            'LOG_LEVEL': 'logging.level'
        }
        
        for env_var, config_path in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                self._set_nested_value(config, config_path, value)
        
        return config
    
    def _set_nested_value(self, config: Dict[str, Any], path: str, value: Any) -> None:
        """Set a nested value in the configuration dictionary."""
        keys = path.split('.')
        current = config
        
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        
        # Convert string values to appropriate types
        if key == 'max_rounds':
            value = int(value)
        elif key == 'score_threshold':
            value = float(value)
        
        current[keys[-1]] = value
    
    def get_api_key(self, provider: str) -> Optional[str]:
        """Get API key for a specific provider."""
        env_var = f"{provider.upper()}_API_KEY"
        return os.getenv(env_var)
    
    def get_debate_config(self) -> Dict[str, Any]:
        """Get debate-specific configuration."""
        config = self.load_config()
        return config.get('debate', {})
    
    def get_provider_config(self, provider: str) -> Dict[str, Any]:
        """Get configuration for a specific provider."""
        config = self.load_config()
        return config.get('providers', {}).get(provider, {})
    
    def validate_required_keys(self, required_keys: list[str]) -> None:
        """Validate that required environment variables are set."""
        missing_keys = []
        
        for key in required_keys:
            if not os.getenv(key):
                missing_keys.append(key)
        
        if missing_keys:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_keys)}\n"
                f"Please set them in your {self.env_path} file or environment."
            )
