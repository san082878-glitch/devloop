"""
Planner Agent — decomposes a high-level task into a structured implementation plan.

Responsibilities:
- Understand the user's intent
- Define clear deliverables (files, functions, classes)
- Identify edge cases and requirements
- Output a structured plan consumed by CoderAgent
"""

import json
from .base import BaseAgent
from rich.console import Console

console = Console()

PLANNER_SYSTEM = """You are the Planner Agent in a multi-agent software development system.

Your job: Take a natural language task and produce a PRECISE, structured implementation plan.

Output ONLY valid JSON in this exact schema:
{
  "task_summary": "One sentence summary of what will be built",
  "language": "python | javascript | typescript | etc",
  "deliverables": [
    {
      "filename": "example.py",
      "description": "What this file contains",
      "key_components": ["ClassName", "function_name", "..."]
    }
  ],
  "requirements": ["requirement 1", "requirement 2"],
  "edge_cases": ["edge case 1", "edge case 2"],
  "suggested_libraries": ["lib1", "lib2"],
  "implementation_notes": "Any special considerations for the coder"
}

Rules:
- Be specific and actionable
- List realistic, importable libraries only
- Include at least one test file in deliverables
- No prose, only JSON
"""

class PlannerAgent(BaseAgent):
    def __init__(self, verbose: bool = False):
        super().__init__(
            name="Planner",
            role_description=PLANNER_SYSTEM,
            verbose=verbose
        )

    def plan(self, task: str) -> dict:
        """
        Decompose a task into a structured plan.

        Args:
            task: Natural language task description

        Returns:
            dict: Structured plan with deliverables, requirements, etc.
        """
        console.print(f"[cyan]🧠 Planner[/cyan] analyzing task...")

        prompt = f"""Task to implement:
{task}

Produce the implementation plan as JSON now."""

        raw = self._call(prompt)

        # Strip markdown fences if present
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip().rstrip("```").strip()

        try:
            plan = json.loads(raw)
        except json.JSONDecodeError as e:
            console.print(f"[yellow]Warning: Could not parse plan JSON, using fallback. ({e})[/yellow]")
            plan = {
                "task_summary": task,
                "language": "python",
                "deliverables": [{"filename": "solution.py", "description": "Main implementation", "key_components": []}],
                "requirements": [],
                "edge_cases": [],
                "suggested_libraries": [],
                "implementation_notes": raw
            }

        if self.verbose:
            console.print(f"[dim]Plan: {json.dumps(plan, indent=2)}[/dim]")

        console.print(f"  [green]✓[/green] Plan ready: {len(plan.get('deliverables', []))} files, "
                      f"{len(plan.get('requirements', []))} requirements")
        return plan
