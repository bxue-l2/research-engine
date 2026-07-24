"""Discovery and validation of research problems.

A "research problem" is a subdirectory of the ``researches/`` directory that
lives at the repository root. To be usable by the engine, a problem must
contain a ``README.md`` describing the problem statement.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# Output run dirs (see workspace.py) live alongside problems when the default
# output location is used; they must not be treated as research problems.
_RUN_DIR_RE = re.compile(r"run-\d+$")


class ResearchError(Exception):
    """Base class for research-selection errors."""


class ResearchesDirNotFound(ResearchError):
    """The ``researches/`` directory could not be located."""


class ResearchProblemNotFound(ResearchError):
    """The named research problem does not exist as a directory."""


class MissingReadmeError(ResearchError):
    """The selected research problem has no ``README.md``."""


@dataclass(frozen=True)
class ResearchProblem:
    """A selected, validated research problem."""

    name: str
    path: Path

    @property
    def readme_path(self) -> Path:
        return self.path / "README.md"


def find_researches_dir(start: Path | None = None) -> Path:
    """Locate the ``researches/`` directory.

    Walks upward from ``start`` (defaulting to this file's location) looking for
    a directory named ``researches``. This lets the CLI run from anywhere within
    the repository.
    """
    start = (start or Path(__file__)).resolve()
    for base in [start, *start.parents]:
        candidate = base / "researches"
        if candidate.is_dir():
            return candidate
    raise ResearchesDirNotFound(
        "Could not locate a 'researches/' directory above "
        f"{start}. Are you running inside the research-engine repository?"
    )


def list_problems(researches_dir: Path) -> list[str]:
    """Return the names of all candidate research problems, sorted.

    Skips hidden dirs and ``run-NNNN`` output dirs (the default output location
    is the researches directory itself, so its own run dirs must not be
    mistaken for problems).
    """
    return sorted(
        p.name
        for p in researches_dir.iterdir()
        if p.is_dir()
        and not p.name.startswith(".")
        and not _RUN_DIR_RE.match(p.name)
    )


def select_problem(name: str, researches_dir: Path | None = None) -> ResearchProblem:
    """Select and validate a research problem by name.

    Raises ``ResearchProblemNotFound`` if there is no matching directory and
    ``MissingReadmeError`` if the directory exists but has no ``README.md``.
    """
    researches_dir = researches_dir or find_researches_dir()
    problem_dir = researches_dir / name

    if not problem_dir.is_dir():
        available = list_problems(researches_dir)
        hint = f" Available problems: {', '.join(available)}." if available else ""
        raise ResearchProblemNotFound(
            f"No research problem named '{name}' in {researches_dir}.{hint}"
        )

    problem = ResearchProblem(name=name, path=problem_dir)
    if not problem.readme_path.is_file():
        raise MissingReadmeError(
            f"Research problem '{name}' has no README.md "
            f"(expected at {problem.readme_path})."
        )
    return problem
