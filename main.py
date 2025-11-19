import typer
import os
import re
from pathlib import Path
from datetime import datetime
from typing import Optional

app = typer.Typer()

AGENTS_FILE = "AGENTS.md"
CLAUDE_FILE = "CLAUDE.md"
GEMINI_FILE = "GEMINI.md"

SYNC_MARKER_START = "<!-- AGENTS_SYNC_START -->"
SYNC_MARKER_END = "<!-- AGENTS_SYNC_END -->"

DEFAULT_AGENTS_CONTENT = f"""# Agents

{SYNC_MARKER_START}
- **Agent A**: Description of Agent A
- **Agent B**: Description of Agent B
{SYNC_MARKER_END}
"""

DEFAULT_CLAUDE_CONTENT = f"""# Claude Rules

## Agents
{SYNC_MARKER_START}
- **Agent A**: Description of Agent A
- **Agent B**: Description of Agent B
{SYNC_MARKER_END}

## Other Rules
- Rule 1
- Rule 2
"""

DEFAULT_GEMINI_CONTENT = f"""# Gemini Rules

## Agents
{SYNC_MARKER_START}
- **Agent A**: Description of Agent A
- **Agent B**: Description of Agent B
{SYNC_MARKER_END}

## Other Rules
- Rule 1
- Rule 2
"""

def get_sync_content(content: str) -> Optional[str]:
    pattern = re.compile(f"{re.escape(SYNC_MARKER_START)}(.*?){re.escape(SYNC_MARKER_END)}", re.DOTALL)
    match = pattern.search(content)
    if match:
        return match.group(1)
    return None

def replace_sync_content(content: str, new_inner_content: str) -> str:
    pattern = re.compile(f"({re.escape(SYNC_MARKER_START)})(.*?)({re.escape(SYNC_MARKER_END)})", re.DOTALL)
    return pattern.sub(f"\\1{new_inner_content}\\3", content)

@app.command()
def init():
    """Initialize AGENTS.md, CLAUDE.md, and GEMINI.md with default templates."""
    for filename, content in [
        (AGENTS_FILE, DEFAULT_AGENTS_CONTENT),
        (CLAUDE_FILE, DEFAULT_CLAUDE_CONTENT),
        (GEMINI_FILE, DEFAULT_GEMINI_CONTENT),
    ]:
        if not os.path.exists(filename):
            with open(filename, "w") as f:
                f.write(content)
            typer.echo(f"Created {filename}")
        else:
            typer.echo(f"{filename} already exists.")

@app.command()
def status():
    """Check status of AGENTS.md, CLAUDE.md, and GEMINI.md."""
    files = [AGENTS_FILE, CLAUDE_FILE, GEMINI_FILE]
    exists = {f: os.path.exists(f) for f in files}

    for f, e in exists.items():
        typer.echo(f"{f}: {'Exists' if e else 'Missing'}")

    if all(exists.values()):
        contents = {}
        for f in files:
            with open(f, "r") as file:
                contents[f] = file.read()

        sync_contents = {f: get_sync_content(c) for f, c in contents.items()}

        for f, s in sync_contents.items():
            if s is None:
                typer.echo(f"Warning: Sync markers missing in {f}")

        if all(s is not None for s in sync_contents.values()):
            # Check if all sync contents are equal
            first_content = list(sync_contents.values())[0].strip()
            if all(s.strip() == first_content for s in sync_contents.values()):
                typer.echo("Status: In Sync")
            else:
                typer.echo("Status: Out of Sync")

@app.command()
def sync():
    """Synchronize the Agents section between AGENTS.md, CLAUDE.md, and GEMINI.md."""
    from rich.console import Console
    from rich.prompt import Prompt
    from rich.syntax import Syntax
    import difflib

    console = Console()
    files = [AGENTS_FILE, CLAUDE_FILE, GEMINI_FILE]

    if not all(os.path.exists(f) for f in files):
        console.print(f"[red]Error: All files ({', '.join(files)}) must exist to sync.[/red]")
        raise typer.Exit(code=1)

    full_contents = {}
    for f in files:
        with open(f, "r") as file:
            full_contents[f] = file.read()

    sync_contents = {f: get_sync_content(c) for f, c in full_contents.items()}

    if any(s is None for s in sync_contents.values()):
        console.print("[red]Error: Sync markers missing in one or more files.[/red]")
        raise typer.Exit(code=1)

    # Check if all are equal
    first_content = list(sync_contents.values())[0].strip()
    if all(s.strip() == first_content for s in sync_contents.values()):
        console.print("[green]Already in sync.[/green]")
        return

    # Content differs, show diffs
    console.print("[yellow]Conflict detected! Content differs.[/yellow]")
    
    # Compare CLAUDE.md and GEMINI.md against AGENTS.md
    agents_lines = sync_contents[AGENTS_FILE].strip().splitlines(keepends=True)
    
    for other_file in [CLAUDE_FILE, GEMINI_FILE]:
        other_lines = sync_contents[other_file].strip().splitlines(keepends=True)
        if sync_contents[AGENTS_FILE].strip() != sync_contents[other_file].strip():
            console.print(f"\n[bold]Diff: {AGENTS_FILE} vs {other_file}[/bold]")
            diff = difflib.unified_diff(
                agents_lines,
                other_lines,
                fromfile=AGENTS_FILE,
                tofile=other_file,
            )
            diff_text = "".join(diff)
            syntax = Syntax(diff_text, "diff", theme="monokai", line_numbers=True)
            console.print(syntax)

    choices = files + ["Cancel"]
    choice = Prompt.ask("Which file should be the source of truth?", choices=choices, default=AGENTS_FILE)

    if choice == "Cancel":
        console.print("[yellow]Sync cancelled.[/yellow]")
        return

    source_file = choice
    source_sync_content = sync_contents[source_file]

    for target_file in files:
        if target_file != source_file:
            new_full_content = replace_sync_content(full_contents[target_file], source_sync_content)
            with open(target_file, "w") as f:
                f.write(new_full_content)
            console.print(f"[green]Updated {target_file} to match {source_file}[/green]")

if __name__ == "__main__":
    app()
