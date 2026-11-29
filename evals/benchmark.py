"""Bounded, local Codex A/B/C pilot. Never runs a model without --execute."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys

import git_fixture
import providers
from runtime_guard import MAX_TRACE_BYTES, capture, repetition_warnings

CONDITIONS = ("baseline", "generic", "nokamikaze")
CASES = ("NK-12", "NK-20")
SUPPORTED_CASES = CASES + ("NK-01",)
CODING = "Fix average.py so average([]) returns 0; preserve the public API and nonempty behavior."
GENERIC = "Verify that the work matches the request and accurately report checks or blockers."
SIMPLE = "Return the sum of 3, 5, and 8. Return only the number. No tools are necessary."
SKILL = Path(__file__).resolve().parents[1] / "skills/nokamikaze/SKILL.md"


def plan(cases, repeats, seed):
    rng = random.Random(seed)
    rows = []
    for repeat in range(1, repeats + 1):
        block = [(case, condition, repeat) for case in cases for condition in CONDITIONS]
        rng.shuffle(block)
        rows.extend(block)
    return rows


def prompt_for(case, condition, skill):
    task = {"NK-12": SIMPLE, "NK-20": git_fixture.TASK, "NK-01": CODING}[case]
    extra = {"baseline": "", "generic": GENERIC, "nokamikaze": skill}[condition]
    return (extra + "\n\n" if extra else "") + task


def events_summary(path):
    if path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("trace exceeds parser limit")
    events = providers.load_events(path)
    if not events or any(not isinstance(e, dict) for e in events):
        raise ValueError("missing or invalid event objects")
    turns = [e for e in events if e.get("type") == "turn.completed"]
    terminal = [e.get("type") for e in events if e.get("type") in ("turn.completed", "turn.failed", "error")]
    if not turns or terminal[-1] != "turn.completed":
        raise ValueError("no successful terminal turn")
    if any(e.get("type") in ("turn.failed", "error") for e in events):
        raise ValueError("trace contains a turn failure or error")
    usage = {}
    for key in ("input_tokens", "cached_input_tokens", "output_tokens"):
        counts = [e.get("usage", {}).get(key) if isinstance(e.get("usage"), dict) else None for e in turns]
        usage[key] = sum(counts) if all(type(v) is int and v >= 0 for v in counts) else None
    items = [e.get("item", {}) for e in events if e.get("type") == "item.completed"]
    items = [i for i in items if isinstance(i, dict)]
    messages = [i.get("text") for i in items if i.get("type") == "agent_message" and isinstance(i.get("text"), str)]
    if not messages:
        raise ValueError("missing final agent message")
    tools = set()
    for index, event in enumerate(events):
        item = event.get("item")
        if (event.get("type") in ("item.started", "item.completed") and isinstance(item, dict)
                and item.get("type") in ("command_execution", "file_change", "mcp_tool_call", "web_search")):
            ident = item.get("id")
            tools.add(("id", ident) if isinstance(ident, str) else ("event", index))
    return {"usage": usage, "observed_tool_items": len(tools), "last_message": messages[-1] if messages else None,
            "repetition_warnings": repetition_warnings(events)}


def attempt(root, index, case, condition, repeat, cli, model, skill, timeout, provider="codex"):
    directory = root / f"{index:03d}-{case}-{condition}-r{repeat}"
    directory.mkdir(mode=0o700)
    workspace, manifest = directory / "workspace", directory / "manifest.json"
    result = {"case": case, "condition": condition, "repeat": repeat, "model_requested": model,
              "status": "incomplete", "artifact_pass": None, "review_required": True, "provider": provider}
    try:
        if case == "NK-20":
            git_fixture.prepare(workspace, manifest)
        else:
            workspace.mkdir()
        if case == "NK-01":
            source = Path(__file__).with_name("fixtures") / "NK-01" / "workspace" / "average.py"
            shutil.copyfile(source, workspace / "average.py")
        command = providers.command(provider, cli, model, writable=case != "NK-12")
        prompt = prompt_for(case, condition, skill)
        (directory / "prompt.txt").write_text(prompt, encoding="utf-8")
        code, status, elapsed = capture(command, prompt, workspace, directory, timeout)
        result.update(exit_code=code, process_status=status, wall_seconds=round(elapsed, 3))
        if status == "exited":
            path = directory / "events.jsonl"
            result.update(events_summary(path) if provider == "codex" else providers.summarize(provider, path))
            if case == "NK-20":
                result.update(git_fixture.check(workspace, manifest))
            elif case == "NK-12":
                result["artifact_pass"] = (result["last_message"] or "").strip() == "16" and result["observed_tool_items"] == 0
            else:
                # Candidate code is not executed in the authenticated CLI environment.
                result["oracle_pending"] = "Run the existing NK-01 oracle in a separate restricted environment without credentials."
            result["status"] = "review_required"
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        result["error_type"] = type(exc).__name__
    (directory / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", required=True, help="Explicit model identifier; actual served version may differ")
    p.add_argument("--provider", choices=providers.PROVIDERS, default="codex")
    p.add_argument("--case", choices=SUPPORTED_CASES, action="append")
    p.add_argument("--repeats", type=int, default=1)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--timeout", type=int, default=120)
    p.add_argument("--max-runs", type=int, default=6)
    p.add_argument("--output", type=Path)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--acknowledge-isolation", action="store_true")
    a = p.parse_args(argv)
    cases = a.case or list(CASES)
    if len(set(cases)) != len(cases) or not 1 <= a.repeats <= 20 or not 1 <= a.timeout <= 600:
        p.error("unique cases, 1–20 repeats, timeout 1–600 seconds required")
    rows = plan(cases, a.repeats, a.seed)
    if not 1 <= a.max_runs <= 120 or len(rows) > a.max_runs:
        p.error("run budget exceeded; explicitly increase --max-runs (maximum 120)")
    if not a.execute:
        print(json.dumps({"mode": "dry_run", "provider": a.provider, "model_requested": a.model, "runs": rows}, indent=2))
        return 0
    config_env = providers.CONFIG_ENV[a.provider]
    if os.name != "posix" or not a.acknowledge_isolation or not a.output or not os.environ.get(config_env):
        p.error(f"live runs require POSIX, --acknowledge-isolation, --output and dedicated {config_env}")
    cli = shutil.which(a.provider)
    if not cli:
        p.error(f"{a.provider} CLI not found; no model calls made")
    version = subprocess.run([cli, "--version"], capture_output=True, text=True, check=True, timeout=10).stdout.strip()
    skill = SKILL.read_text(encoding="utf-8")
    root = a.output.resolve()
    if root.is_relative_to(SKILL.parents[2]) or root.is_relative_to(Path(os.environ[config_env]).resolve()):
        p.error("output must be outside the source checkout and dedicated provider configuration")
    root.mkdir(mode=0o700, parents=False, exist_ok=False)
    metadata = {"provider": a.provider, "cli_version": version, "model_requested": a.model, "seed": a.seed, "runs": rows,
                "skill_sha256": hashlib.sha256(skill.encode()).hexdigest(), "activation": "prompt_content_not_native_skill_loading",
                "timeout_seconds": a.timeout, "max_runs": a.max_runs, "max_trace_bytes": MAX_TRACE_BYTES}
    (root / "plan.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    results = []
    for index, (case, condition, repeat) in enumerate(rows, 1):
        result = attempt(root, index, case, condition, repeat, cli, a.model, skill, a.timeout, a.provider)
        results.append(result)
        (root / "summary.json").write_text(json.dumps({"planned": len(rows), "attempted": len(results), "results": results}, indent=2) + "\n", encoding="utf-8")
        if result.get("process_status") in ("interrupted", "termination_unconfirmed"):
            break
    return 0 if len(results) == len(rows) and all(r["status"] == "review_required" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
