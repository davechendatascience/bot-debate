#!/usr/bin/env python3
"""CLI for running LLM debates."""

import asyncio
import argparse
import os
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from src.bot_debate.debaters.perplexity_debater import PerplexityDebater
from src.bot_debate.scorers.perplexity_scorer import PerplexityScorer
from src.bot_debate.core.debate_state import DebateState
from src.bot_debate.utils.formatters import DebateFormatter

# Load environment variables
load_dotenv()

console = Console()

async def run_debate(topic: str, max_rounds: int = 20, score_threshold: float = 0.7):
    """Run a debate between two LLMs."""
    
    # Get API key
    api_key = os.getenv('PERPLEXITY_API_KEY')
    if not api_key:
        console.print("[red]Error: PERPLEXITY_API_KEY not found in environment variables[/red]")
        return
    
    # Initialize components
    debater_a = PerplexityDebater(name="Debater A", position="For", api_key=api_key)
    debater_b = PerplexityDebater(name="Debater B", position="Against", api_key=api_key)
    scorer = PerplexityScorer(api_key=api_key)
    formatter = DebateFormatter()
    
    # Initialize debate state
    debate_state = DebateState(
        topic=topic,
        debater_a_name="Debater A",
        debater_b_name="Debater B",
        max_rounds=max_rounds,
        score_threshold=score_threshold
    )
    
    console.print(f"\n[bold blue]Starting debate: {topic}[/bold blue]")
    console.print(f"Max rounds: {max_rounds}, Score threshold: {score_threshold}")
    console.print("=" * 80)
    
    round_number = 1
    
    while round_number <= max_rounds:
        console.print(f"\n[bold yellow]Round {round_number}[/bold yellow]")
        console.print("-" * 40)
        
        # Get context for each debater
        context_a = debate_state.context.get_debater_context("debater_a")
        context_b = debate_state.context.get_debater_context("debater_b")
        
        # Generate arguments
        console.print("[cyan]Generating arguments...[/cyan]")
        argument_a = await debater_a.generate_argument(
            topic=topic,
            context=context_a,
            round_number=round_number
        )
        
        argument_b = await debater_b.generate_argument(
            topic=topic,
            context=context_b,
            round_number=round_number
        )
        
        # Display arguments
        console.print(f"\n[bold green]Debater A (For):[/bold green]")
        console.print(Panel(argument_a, title="Argument A", border_style="green"))
        
        console.print(f"\n[bold red]Debater B (Against):[/bold red]")
        console.print(Panel(argument_b, title="Argument B", border_style="red"))
        
        # Score the round
        console.print("[cyan]Scoring round...[/cyan]")
        scores, reasoning = await scorer.score_round(
            debater_a_argument=argument_a,
            debater_b_argument=argument_b,
            topic=topic,
            context=debate_state.context.get_scoring_context()
        )
        
        # Display scores
        console.print(f"\n[bold blue]Round {round_number} Scores:[/bold blue]")
        console.print(f"Debater A: {scores['debater_a']:.3f}")
        console.print(f"Debater B: {scores['debater_b']:.3f}")
        console.print(f"Total: {scores['debater_a'] + scores['debater_b']:.3f}")
        
        # Display reasoning
        console.print(f"\n[bold blue]Scorer Reasoning:[/bold blue]")
        console.print(Panel(reasoning, title="Reasoning", border_style="blue"))
        
        # Update debate state
        from src.bot_debate.core.debate_state import RoundData
        round_data = RoundData(
            round_number=round_number,
            debater_a_argument=argument_a,
            debater_b_argument=argument_b,
            scores=scores,
            scoring_reasoning=reasoning
        )
        debate_state.add_round(round_data)
        
        # Check termination conditions
        cumulative_scores = debate_state.get_cumulative_scores()
        console.print(f"\n[bold magenta]Cumulative Scores:[/bold magenta]")
        console.print(f"Debater A: {cumulative_scores['debater_a']:.3f}")
        console.print(f"Debater B: {cumulative_scores['debater_b']:.3f}")
        
        # Check if debate should end
        if (cumulative_scores['debater_a'] >= score_threshold or 
            cumulative_scores['debater_b'] >= score_threshold):
            winner = "Debater A" if cumulative_scores['debater_a'] >= score_threshold else "Debater B"
            console.print(f"\n[bold green]🎉 Debate ended! {winner} wins with score {max(cumulative_scores.values()):.3f}[/bold green]")
            break
        
        round_number += 1
    
    if round_number > max_rounds:
        console.print(f"\n[bold yellow]⏰ Debate ended due to maximum rounds ({max_rounds})[/bold yellow]")
        final_scores = debate_state.get_cumulative_scores()
        if final_scores['debater_a'] > final_scores['debater_b']:
            console.print(f"[bold green]Debater A wins with {final_scores['debater_a']:.3f}[/bold green]")
        elif final_scores['debater_b'] > final_scores['debater_a']:
            console.print(f"[bold green]Debater B wins with {final_scores['debater_b']:.3f}[/bold green]")
        else:
            console.print(f"[bold yellow]It's a tie! Both debaters scored {final_scores['debater_a']:.3f}[/bold yellow]")
    
    # Final summary
    console.print(f"\n[bold blue]Final Summary:[/bold blue]")
    console.print(f"Total rounds: {len(debate_state.context.round_history)}")
    console.print(f"Final scores: {debate_state.get_cumulative_scores()}")

def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="Run an LLM debate")
    parser.add_argument("topic", help="Debate topic")
    parser.add_argument("--max-rounds", type=int, default=20, help="Maximum number of rounds")
    parser.add_argument("--score-threshold", type=float, default=0.7, help="Score threshold to end debate")
    
    args = parser.parse_args()
    
    asyncio.run(run_debate(
        topic=args.topic,
        max_rounds=args.max_rounds,
        score_threshold=args.score_threshold
    ))

if __name__ == "__main__":
    main()
