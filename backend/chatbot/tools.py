from __future__ import annotations

from pathlib import Path
from langchain_core.tools import tool

PROJECT_DIR = Path(__file__).resolve().parent / "data" / "projects"


@tool
def list_projects() -> str:
    """List the names of all available projects."""
    
    projects = [
        project.stem for project in PROJECT_DIR.glob("*.md") if project.is_file() 
    ]
    if not projects:
        return "No project found in project dir"
    
    return "\n".join(projects)
    

@tool
def get_project(project_name: str) -> str:
    """Get the complete Markdown content for a project by name."""

    name = project_name.strip()
    if not name:
        return "Project name cannot be empty."

    filename = name if name.lower().endswith(".md") else f"{name}.md"
    project_path = (PROJECT_DIR / filename).resolve()
    if project_path.parent != PROJECT_DIR.resolve() or not project_path.is_file():
        return f"Project '{project_name}' was not found. Use list_projects to see available projects."

    return project_path.read_text(encoding="utf-8")
