"""Base debater interface."""

from abc import ABC, abstractmethod
from typing import Optional


class BaseDebater(ABC):
    """Abstract base class for debate participants."""
    
    def __init__(self, name: str, position: str):
        self.name = name
        self.position = position
    
    @abstractmethod
    async def generate_argument(self, 
                              topic: str, 
                              context: str, 
                              round_number: int) -> str:
        """
        Generate a debate argument.
        
        Args:
            topic: The debate topic
            context: Previous debate context
            round_number: Current round number
            
        Returns:
            The generated argument
        """
        pass
    
    def get_name(self) -> str:
        """Get the debater's name."""
        return self.name
    
    def get_position(self) -> str:
        """Get the debater's position."""
        return self.position
