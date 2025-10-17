"""Observer pattern for debate events."""

from abc import ABC, abstractmethod
from typing import Any, Dict
from .debate_state import RoundData, DebateState


class DebateObserver(ABC):
    """Abstract base class for debate observers."""
    
    @abstractmethod
    def on_round_start(self, round_number: int) -> None:
        """Called when a new round starts."""
        pass
    
    @abstractmethod
    def on_round_complete(self, round_data: RoundData) -> None:
        """Called when a round is completed."""
        pass
    
    @abstractmethod
    def on_debate_end(self, final_state: DebateState) -> None:
        """Called when the debate ends."""
        pass
    
    @abstractmethod
    def on_error(self, error: Exception, context: Dict[str, Any]) -> None:
        """Called when an error occurs."""
        pass


class LoggingObserver(DebateObserver):
    """Observer that logs debate events."""
    
    def __init__(self, logger):
        self.logger = logger
    
    def on_round_start(self, round_number: int) -> None:
        self.logger.info(f"Starting round {round_number}")
    
    def on_round_complete(self, round_data: RoundData) -> None:
        self.logger.info(f"Round {round_data.round_number} completed")
        self.logger.info(f"Scores: {round_data.scores}")
    
    def on_debate_end(self, final_state: DebateState) -> None:
        self.logger.info(f"Debate ended. Winner: {final_state.winner}")
        self.logger.info(f"Reason: {final_state.termination_reason}")
    
    def on_error(self, error: Exception, context: Dict[str, Any]) -> None:
        self.logger.error(f"Error occurred: {error}")
        self.logger.error(f"Context: {context}")


class ProgressObserver(DebateObserver):
    """Observer that tracks debate progress."""
    
    def __init__(self):
        self.round_count = 0
        self.errors = []
    
    def on_round_start(self, round_number: int) -> None:
        self.round_count = round_number
    
    def on_round_complete(self, round_data: RoundData) -> None:
        pass  # Progress tracking handled elsewhere
    
    def on_debate_end(self, final_state: DebateState) -> None:
        pass  # Progress tracking handled elsewhere
    
    def on_error(self, error: Exception, context: Dict[str, Any]) -> None:
        self.errors.append({"error": str(error), "context": context})
    
    def get_progress(self) -> Dict[str, Any]:
        """Get current progress information."""
        return {
            "round_count": self.round_count,
            "error_count": len(self.errors),
            "errors": self.errors
        }
