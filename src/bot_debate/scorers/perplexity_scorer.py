"""Perplexity-specific scorer implementation."""

import json
import re
from typing import Tuple, Dict
from .llm_scorer import LLMScorer
from ..providers.perplexity_provider import PerplexityProvider


class PerplexityScorer(LLMScorer):
    """Scorer using Perplexity's sonar-reasoning model."""
    
    def __init__(self, api_key: str):
        provider = PerplexityProvider(api_key=api_key, model="sonar-pro")
        super().__init__(provider)
    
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

Analyze each argument based on:
1. Logical structure and reasoning quality
2. Evidence and examples provided  
3. Clarity and persuasiveness
4. Responsiveness to opponent's arguments
5. Originality and depth of analysis

Provide your response as a JSON object with the following structure:

{{
  "scores": {{
    "debater_a": [score between 0.0 and 1.0],
    "debater_b": [score between 0.0 and 1.0]
  }},
  "reasoning": "[Your detailed reasoning for the scores]"
}}

CRITICAL: The two scores must add up to exactly 1.0. For example:
- debater_a: 0.6, debater_b: 0.4 (total: 1.0)
- debater_a: 0.3, debater_b: 0.7 (total: 1.0)
- debater_a: 0.5, debater_b: 0.5 (total: 1.0)

Respond with ONLY the JSON object, no other text.
        """.strip()
    
    def _parse_scoring_response(self, response: str) -> Tuple[Dict[str, float], str]:
        """Parse JSON response from sonar-pro model."""
        print(f"Raw scorer response: {response[:200]}...")
        
        # Clean the response to remove any potential artifacts
        cleaned_response = response.strip()
        
        # Try to extract JSON from the response
        try:
            # Look for JSON object in the response
            json_match = re.search(r'\{.*\}', cleaned_response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                # Clean the JSON string to handle control characters
                json_str = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', json_str)
                data = json.loads(json_str)
                
                scores = data.get('scores', {})
                reasoning = data.get('reasoning', 'No reasoning provided.')
                
                # Normalize scores to sum to 1.0
                debater_a_score = float(scores.get('debater_a', 0.5))
                debater_b_score = float(scores.get('debater_b', 0.5))
                
                total = debater_a_score + debater_b_score
                if total > 0:
                    debater_a_score = round(debater_a_score / total, 3)
                    debater_b_score = round(debater_b_score / total, 3)
                else:
                    debater_a_score = 0.5
                    debater_b_score = 0.5
                
                final_scores = {
                    "debater_a": debater_a_score,
                    "debater_b": debater_b_score
                }
                
                print(f"Parsed scores: {final_scores}")
                print(f"Reasoning: {reasoning[:100]}...")
                
                return final_scores, reasoning
            else:
                print("No JSON found in response, falling back to default")
                return {"debater_a": 0.5, "debater_b": 0.5}, "No valid JSON response"
                
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            print(f"JSON parsing error: {e}")
            return {"debater_a": 0.5, "debater_b": 0.5}, f"JSON parsing error: {e}"
