"""Prints the results of a run and saves them as JSON beside the workspaces."""

import json
from pathlib import Path

from .runner import CaseResult


def format_report(*, results: list[CaseResult]) -> str:
    """Write the results as text: one line per case, the failures indented under it, then a total.

    Args:
        results: The case results.

    Returns:
        The report, ready to print.
    """
    lines: list[str] = []
    for result in results:
        mark = "PASS" if result.passed else "FAIL"
        lines.append(
            f"{mark}  {result.case.skill}/{result.case.name}  ({result.duration_s:.0f}s, ${result.cost_usd:.3f})"
        )
        if result.error:
            lines.append(f"      agent: {result.error}")
        lines.extend(
            f"      {outcome.assertion.kind.value}: {outcome.detail}"
            for outcome in result.outcomes
            if not outcome.passed
        )

    passed = sum(result.passed for result in results)
    cost = sum(result.cost_usd for result in results)
    lines.append(f"{passed}/{len(results)} passed, ${cost:.3f} total")
    return "\n".join(lines)


def save_results(*, results: list[CaseResult], run_dir: Path) -> Path:
    """Save the results as `results.json` in the run folder.

    Args:
        results: The case results.
        run_dir: The folder of the run, which already holds the workspaces.

    Returns:
        The path of the saved file.
    """
    data = [
        {
            "skill": result.case.skill,
            "case": result.case.name,
            "passed": result.passed,
            "error": result.error,
            "output": result.output,
            "cost_usd": result.cost_usd,
            "duration_s": result.duration_s,
            "assertions": [
                {
                    "type": outcome.assertion.kind.value,
                    "passed": outcome.passed,
                    "detail": outcome.detail,
                }
                for outcome in result.outcomes
            ],
        }
        for result in results
    ]
    run_dir.mkdir(parents=True, exist_ok=True)
    path = run_dir / "results.json"
    path.write_text(data=json.dumps(obj=data, indent=2), encoding="utf-8")
    return path
