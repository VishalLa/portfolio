from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

from langchain_core.tools import tool

DATA_DIR = Path(__file__).resolve().parent / "data"
PROJECT_DIR = DATA_DIR / "projects"

ALIASES = {
    "hospitalmanagementsystem": "HMS",
    "trekking": "TMS",
    "trekkingmanagementapplication": "TMS",
    "mathaiprototype": "MathAI",
    "musicclassification": "dlgenAI",
    "audiotransformer": "dlgenAI",
    "codingagent": "backend-agent",
    "localaicodingagent": "backend-agent",
    "bankreconciliation": "FinSync",
    "amlplatform": "flow-matrix",
}


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _files() -> dict[str, Path]:
    return {
        p.stem: p for p in sorted(PROJECT_DIR.glob("*.md")) if p.is_file()
    }


def project_names() -> list[str]:
    return list(_files())


def resolve_project(name: str) -> Optional[Path]:
    """Map a loose project name to its markdown file, or None."""
    files = _files()
    key = _norm(re.sub(r"\.md$", "", name.strip(), flags=re.I))
    if not key:
        return None

    for stem, path in files.items():          # exact (case/spacing-insensitive)
        if _norm(stem) == key:
            return path
        
    if key in ALIASES and ALIASES[key] in files:   # known nicknames
        return files[ALIASES[key]]
    
    if len(key) >= 3:                          # loose substring match
        for stem, path in files.items():
            if key in _norm(stem) or _norm(stem) in key:
                return path
            
    return None


@tool
def list_projects() -> str:
    """List the names of all available projects."""
    names = project_names()
    return "\n".join(names) if names else "No projects found."


@tool
def get_project(project_name: str) -> str:
    """Get the full details of ONE project (tech stack, features, architecture,
    challenges). Use a name from the project list, e.g. FinSync, flow-matrix,
    backend-agent, dlgenAI, HMS, MathAI, TMS."""
    
    path = resolve_project(project_name)
    if path is None:
        return (
            f"Project '{project_name}' was not found. "
            f"Available projects: {', '.join(project_names())}"
        )
    return path.read_text(encoding="utf-8")
