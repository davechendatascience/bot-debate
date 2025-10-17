#!/usr/bin/env python3
"""Test the scorer to see what it's receiving."""

import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from bot_debate.scorers import PerplexityScorer
from bot_debate.utils import ConfigLoader

async def test_scorer():
    """Test the scorer with sample arguments."""
    
    # Load configuration
    config_loader = ConfigLoader()
    api_key = config_loader.get_api_key('perplexity')
    
    # Create scorer
    scorer = PerplexityScorer(api_key=api_key)
    
    # Sample arguments
    argument_a = "Remote work is better because it increases productivity and employee satisfaction."
    argument_b = "Office work is better because it enables better collaboration and team building."
    topic = "Remote work vs office work"
    context = "This is round 1 of the debate."
    
    print("Testing scorer with sample arguments...")
    print(f"Argument A: {argument_a}")
    print(f"Argument B: {argument_b}")
    print()
    
    # Score the round
    scores, reasoning = await scorer.score_round(
        debater_a_argument=argument_a,
        debater_b_argument=argument_b,
        topic=topic,
        context=context
    )
    
    print(f"Final scores: {scores}")
    print(f"Reasoning: {reasoning}")
    
    # Verify the scores sum to 1.0
    total = scores['debater_a'] + scores['debater_b']
    print(f"Score total: {total}")
    print(f"Scores sum to 1.0: {abs(total - 1.0) < 0.001}")

if __name__ == "__main__":
    asyncio.run(test_scorer())
