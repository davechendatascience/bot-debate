"""Base scorer interface."""

from abc import ABC, abstractmethod
from typing import Tuple, Dict


class BaseScorer(ABC):
    """Abstract base class for debate scorers."""
    
    @abstractmethod
    async def score_round(self, 
                         debater_a_argument: str, 
                         debater_b_argument: str,
                         topic: str,
                         context: str = "") -> Tuple[Dict[str, float], str]:
        """
        Score a debate round.
        
        Args:
            debater_a_argument: Argument from debater A
            debater_b_argument: Argument from debater B
            topic: The debate topic
            context: Additional context for scoring
            
        Returns:
            Tuple of (scores_dict, reasoning)
            scores_dict should have keys "debater_a" and "debater_b" with values summing to 1.0
        """
        pass
