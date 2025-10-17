"""Debater implementations."""

from .base_debater import BaseDebater
from .llm_debater import LLMDebater
from .perplexity_debater import PerplexityDebater

__all__ = [
    "BaseDebater",
    "LLMDebater", 
    "PerplexityDebater"
]
