"""Utilities for saving and displaying DevLoop output."""

import os
import json
from datetime import datetime
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.syntax import Syntax
from rich.rule import Rule

console = Console()


def save_output(result: dict, output_dir: str) -> list[str]:
    """
    Save all generated files plus a manifest to output_dir.

    Returns list of saved file paths.
    """
    # Create timestamped subdirectory
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    task_slug = result["task"][:30].strip().replace(" ", "_").replace("/", "_")
    run_dir = Path(output_dir) / f"{timestamp}_{task_slug}"
    run_dir.mkdir(parents=True, exist_ok=True)

    saved = []

    # Save each generated file
    for filename, code in result["files"].items():
        # Support nested paths (e.g., "utils/helpers.py")
        file_path = run_dir / filename
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(code, encoding="utf-8")
        saved.append(str(file_path))

    # Save manifest JSON
    manifest = {
        "task": result["task"],
        "generated_at": timestamp,
        "plan": result["plan"],
        "stats": result["stats"],
        "reviews": {
            fname: {k: v for k, v in review.items() if k != "refined_code"}
            for fname, review in result.get("reviews", {}).items()
        }
    }
    manifest_path = run_dir / "_devloop_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    saved.append(str(manifest_path))

    return saved


def display_summary(result: dict, c: Console = None):
    """Print a rich summary of the run results."""
    if c is None:
        c = console

    c.print(Rule("[bold green]Results[/bold green]", style="green"))

    stats = result.get("stats", {})
    plan = result.get("plan", {})

    # Summary panel
    c.print(Panel(
        f"[bold]Task:[/bold] {result['task']}\n"
        f"[bold]Language:[/bold] {plan.get('language', 'N/A')}\n"
        f"[bold]Files generated:[/bold] {stats.get('total_files', 0)}\n"
        f"[bold]Total lines:[/bold] {stats.get('total_lines', 0)}\n"
        f"[bold]Avg quality score:[/bold] {stats.get('avg_score', 'N/A')}/10",
        title="[green]Run Summary[/green]",
        border_style="green"
    ))

    # File table
    table = Table(title="Generated Files", show_header=True, header_style="bold cyan")
    table.add_column("File", style="white")
    table.add_column("Lines", justify="right")
    table.add_column("Score", justify="center")
    table.add_column("Issues", justify="center")

    reviews = result.get("reviews", {})
    for filename, code in result["files"].items():
        lines = len(code.splitlines())
        review = reviews.get(filename, {})
        score = str(review.get("score", "—"))
        issues = len(review.get("issues", []))
        score_color = "green" if score.isdigit() and int(score) >= 7 else "yellow"
        table.add_row(filename, str(lines), f"[{score_color}]{score}/10[/{score_color}]", str(issues))

    c.print(table)

    # Show first file preview
    if result["files"]:
        first_file, first_code = next(iter(result["files"].items()))
        ext = first_file.rsplit(".", 1)[-1] if "." in first_file else "text"
        lang_map = {"py": "python", "js": "javascript", "ts": "typescript", "sh": "bash"}
        lang = lang_map.get(ext, ext)

        preview_lines = first_code.splitlines()[:30]
        preview = "\n".join(preview_lines)
        if len(first_code.splitlines()) > 30:
            preview += f"\n\n# ... ({len(first_code.splitlines()) - 30} more lines)"

        c.print(f"\n[bold]Preview:[/bold] [cyan]{first_file}[/cyan]")
        c.print(Syntax(preview, lang, theme="monokai", line_numbers=True))
