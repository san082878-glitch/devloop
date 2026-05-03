"""
Critic Agent — reviews generated code and produces an improved version.

Responsibilities:
- Identify bugs, anti-patterns, and missing error handling
- Check alignment with original requirements
- Rewrite/improve code where needed
- Return both critique and refined code
"""

import json
from .base import BaseAgent
from rich.console import Console

console = Console()

CRITIC_SYSTEM = """You are the Critic Agent in a multi-agent software development system.

Your job: Review code written by the Coder Agent and improve it.

Output ONLY valid JSON in this exact schema:
{
  "score": 1-10,
  "issues": [
    {"severity": "critical|major|minor", "description": "Issue description", "location": "function/line hint"}
  ],
  "improvements_summary": "What was changed and why",
  "refined_code": "...complete improved code here..."
}

Review checklist:
- Correctness: Does the logic actually work? Any off-by-one errors, wrong conditions?
- Robustness: Are exceptions handled? What happens with bad input?
- Completeness: Are all requirements from the plan implemented?
- Style: Consistent naming, clear docstrings, readable structure?
- Security: No obvious vulnerabilities (SQL injection, path traversal, etc.)
- Performance: Any obvious inefficiencies for the expected use case?

The refined_code must be the COMPLETE improved file — not a diff, the whole thing.
"""

class CriticAgent(BaseAgent):
    def __init__(self, verbose: bool = False):
        super().__init__(
            name="Critic",
            role_description=CRITIC_SYSTEM,
            verbose=verbose
        )

    def review(self, filename: str, code: str, plan: dict) -> dict:
        """
        Review a single file and return critique + improved code.

        Args:
            filename: Name of the file being reviewed
            code: Source code to review
            plan: Original plan for context

        Returns:
            dict: {score, issues, improvements_summary, refined_code}
        """
        console.print(f"[cyan]🔍 Critic[/cyan] reviewing [bold]{filename}[/bold]...")

        prompt = f"""Original task: {plan['task_summary']}

Requirements:
{chr(10).join(f'- {r}' for r in plan.get('requirements', []))}

File to review: {filename}
---
{code}
---

Review this code and return your critique + refined version as JSON."""

        raw = self._call(prompt)

        # Strip markdown fences
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip().rstrip("```").strip()

        try:
            result = json.loads(raw)
        except json.JSONDecodeError:
            # Fallback: code was fine, return as-is
            console.print(f"  [yellow]Note: Could not parse critique JSON, keeping original code[/yellow]")
            result = {
                "score": 7,
                "issues": [],
                "improvements_summary": "Unable to parse critique; original code retained.",
                "refined_code": code
            }

        score = result.get("score", "?")
        issues = result.get("issues", [])
        critical = sum(1 for i in issues if i.get("severity") == "critical")
        major = sum(1 for i in issues if i.get("severity") == "major")

        console.print(
            f"  [green]✓[/green] Score: [bold]{score}/10[/bold]  "
            f"Issues: {critical} critical, {major} major, {len(issues)-critical-major} minor"
        )

        if self.verbose and issues:
            for issue in issues:
                color = "red" if issue['severity'] == 'critical' else "yellow"
                console.print(f"    [{color}]• [{issue['severity']}][/{color}] {issue['description']}")

        return result

    def review_all(self, generated_files: dict, plan: dict) -> dict:
        """
        Review all generated files.

        Args:
            generated_files: {filename: code}
            plan: Original plan

        Returns:
            dict: {filename: {score, issues, improvements_summary, refined_code}}
        """
        results = {}
        files = list(generated_files.items())

        for i, (filename, code) in enumerate(files, 1):
            console.print(f"\n  [dim]File {i}/{len(files)}[/dim]")
            review = self.review(filename, code, plan)
            results[filename] = review

        return results
