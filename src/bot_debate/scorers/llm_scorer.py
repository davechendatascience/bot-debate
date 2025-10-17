"""Generic LLM scorer implementation."""

from typing import Tuple, Dict
from .base_scorer import BaseScorer
from ..providers.base_provider import BaseProvider


class LLMScorer(BaseScorer):
    """Generic LLM-based scorer."""
    
    def __init__(self, provider: BaseProvider):
        self.provider = provider
    
    async def score_round(self, 
                         debater_a_argument: str, 
                         debater_b_argument: str,
                         topic: str,
                         context: str = "") -> Tuple[Dict[str, float], str]:
        """Score a debate round using the LLM provider."""
        
        prompt = self._build_scoring_prompt(
            debater_a_argument, debater_b_argument, topic, context
        )
        
        try:
            response = await self.provider.generate(
                prompt=prompt,
                max_tokens=500,
                temperature=0.3  # Lower temperature for more consistent scoring
            )
            
            scores, reasoning = self._parse_scoring_response(response)
            return scores, reasoning
            
        except Exception as e:
            # Fallback to equal scores if scoring fails
            return {"debater_a": 0.5, "debater_b": 0.5}, f"Scoring error: {str(e)}"
    
    def _build_scoring_prompt(self, 
                            debater_a_argument: str, 
                            debater_b_argument: str,
                            topic: str, 
                            context: str) -> str:
        """Build the prompt for scoring."""
        return f"""
You are an impartial judge scoring a debate round on: {topic}

DEBATE CONTEXT:
{context}

ARGUMENT A:
{debater_a_argument}

ARGUMENT B:
{debater_b_argument}

Please score this debate round based on:
1. Logical consistency and reasoning quality
2. Evidence and examples provided
3. Clarity and persuasiveness
4. Responsiveness to opponent's arguments
5. Originality and depth of analysis

IMPORTANT: You must distribute exactly 1.0 point between the two debaters.

Provide your scoring in the following format:

SCORES:
debater_a: [score between 0.0 and 1.0]
debater_b: [score between 0.0 and 1.0]

REASONING:
[Your detailed reasoning for the scores]

CRITICAL: The two scores must add up to exactly 1.0. For example:
- debater_a: 0.6, debater_b: 0.4 (total: 1.0)
- debater_a: 0.3, debater_b: 0.7 (total: 1.0)
- debater_a: 0.5, debater_b: 0.5 (total: 1.0)
        """.strip()
    
    def _parse_scoring_response(self, response: str) -> Tuple[Dict[str, float], str]:
        """Parse the scoring response to extract scores and reasoning."""
        print("=" * 50)
        print("SCORER RESPONSE:")
        print(response)
        print("=" * 50)
        
        # First, clean the response by removing <think> tags
        import re
        cleaned_response = re.sub(r'<think>.*?</think>', '', response, flags=re.DOTALL)
        cleaned_response = cleaned_response.strip()
        
        print("CLEANED SCORER RESPONSE:")
        print(cleaned_response)
        print("=" * 50)
        
        lines = cleaned_response.split('\n')
        scores = {"debater_a": 0.5, "debater_b": 0.5}
        reasoning_lines = []
        in_reasoning = False
        
        for line in lines:
            line = line.strip()
            if "debater_a:" in line.lower():
                try:
                    # Extract number after colon
                    score_str = line.split(":")[1].strip()
                    # Remove any non-numeric characters except decimal point
                    score_str = ''.join(c for c in score_str if c.isdigit() or c == '.')
                    if score_str:
                        scores["debater_a"] = float(score_str)
                except (ValueError, IndexError):
                    pass
            elif "debater_b:" in line.lower():
                try:
                    # Extract number after colon
                    score_str = line.split(":")[1].strip()
                    # Remove any non-numeric characters except decimal point
                    score_str = ''.join(c for c in score_str if c.isdigit() or c == '.')
                    if score_str:
                        scores["debater_b"] = float(score_str)
                except (ValueError, IndexError):
                    pass
            elif line.startswith("REASONING:"):
                in_reasoning = True
                reasoning_lines.append(line[10:].strip())
            elif in_reasoning and line:
                reasoning_lines.append(line)
        
        # Validate and normalize scores
        if scores["debater_a"] < 0 or scores["debater_a"] > 1:
            scores["debater_a"] = 0.5
        if scores["debater_b"] < 0 or scores["debater_b"] > 1:
            scores["debater_b"] = 0.5
            
        # Normalize scores to sum to 1.0
        total = scores["debater_a"] + scores["debater_b"]
        if total > 0:
            scores["debater_a"] = scores["debater_a"] / total
            scores["debater_b"] = scores["debater_b"] / total
        else:
            scores = {"debater_a": 0.5, "debater_b": 0.5}
        
        # Ensure scores are properly formatted
        scores["debater_a"] = round(scores["debater_a"], 3)
        scores["debater_b"] = round(scores["debater_b"], 3)
        
        reasoning = "\n".join(reasoning_lines).strip()
        if not reasoning:
            reasoning = "No detailed reasoning provided."
        
        return scores, reasoning
