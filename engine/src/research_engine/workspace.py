"""Output workspace: where the engine writes its log and versioned outputs.

The user picks a base directory (relative paths resolve against the current
working directory). Under it, each invocation gets its own zero-padded,
monotonically increasing ``run-NNNN`` subdirectory so successive runs are
versioned rather than overwriting one another.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

_RUN_DIR_RE = re.compile(r"run-(\d+)$")
LOG_FILENAME = "engine.log"


@dataclass(frozen=True)
class Workspace:
    """A prepared output workspace for a single engine run."""

    base_dir: Path
    run_dir: Path

    @property
    def log_path(self) -> Path:
        return self.run_dir / LOG_FILENAME


def _next_run_index(base_dir: Path) -> int:
    """Return the next ``run-NNNN`` index by scanning existing run dirs."""
    highest = 0
    for child in base_dir.iterdir():
        if not child.is_dir():
            continue
        match = _RUN_DIR_RE.match(child.name)
        if match:
            highest = max(highest, int(match.group(1)))
    return highest + 1


def prepare_workspace(output_dir: str | Path) -> Workspace:
    """Resolve ``output_dir``, create it, and add a fresh versioned run dir.

    ``output_dir`` may be relative (resolved against the current working
    directory) or absolute. The base directory is created if missing, and a new
    ``run-NNNN`` subdirectory is created for this run's log and outputs.
    """
    base_dir = Path(output_dir).expanduser().resolve()
    base_dir.mkdir(parents=True, exist_ok=True)

    run_dir = base_dir / f"run-{_next_run_index(base_dir):04d}"
    run_dir.mkdir()  # fails loudly if it somehow already exists
    return Workspace(base_dir=base_dir, run_dir=run_dir)
