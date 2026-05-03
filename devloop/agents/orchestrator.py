"""
Orchestrator — coordinates the Planner → Coder → Critic pipeline.

Controls execution flow, iteration loops, and assembles the final result.
"""

from rich.console import Console
from rich.rule import Rule

from .planner import PlannerAgent
from .coder import CoderAgent
from .critic import CriticAgent

console = Console()


class Orchestrator:
    """
    Runs the full multi-agent pipeline:
      1. PlannerAgent  — understand task, define deliverables
      2. CoderAgent    — implement each file
      3. CriticAgent   — review and refine (optionally repeated)
    """

    def __init__(self, verbose: bool = False, iterations: int = 1):
        self.verbose = verbose
        self.iterations = max(1, iterations)
        self.planner = PlannerAgent(verbose=verbose)
        self.coder = CoderAgent(verbose=verbose)
        self.critic = CriticAgent(verbose=verbose)

    def run(self, task: str) -> dict:
        """
        Execute the full pipeline for a given task.

        Args:
            task: Natural language task description

        Returns:
            dict: {
                'task': str,
                'plan': dict,
                'files': {filename: final_code},
                'reviews': {filename: review_result},
                'stats': {total_lines, total_files, avg_score}
            }
        """
        console.print(Rule("[bold]Step 1: Planning[/bold]", style="cyan"))
        plan = self.planner.plan(task)

        console.print()
        console.print(Rule("[bold]Step 2: Code Generation[/bold]", style="cyan"))
        generated = self.coder.implement_all(plan)

        all_reviews = {}
        current_files = generated

        for iteration in range(self.iterations):
            console.print()
            label = f"Step 3: Code Review" if iteration == 0 else f"Step 3b: Re-review (iteration {iteration+1})"
            console.print(Rule(f"[bold]{label}[/bold]", style="cyan"))

            reviews = self.critic.review_all(current_files, plan)
            all_reviews = reviews

            # Use refined code for next iteration
            current_files = {
                fname: review.get("refined_code", current_files[fname])
                for fname, review in reviews.items()
            }

        # Compute stats
        total_lines = sum(len(code.splitlines()) for code in current_files.values())
        scores = [r.get("score", 0) for r in all_reviews.values() if isinstance(r.get("score"), (int, float))]
        avg_score = round(sum(scores) / len(scores), 1) if scores else "N/A"

        return {
            "task": task,
            "plan": plan,
            "files": current_files,
            "reviews": all_reviews,
            "stats": {
                "total_lines": total_lines,
                "total_files": len(current_files),
                "avg_score": avg_score
            }
        }
