"""Prints the results of a run and saves them as JSON beside the workspaces."""

import json
from dataclasses import asdict
from pathlib import Path

from .cost import Usage, format_cost
from .rates import Rate
from .runner import CaseResult


def _usd_inr(*, rate: Rate | None) -> float | None:
    """Return the rupees per dollar of a rate, or None when there is no rate."""
    return rate.usd_inr if rate else None


def format_result(*, result: CaseResult, rate: Rate | None) -> str:
    """Write one case as text: a PASS or FAIL line, then each failure indented under it.

    Args:
        result: The case result.
        rate: The exchange rate for the rupees, or None to leave them out.

    Returns:
        The text, ready to print.
    """
    mark = "FAIL" if not result.passed else "DRY " if result.dry_run else "PASS"
    cost = format_cost(usage=result.usage, usd=result.cost_usd, usd_inr=_usd_inr(rate=rate))
    lines = [f"{mark}  {result.case.skill}/{result.case.name}  ({result.duration_s:.0f}s, {cost})"]
    if result.error:
        lines.append(f"      agent: {result.error}")
    lines.extend(
        f"      {outcome.assertion.kind.value}: {outcome.detail}" for outcome in result.outcomes if not outcome.passed
    )
    return "\n".join(lines)


def format_summary(*, results: list[CaseResult], rate: Rate | None) -> str:
    """Write the pass count, the total cost and the rate used for rupees.

    Args:
        results: The case results.
        rate: The exchange rate for the rupees, or None to leave them out.

    Returns:
        One line, ready to print.
    """
    passed = sum(result.passed for result in results)
    usd = sum(result.cost_usd for result in results)
    usage = sum((result.usage for result in results), start=Usage())
    dry = " (dry run: no agent, assertions only validated)" if any(result.dry_run for result in results) else ""
    cost = format_cost(usage=usage, usd=usd, usd_inr=_usd_inr(rate=rate))
    exchange = f" ({rate.describe()})" if rate else ""
    return f"{passed}/{len(results)} passed, {cost} total{exchange}{dry}"


def format_report(*, results: list[CaseResult], rate: Rate | None) -> str:
    """Write every case and then the summary.

    Args:
        results: The case results.
        rate: The exchange rate for the rupees, or None to leave them out.

    Returns:
        The report, ready to print.
    """
    return "\n".join(
        [
            *(format_result(result=result, rate=rate) for result in results),
            format_summary(results=results, rate=rate),
        ]
    )


def save_results(*, results: list[CaseResult], run_dir: Path, rate: Rate | None) -> Path:
    """Save the results as `results.json` in the run folder.

    Args:
        results: The case results.
        run_dir: The folder of the run, which already holds the workspaces.
        rate: The exchange rate for the rupees, recorded with each cost, or None for no rupees.

    Returns:
        The path of the saved file.
    """
    data = [
        {
            "skill": result.case.skill,
            "case": result.case.name,
            "passed": result.passed,
            "dry_run": result.dry_run,
            "error": result.error,
            "output": result.output,
            "rate": rate.describe() if rate else None,
            "cost_usd": result.cost_usd,
            "cost_inr": result.cost_usd * rate.usd_inr if rate else None,
            "tokens": asdict(result.usage) | {"total": result.usage.total},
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
