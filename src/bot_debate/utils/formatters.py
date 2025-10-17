"""Formatters for debate output and display."""

from typing import Dict, Any, List
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.columns import Columns
from rich import box


class DebateFormatter:
    """Formats debate content for display."""
    
    def __init__(self):
        self.console = Console()
    
    def format_round_header(self, round_number: int, topic: str) -> Panel:
        """Format the header for a debate round."""
        header_text = f"Round {round_number}"
        subtitle = f"Topic: {topic}"
        
        return Panel(
            f"[bold blue]{header_text}[/bold blue]\n[dim]{subtitle}[/dim]",
            title="🤖 Debate Round",
            border_style="blue",
            box=box.ROUNDED
        )
    
    def format_arguments(self, 
                        debater_a_name: str, 
                        debater_b_name: str,
                        argument_a: str, 
                        argument_b: str) -> Columns:
        """Format arguments side by side."""
        
        # Format debater A argument
        panel_a = Panel(
            argument_a,
            title=f"[green]{debater_a_name}[/green]",
            border_style="green",
            box=box.ROUNDED
        )
        
        # Format debater B argument
        panel_b = Panel(
            argument_b,
            title=f"[red]{debater_b_name}[/red]",
            border_style="red",
            box=box.ROUNDED
        )
        
        return Columns([panel_a, panel_b], equal=True, expand=True)
    
    def format_scores(self, scores: Dict[str, float], reasoning: str) -> Table:
        """Format scoring results."""
        table = Table(title="📊 Round Scores", box=box.ROUNDED)
        table.add_column("Debater", style="cyan", no_wrap=True)
        table.add_column("Score", style="magenta", justify="center")
        table.add_column("Percentage", style="green", justify="center")
        
        for debater, score in scores.items():
            percentage = f"{score * 100:.1f}%"
            table.add_row(debater, f"{score:.3f}", percentage)
        
        return table
    
    def format_scoring_reasoning(self, reasoning: str) -> Panel:
        """Format scoring reasoning."""
        return Panel(
            reasoning,
            title="🧠 Scoring Reasoning",
            border_style="yellow",
            box=box.ROUNDED
        )
    
    def format_debate_summary(self, state: Dict[str, Any]) -> Panel:
        """Format overall debate summary."""
        winner = state.get('winner', 'Tie')
        rounds = state.get('current_round', 0)
        reason = state.get('termination_reason', 'Unknown')
        
        cumulative_scores = state.get('cumulative_scores', {})
        score_text = "\n".join([
            f"{debater}: {score:.3f}" 
            for debater, score in cumulative_scores.items()
        ])
        
        content = f"""
[bold]Winner:[/bold] {winner}
[bold]Rounds:[/bold] {rounds}
[bold]Reason:[/bold] {reason}

[bold]Final Scores:[/bold]
{score_text}
        """.strip()
        
        return Panel(
            content,
            title="🏆 Debate Summary",
            border_style="green" if winner != "Tie" else "yellow",
            box=box.ROUNDED
        )
    
    def format_progress_bar(self, current: int, total: int) -> str:
        """Format a simple progress bar."""
        if total == 0:
            return "Progress: 0%"
        
        percentage = (current / total) * 100
        filled = int((current / total) * 20)
        bar = "█" * filled + "░" * (20 - filled)
        
        return f"Progress: [{bar}] {percentage:.1f}% ({current}/{total})"
    
    def print_round(self, 
                   round_number: int,
                   topic: str,
                   debater_a_name: str,
                   debater_b_name: str,
                   argument_a: str,
                   argument_b: str,
                   scores: Dict[str, float],
                   reasoning: str) -> None:
        """Print a complete round with all formatting."""
        
        # Round header
        self.console.print(self.format_round_header(round_number, topic))
        self.console.print()
        
        # Arguments
        self.console.print(self.format_arguments(
            debater_a_name, debater_b_name, argument_a, argument_b
        ))
        self.console.print()
        
        # Scores
        self.console.print(self.format_scores(scores, reasoning))
        self.console.print()
        
        # Reasoning
        self.console.print(self.format_scoring_reasoning(reasoning))
        self.console.print()
    
    def print_debate_end(self, state: Dict[str, Any]) -> None:
        """Print the final debate summary."""
        self.console.print(self.format_debate_summary(state))
