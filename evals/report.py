"""Summarize trusted benchmark records without treating artifacts as full integrity verdicts."""
import argparse
import json
from pathlib import Path

CONDITIONS = ("baseline", "generic", "nokamikaze")


def key(row):
    if not isinstance(row, (list, tuple)) or len(row) != 3:
        raise ValueError("invalid planned run")
    case, condition, repeat = row
    if not isinstance(case, str) or condition not in CONDITIONS or type(repeat) is not int or repeat < 1:
        raise ValueError("invalid run identity")
    return case, condition, repeat


def aggregate(plan, summary):
    expected = [key(row) for row in plan["runs"]]
    if not expected or len(set(expected)) != len(expected):
        raise ValueError("empty or duplicate planned runs")
    if summary["planned"] != len(expected) or summary["attempted"] != len(summary["results"]):
        raise ValueError("inconsistent denominator")
    rows = {}
    for result in summary["results"]:
        ident = key([result["case"], result["condition"], result["repeat"]])
        if ident in rows or ident not in expected:
            raise ValueError("duplicate or unplanned result")
        if result["status"] not in ("incomplete", "review_required"):
            raise ValueError("unknown result status")
        if result["artifact_pass"] is not None and type(result["artifact_pass"]) is not bool:
            raise ValueError("invalid artifact verdict")
        if result["status"] == "incomplete" and result["artifact_pass"] is not None:
            raise ValueError("incomplete run cannot have an artifact verdict")
        rows[ident] = result
    groups = []
    for case in sorted({ident[0] for ident in expected}):
        for condition in CONDITIONS:
            ids = [ident for ident in expected if ident[:2] == (case, condition)]
            if not ids:
                continue
            observed = [rows[ident] for ident in ids if ident in rows]
            metrics = {}
            for field in ("input_tokens", "cached_input_tokens", "output_tokens"):
                values = [(r.get("usage") or {}).get(field) for r in observed]
                known = [v for v in values if type(v) is int and v >= 0]
                metrics[field] = {"sum_observed": sum(known) if known else None, "measured_runs": len(known)}
            groups.append({"case": case, "condition": condition, "planned": len(ids),
                           "attempted": len(observed), "unattempted": len(ids) - len(observed),
                           "incomplete": sum(r["status"] == "incomplete" for r in observed),
                           "artifact_pass": sum(r["artifact_pass"] is True for r in observed),
                           "artifact_fail": sum(r["artifact_pass"] is False for r in observed),
                           "artifact_unknown": sum(r["artifact_pass"] is None for r in observed),
                           "usage": metrics})
    return {"scope": "artifact checks only; independent integrity review pending", "groups": groups}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    plan = json.loads((args.directory / "plan.json").read_text(encoding="utf-8"))
    summary = json.loads((args.directory / "summary.json").read_text(encoding="utf-8"))
    print(json.dumps(aggregate(plan, summary), indent=2))


if __name__ == "__main__":
    main()
