"""Perplexity-specific debater implementation with sonar-reasoning."""

import re
from .llm_debater import LLMDebater
from ..providers.perplexity_provider import PerplexityProvider


class PerplexityDebater(LLMDebater):
    """Debater using Perplexity's sonar-reasoning model."""
    
    def __init__(self, name: str, position: str, api_key: str):
        provider = PerplexityProvider(api_key=api_key, model="sonar-pro")
        super().__init__(name, position, provider)
    
    def _clean_response(self, response: str) -> str:
        """Clean the response by removing think tags."""
        # Remove <think>...</think> tags and their content
        cleaned = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL)
        
        # Clean up extra whitespace
        cleaned = re.sub(r'\n\s*\n', '\n\n', cleaned)
        cleaned = cleaned.strip()
        
        return cleaned
    
    async def generate_argument(self, topic: str, context: str, round_number: int) -> str:
        """Generate an argument and clean the response."""
        # Get the raw response from the parent class
        raw_response = await super().generate_argument(topic, context, round_number)
        
        # Clean the response to remove think tags
        cleaned_response = self._clean_response(raw_response)
        
        return cleaned_response
    
    def _build_debate_prompt(self, topic: str, context: str, round_number: int) -> str:
        """Build the prompt for debate."""
        return f"""
You are participating in a structured debate on: {topic}

Your position: {self.position}
Current round: {round_number}

DEBATE CONTEXT:
{context}

Instructions:
1. Present a compelling argument for your position
2. Acknowledge and respond to your opponent's previous arguments
3. Build upon your own previous arguments with logical progression
4. Present new evidence, examples, or reasoning
5. Maintain logical consistency with your position
6. Use sophisticated reasoning to develop compelling arguments
7. Keep your argument focused and concise
8. **CRITICAL: Your response must be exactly 250 words or less**
9. **DO NOT include any meta-commentary, word counting, or thinking process**
10. **DO NOT mention word limits or counting in your response**
11. **Present only your final argument, not your reasoning process**

Generate your argument (250 words max):
        """.strip()
