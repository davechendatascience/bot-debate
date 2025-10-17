"""Debate state management and data structures."""

from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class RoundData:
    """Data structure for a single debate round."""
    round_number: int
    debater_a_argument: str
    debater_b_argument: str
    scores: Dict[str, float]  # {"debater_a": 0.6, "debater_b": 0.4}
    scoring_reasoning: str
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "round_number": self.round_number,
            "debater_a_argument": self.debater_a_argument,
            "debater_b_argument": self.debater_b_argument,
            "scores": self.scores,
            "scoring_reasoning": self.scoring_reasoning,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class DebateContext:
    """Manages debate context and history."""
    max_context_tokens: int = 8000
    round_history: List[RoundData] = field(default_factory=list)
    debater_a_history: List[str] = field(default_factory=list)
    debater_b_history: List[str] = field(default_factory=list)
    topic_context: str = ""
    scoring_history: List[Dict[str, float]] = field(default_factory=list)
    
    def add_round(self, round_data: RoundData) -> None:
        """Add a complete round to context."""
        self.round_history.append(round_data)
        self.debater_a_history.append(round_data.debater_a_argument)
        self.debater_b_history.append(round_data.debater_b_argument)
        self.scoring_history.append(round_data.scores)
        self._trim_context_if_needed()
    
    def get_debater_context(self, debater_id: str) -> str:
        """
        Get context for a specific debater.
        
        IMPORTANT: Debaters cannot see scores or scoring information.
        Only the scoring agent has access to scoring context.
        """
        if debater_id == "debater_a":
            return self._build_context_for_debater_a()
        else:
            return self._build_context_for_debater_b()
    
    def _build_context_for_debater_a(self) -> str:
        """Build context for debater A."""
        context_parts = []
        
        # Topic context
        if self.topic_context:
            context_parts.append(f"TOPIC: {self.topic_context}")
        
        # Recent rounds with opponent's arguments (NO SCORES)
        # With 250-word limits, we can fit more rounds in context
        recent_rounds = self.round_history[-10:]  # Last 10 rounds (250 words each = ~2500 words)
        for round_data in recent_rounds:
            context_parts.append(f"Round {round_data.round_number}:")
            context_parts.append(f"Opponent: {round_data.debater_b_argument}")
            context_parts.append(f"Your previous: {round_data.debater_a_argument}")
            context_parts.append("")  # No scores shown to debaters
        
        return "\n".join(context_parts)
    
    def _build_context_for_debater_b(self) -> str:
        """Build context for debater B."""
        context_parts = []
        
        # Topic context
        if self.topic_context:
            context_parts.append(f"TOPIC: {self.topic_context}")
        
        # Recent rounds with opponent's arguments (NO SCORES)
        # With 250-word limits, we can fit more rounds in context
        recent_rounds = self.round_history[-10:]  # Last 10 rounds (250 words each = ~2500 words)
        for round_data in recent_rounds:
            context_parts.append(f"Round {round_data.round_number}:")
            context_parts.append(f"Opponent: {round_data.debater_a_argument}")
            context_parts.append(f"Your previous: {round_data.debater_b_argument}")
            context_parts.append("")  # No scores shown to debaters
        
        return "\n".join(context_parts)
    
    def get_scoring_context(self) -> str:
        """Get context for scoring agent."""
        context_parts = []
        
        # Topic context
        if self.topic_context:
            context_parts.append(f"TOPIC: {self.topic_context}")
        
        # Recent scoring history
        recent_scores = self.scoring_history[-3:]  # Last 3 rounds
        if recent_scores:
            context_parts.append("Recent scoring history:")
            for i, scores in enumerate(recent_scores, 1):
                context_parts.append(f"  Round {len(self.scoring_history) - 3 + i}: {scores}")
        
        return "\n".join(context_parts)
    
    def _trim_context_if_needed(self) -> None:
        """Intelligently trim context to fit within token limits."""
        # With 250-word limits, we can keep more rounds in context
        # Keep last 15 rounds (15 * 250 words * 2 debaters = ~7500 words)
        if len(self.round_history) > 15:
            self.round_history = self.round_history[-15:]
            self.debater_a_history = self.debater_a_history[-15:]
            self.debater_b_history = self.debater_b_history[-15:]
            self.scoring_history = self.scoring_history[-15:]


@dataclass
class DebateState:
    """Manages the overall state of a debate."""
    topic: str
    debater_a_name: str
    debater_b_name: str
    max_rounds: int = 20
    score_threshold: float = 0.7
    current_round: int = 0
    is_active: bool = True
    winner: Optional[str] = None
    termination_reason: Optional[str] = None
    context: DebateContext = field(default_factory=DebateContext)
    
    def add_round(self, round_data: RoundData) -> None:
        """Add a round and update state."""
        self.context.add_round(round_data)
        self.current_round = round_data.round_number
        
        # Check termination conditions
        self._check_termination_conditions(round_data)
    
    def _check_termination_conditions(self, round_data: RoundData) -> None:
        """Check if debate should terminate."""
        # Check score threshold using average scores
        if not self.context.scoring_history:
            return
            
        debater_a_cumulative = sum(score.get("debater_a", 0) for score in self.context.scoring_history) / len(self.context.scoring_history)
        debater_b_cumulative = sum(score.get("debater_b", 0) for score in self.context.scoring_history) / len(self.context.scoring_history)
        
        if debater_a_cumulative >= self.score_threshold:
            self.is_active = False
            self.winner = self.debater_a_name
            self.termination_reason = f"Score threshold reached: {debater_a_cumulative:.2f}"
        elif debater_b_cumulative >= self.score_threshold:
            self.is_active = False
            self.winner = self.debater_b_name
            self.termination_reason = f"Score threshold reached: {debater_b_cumulative:.2f}"
        elif self.current_round >= self.max_rounds:
            self.is_active = False
            self.winner = "Tie" if abs(debater_a_cumulative - debater_b_cumulative) < 0.1 else (
                self.debater_a_name if debater_a_cumulative > debater_b_cumulative else self.debater_b_name
            )
            self.termination_reason = f"Maximum rounds reached: {self.max_rounds}"
    
    def get_cumulative_scores(self) -> Dict[str, float]:
        """Get cumulative scores for both debaters."""
        # Calculate average scores instead of sum
        if not self.context.scoring_history:
            return {"debater_a": 0.0, "debater_b": 0.0}
        
        debater_a_cumulative = sum(score.get("debater_a", 0) for score in self.context.scoring_history) / len(self.context.scoring_history)
        debater_b_cumulative = sum(score.get("debater_b", 0) for score in self.context.scoring_history) / len(self.context.scoring_history)
        
        return {
            "debater_a": round(debater_a_cumulative, 3),
            "debater_b": round(debater_b_cumulative, 3)
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "topic": self.topic,
            "debater_a_name": self.debater_a_name,
            "debater_b_name": self.debater_b_name,
            "max_rounds": self.max_rounds,
            "score_threshold": self.score_threshold,
            "current_round": self.current_round,
            "is_active": self.is_active,
            "winner": self.winner,
            "termination_reason": self.termination_reason,
            "cumulative_scores": self.get_cumulative_scores(),
            "round_history": [round_data.to_dict() for round_data in self.context.round_history]
        }
