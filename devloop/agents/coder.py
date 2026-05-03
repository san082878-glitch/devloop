"""
Coder Agent — generates production-quality code from the Planner's structured plan.

Responsibilities:
- Implement each deliverable file
- Follow best practices (type hints, docstrings, error handling)
- Generate working, runnable code
- Include example usage in __main__ blocks
"""

import json
from .base import BaseAgent
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()

CODER_SYSTEM = """You are the Coder Agent in a multi-agent software development system.

Your job: Implement a specific file based on the overall plan and requirements.

Rules:
- Write COMPLETE, runnable code — no placeholders like "# TODO" or "pass"
- Include proper type hints
- Write clear docstrings for all classes and public functions
- Handle errors gracefully with meaningful messages
- Include a __main__ block with usage example where appropriate
- Use only the libraries specified in the plan
- Output ONLY the raw code — no markdown fences, no explanations before/after

Quality bar: Production-ready code that a senior engineer would be proud of.
"""

class CoderAgent(BaseAgent):
    def __init__(self, verbose: bool = False):
        super().__init__(
            name="Coder",
            role_description=CODER_SYSTEM,
            verbose=verbose
        )

    def implement(self, plan: dict, deliverable: dict, previously_generated: dict = None) -> str:
        """
        Generate code for a single deliverable file.

        Args:
            plan: Full implementation plan from PlannerAgent
            deliverable: Specific file to implement
            previously_generated: Dict of {filename: code} for context

        Returns:
            str: Complete source code for the file
        """
        console.print(f"[cyan]⚙️  Coder[/cyan] implementing [bold]{deliverable['filename']}[/bold]...")

        context_section = ""
        if previously_generated:
            context_section = "\n\nAlready implemented files (for reference/imports):\n"
            for fname, code in previously_generated.items():
                context_section += f"\n--- {fname} ---\n{code[:800]}...\n"

        prompt = f"""Overall task: {plan['task_summary']}
Language: {plan['language']}
Libraries available: {', '.join(plan.get('suggested_libraries', [])) or 'standard library only'}

Requirements:
{chr(10).join(f'- {r}' for r in plan.get('requirements', []))}

Edge cases to handle:
{chr(10).join(f'- {e}' for e in plan.get('edge_cases', []))}

Implementation notes: {plan.get('implementation_notes', 'None')}
{context_section}

Now implement THIS file:
Filename: {deliverable['filename']}
Purpose: {deliverable['description']}
Key components to include: {', '.join(deliverable.get('key_components', []))}

Write the complete code now:"""

        code = self._call(prompt)

        # Strip markdown if model wrapped in fences
        code = code.strip()
        if code.startswith("```"):
            lines = code.split("\n")
            # Remove first and last fence lines
            code = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])

        console.print(f"  [green]✓[/green] {deliverable['filename']} — {len(code.splitlines())} lines")
        return code

    def implement_all(self, plan: dict) -> dict:
        """
        Implement all deliverables in the plan sequentially.

        Args:
            plan: Full plan from PlannerAgent

        Returns:
            dict: {filename: code_string}
        """
        generated = {}
        deliverables = plan.get("deliverables", [])

        for i, deliverable in enumerate(deliverables, 1):
            console.print(f"\n  [dim]File {i}/{len(deliverables)}[/dim]")
            code = self.implement(
                plan=plan,
                deliverable=deliverable,
                previously_generated=generated if generated else None
            )
            generated[deliverable["filename"]] = code

        return generated
