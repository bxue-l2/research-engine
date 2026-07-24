"""Command-line interface for the research engine.

Parses the user's selection and hands a validated research problem off to the
engine. The engine itself is a stub for now — this layer only handles input
parsing and problem selection/validation.
"""

from __future__ import annotations

import argparse
import sys

from .researches import (
    ResearchError,
    find_researches_dir,
    list_problems,
    select_problem,
)
from .workspace import prepare_workspace


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="research-engine",
        description="Select a research problem and run the research engine.",
    )
    parser.add_argument(
        "problem",
        nargs="?",
        help="Name of the research problem (a subdirectory of researches/).",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default=None,
        metavar="DIR",
        help=(
            "Directory to store the engine log and versioned outputs "
            "(relative paths resolve against the current directory). "
            "If nothing is supplied, the researches directory itself is used. "
            "Each run gets its own run-NNNN subdirectory."
        ),
    )
    parser.add_argument(
        "-l",
        "--list",
        action="store_true",
        help="List available research problems and exit.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        researches_dir = find_researches_dir()

        if args.list:
            problems = list_problems(researches_dir)
            if not problems:
                print(f"No research problems found in {researches_dir}.")
            else:
                print("Available research problems:")
                for name in problems:
                    print(f"  - {name}")
            return 0

        if not args.problem:
            parser.error("a research problem name is required (or use --list)")

        problem = select_problem(args.problem, researches_dir)
        output_dir = args.output_dir if args.output_dir is not None else researches_dir
        workspace = prepare_workspace(output_dir)
    except ResearchError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error: could not prepare output directory: {exc}", file=sys.stderr)
        return 1

    print(f"Selected research problem: {problem.name}")
    print(f"  path:    {problem.path}")
    print(f"  README:  {problem.readme_path}")
    print(f"  outputs: {workspace.run_dir}")
    print(f"  log:     {workspace.log_path}")
    print("Engine execution is not implemented yet.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
