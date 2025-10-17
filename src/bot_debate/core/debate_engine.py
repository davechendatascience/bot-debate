"""Main debate engine that orchestrates the debate process."""

import asyncio
from typing import List, Optional, Dict, Any
from .debate_state import DebateState, RoundData
from .debate_observer import DebateObserver
from ..debaters.base_debater import BaseDebater
from ..scorers.base_scorer import BaseScorer


class DebateEngine:
    """Orchestrates the entire debate process."""
    
    def __init__(self, observers: Optional[List[DebateObserver]] = None):
        self.observers = observers or []
        self.state: Optional[DebateState] = None
    
    def add_observer(self, observer: DebateObserver) -> None:
        """Add an observer to the debate."""
        self.observers.append(observer)
    
    def remove_observer(self, observer: DebateObserver) -> None:
        """Remove an observer from the debate."""
        if observer in self.observers:
            self.observers.remove(observer)
    
    async def start_debate(self, 
                          topic: str,
                          debater_a: BaseDebater,
                          debater_b: BaseDebater,
                          scorer: BaseScorer,
                          max_rounds: int = 20,
                          score_threshold: float = 0.7) -> DebateState:
        """Start a new debate."""
        
        # Initialize debate state
        self.state = DebateState(
            topic=topic,
            debater_a_name=debater_a.name,
            debater_b_name=debater_b.name,
            max_rounds=max_rounds,
            score_threshold=score_threshold
        )
        
        # Set topic context
        self.state.context.topic_context = f"Topic: {topic}\nDebater A Position: {debater_a.position}\nDebater B Position: {debater_b.position}"
        
        # Notify observers
        for observer in self.observers:
            observer.on_round_start(1)
        
        # Run debate rounds
        while self.state.is_active:
            try:
                round_data = await self._execute_round(debater_a, debater_b, scorer)
                self.state.add_round(round_data)
                
                # Notify observers
                for observer in self.observers:
                    observer.on_round_complete(round_data)
                
            except Exception as e:
                # Notify observers of error
                for observer in self.observers:
                    observer.on_error(e, {"round": self.state.current_round})
                raise
        
        # Notify observers of debate end
        for observer in self.observers:
            observer.on_debate_end(self.state)
        
        return self.state
    
    async def _execute_round(self, 
                            debater_a: BaseDebater, 
                            debater_b: BaseDebater, 
                            scorer: BaseScorer) -> RoundData:
        """Execute a single debate round."""
        round_number = self.state.current_round + 1
        
        # Prepare context for each debater
        context_a = self.state.context.get_debater_context("debater_a")
        context_b = self.state.context.get_debater_context("debater_b")
        
        # Generate arguments in parallel
        tasks = [
            debater_a.generate_argument(
                topic=self.state.topic,
                context=context_a,
                round_number=round_number
            ),
            debater_b.generate_argument(
                topic=self.state.topic,
                context=context_b,
                round_number=round_number
            )
        ]
        
        arguments = await asyncio.gather(*tasks)
        debater_a_argument, debater_b_argument = arguments
        
        # Score the round
        scoring_context = self.state.context.get_scoring_context()
        scores, reasoning = await scorer.score_round(
            debater_a_argument=debater_a_argument,
            debater_b_argument=debater_b_argument,
            topic=self.state.topic,
            context=scoring_context
        )
        
        # Create round data
        round_data = RoundData(
            round_number=round_number,
            debater_a_argument=debater_a_argument,
            debater_b_argument=debater_b_argument,
            scores=scores,
            scoring_reasoning=reasoning
        )
        
        return round_data
    
    def get_current_state(self) -> Optional[DebateState]:
        """Get the current debate state."""
        return self.state
    
    def pause_debate(self) -> None:
        """Pause the debate."""
        if self.state:
            self.state.is_active = False
    
    def resume_debate(self) -> None:
        """Resume a paused debate."""
        if self.state and not self.state.winner:
            self.state.is_active = True
