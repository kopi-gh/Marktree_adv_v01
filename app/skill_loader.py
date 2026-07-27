from __future__ import annotations

from pathlib import Path


SKILL_PATH = Path(__file__).resolve().parent.parent / "skills" / "amazon_ppc_analysis" / "SKILL.md"


def load_skill() -> str:
    """Read and return the SKILL.md content as text."""
    if not SKILL_PATH.exists():
        raise FileNotFoundError(f"Skill file not found: {SKILL_PATH}")
    return SKILL_PATH.read_text(encoding="utf-8")
