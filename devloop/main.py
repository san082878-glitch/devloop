#!/usr/bin/env python3
"""
DevLoop - Multi-Agent Autonomous Code Generation Framework
Run: python main.py "your task description"
"""

import sys
import os
import argparse
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.markdown import Markdown

from agents.planner import PlannerAgent
from agents.coder import CoderAgent
from agents.critic import CriticAgent
from agents.orchestrator import Orchestrator
from utils.output import save_output, display_summary

console = Console()

def main():
    parser = argparse.ArgumentParser(
        description="DevLoop: Autonomous multi-agent coding assistant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py "Build a REST API client for weather data with caching"
  python main.py "Create a CSV data cleaner that handles missing values" --output ./output
  python main.py "Write a Redis-based rate limiter class" --iterations 2
        """
    )
    parser.add_argument("task", help="Natural language description of what to build")
    parser.add_argument("--output", default="./output", help="Output directory (default: ./output)")
    parser.add_argument("--iterations", type=int, default=1, help="Critic-refine iterations (default: 1)")
    parser.add_argument("--verbose", action="store_true", help="Show detailed agent thinking")
    parser.add_argument("--no-save", action="store_true", help="Print output only, don't save files")
    args = parser.parse_args()

    # Banner
    console.print(Panel.fit(
        "[bold cyan]DevLoop[/bold cyan] [dim]— Multi-Agent Code Generation[/dim]\n"
        "[dim]Planner → Coder → Critic → Output[/dim]",
        border_style="cyan"
    ))
    console.print()

    # Check API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        console.print("[red]❌ ANTHROPIC_API_KEY not set. Copy .env.example → .env and add your key.[/red]")
        sys.exit(1)

    # Run orchestration
    orchestrator = Orchestrator(
        verbose=args.verbose,
        iterations=args.iterations
    )

    try:
        result = orchestrator.run(task=args.task)

        # Display results
        console.print()
        display_summary(result, console)

        # Save files
        if not args.no_save:
            saved_paths = save_output(result, args.output)
            console.print(f"\n[green]✅ Files saved to:[/green] [bold]{args.output}/[/bold]")
            for path in saved_paths:
                console.print(f"   [dim]→[/dim] {path}")

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user.[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
