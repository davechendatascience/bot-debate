"""Generic LLM debater implementation."""

from typing import Optional
from .base_debater import BaseDebater
from ..providers.base_provider import BaseProvider


class LLMDebater(BaseDebater):
    """Generic LLM-based debater."""
    
    def __init__(self, name: str, position: str, provider: BaseProvider):
        super().__init__(name, position)
        self.provider = provider
    
    async def generate_argument(self, 
                              topic: str, 
                              context: str, 
                              round_number: int) -> str:
        """Generate a debate argument using the LLM provider."""
        
        prompt = self._build_debate_prompt(topic, context, round_number)
        
        try:
            # Use reasoning model if available
            if hasattr(self.provider, 'generate_with_reasoning'):
                response = await self.provider.generate_with_reasoning(
                    prompt=prompt,
                    max_tokens=1000,
                    temperature=0.7
                )
                return response.get('text', response.get('reasoning', ''))
            else:
                return await self.provider.generate(
                    prompt=prompt,
                    max_tokens=1000,
                    temperature=0.7
                )
        except Exception as e:
            return f"Error generating argument: {str(e)}"
    
    def _build_debate_prompt(self, topic: str, context: str, round_number: int) -> str:
        """Build the prompt for argument generation."""
        return f"""
You are participating in a structured debate on: {topic}

Your position: {self.position}
Current round: {round_number}

DEBATE CONTEXT:
{context}

Instructions:
1. Acknowledge and respond to your opponent's previous arguments
2. Build upon your own previous arguments
3. Present new evidence or reasoning
4. Maintain logical consistency with your position
5. Use sophisticated reasoning to develop compelling arguments
6. Keep your argument focused and concise
7. **IMPORTANT: Limit your response to exactly 250 words maximum**

Generate your argument (250 words max):
        """.strip()
