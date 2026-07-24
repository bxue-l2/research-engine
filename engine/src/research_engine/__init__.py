"""research-engine: self-operating research problem solver.

Entry point wires the CLI; engine internals will be added later.
"""

from .cli import main


def _run() -> None:  # console-script entry point (expects no return value)
    raise SystemExit(main())


__all__ = ["main"]
