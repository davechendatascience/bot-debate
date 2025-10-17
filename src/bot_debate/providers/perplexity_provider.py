"""Perplexity API provider implementation."""

import aiohttp
import json
from typing import Dict, Any, Optional
from .base_provider import BaseProvider


class PerplexityProvider(BaseProvider):
    """Perplexity API provider with sonar-reasoning support."""
    
    def __init__(self, api_key: str, model: str = "sonar-reasoning"):
        super().__init__(api_key, model)
        self.base_url = "https://api.perplexity.ai/chat/completions"
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    async def generate(self, 
                      prompt: str, 
                      max_tokens: int = 1000,
                      temperature: float = 0.7,
                      **kwargs) -> str:
        """Generate text using Perplexity API."""
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature,
            **kwargs
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                self.base_url,
                headers=self.headers,
                json=payload
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    return data["choices"][0]["message"]["content"]
                else:
                    error_text = await response.text()
                    raise Exception(f"Perplexity API error: {response.status} - {error_text}")
    
    async def generate_with_reasoning(self, 
                                    prompt: str,
                                    max_tokens: int = 1000,
                                    temperature: float = 0.7,
                                    **kwargs) -> Dict[str, Any]:
        """Generate text with reasoning using sonar-reasoning model."""
        # For sonar-reasoning, we need to structure the prompt to get reasoning
        reasoning_prompt = f"""
        Please provide a detailed analysis with the following structure:

        REASONING:
        [Your step-by-step reasoning process]

        CONCLUSION:
        [Your final argument/position]

        {prompt}
        """
        
        response_text = await self.generate(
            reasoning_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            **kwargs
        )
        
        # Parse the response to extract reasoning and conclusion
        reasoning, conclusion = self._parse_reasoning_response(response_text)
        
        return {
            "text": conclusion,
            "reasoning": reasoning
        }
    
    def _parse_reasoning_response(self, response: str) -> tuple[str, str]:
        """Parse the response to extract reasoning and conclusion."""
        lines = response.split('\n')
        reasoning_lines = []
        conclusion_lines = []
        current_section = None
        
        for line in lines:
            line = line.strip()
            if line.startswith("REASONING:"):
                current_section = "reasoning"
                reasoning_lines.append(line[10:].strip())
            elif line.startswith("CONCLUSION:"):
                current_section = "conclusion"
                conclusion_lines.append(line[11:].strip())
            elif current_section == "reasoning" and line:
                reasoning_lines.append(line)
            elif current_section == "conclusion" and line:
                conclusion_lines.append(line)
        
        reasoning = "\n".join(reasoning_lines).strip()
        conclusion = "\n".join(conclusion_lines).strip()
        
        # Fallback if parsing fails
        if not reasoning or not conclusion:
            reasoning = "Reasoning not clearly separated in response."
            conclusion = response
        
        return reasoning, conclusion
    
    async def health_check(self) -> bool:
        """Check if the API is accessible."""
        try:
            test_response = await self.generate("Test", max_tokens=10)
            return bool(test_response)
        except Exception:
            return False
