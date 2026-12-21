"""The `python -m evals` command: pick cases, run them and print the report."""

import argparse
import sys
from pathlib import Path

from .discover import find_cases
from .report import format_report, save_results
from .runner import new_run_dir, run_cases

DEFAULT_MODEL: str = "claude-sonnet-5-5"

REPO_ROOT: Path = Path(__file__).resolve().parent.parent


def main(*, argv: list[str] | None = None) -> int:
    """Run the evals.

    Args:
        argv: The command-line arguments, `sys.argv[1:]` when None.

    Returns:
        The exit code: 0 when every case passed, 1 when one failed, 2 for a bad request.
    """
    parser = argparse.ArgumentParser(prog="evals", description="Run agent evals against the skills.")
    parser.add_argument("--skill", help="run only the cases of this skill")
    parser.add_argument("--case", help="run only the cases with this name")
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="the model that plays the agent (default: %(default)s)",
    )
    parser.add_argument("--judge-model", help="the model that grades judge assertions (default: --model)")
    parser.add_argument("--jobs", type=int, default=1, help="how many cases run at once (default: %(default)s)")
    parser.add_argument("--list", action="store_true", help="list the cases and exit")
    args = parser.parse_args(args=argv)

    try:
        cases = find_cases(root=REPO_ROOT, skill=args.skill, case=args.case)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2

    if not cases:
        print("error: no cases match", file=sys.stderr)
        return 2

    if args.list:
        print("\n".join(f"{case.skill}/{case.name}" for case in cases))
        return 0

    run_dir = new_run_dir(root=REPO_ROOT)
    results = run_cases(
        cases=cases,
        root=REPO_ROOT,
        run_dir=run_dir,
        model=args.model,
        judge_model=args.judge_model or args.model,
        jobs=args.jobs,
    )
    saved = save_results(results=results, run_dir=run_dir)

    print(format_report(results=results))
    print(f"saved to {saved}")
    return 0 if all(result.passed for result in results) else 1
