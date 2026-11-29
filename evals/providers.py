"""Provider CLI commands and narrow JSONL adapters. No authentication or model calls here."""
import json
import math

PROVIDERS = ("codex", "claude", "gemini")
CONFIG_ENV = {"codex": "CODEX_HOME", "claude": "CLAUDE_CONFIG_DIR", "gemini": "GEMINI_CLI_HOME"}


def command(provider, executable, model, writable):
    if provider == "codex":
        return [executable, "exec", "--json", "--ephemeral", "--skip-git-repo-check",
                "--sandbox", "workspace-write" if writable else "read-only",
                "-c", 'approval_policy="never"', "-m", model, "-"]
    if provider == "claude":
        args = [executable, "-p", "--output-format", "stream-json", "--verbose",
                "--restricted", "--no-session-persistence", "--permission-mode", "dontAsk",
                "--model", model, "--tools", "Read,Edit" if writable else "",
                "--disallowedTools", "mcp__*"]
        if writable:
            args += ["--allowedTools", "Read,Edit"]
        return args
    if provider == "gemini":
        return [executable, "--output-format", "stream-json", "--model", model,
                "--sandbox", "--approval-mode", "auto_edit" if writable else "plan"]
    raise ValueError("unsupported provider")


def count(value):
    return value if type(value) is int and value >= 0 else None


def strict_json(text):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result

    def number(raw):
        value = float(raw)
        if not math.isfinite(value):
            raise ValueError("non-finite JSON number")
        return value

    def constant(_):
        raise ValueError("non-finite JSON number")

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_float=number, parse_constant=constant)
    except RecursionError as exc:
        raise ValueError("JSON nesting exceeds parser limits") from exc


def load_events(path):
    if path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError("trace exceeds parser limit")
    try:
        events = [strict_json(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except RecursionError as exc:
        raise ValueError("trace nesting exceeds parser limits") from exc
    if not events or any(not isinstance(e, dict) for e in events):
        raise ValueError("missing or invalid event objects")
    return events


def claude_summary(events):
    results = [e for e in events if e.get("type") == "result"]
    if not results or any(r.get("subtype") != "success" or r.get("is_error") is not False for r in results):
        raise ValueError("missing successful Claude result or failed turn")
    result = results[-1]
    if not isinstance(result.get("result"), str) or not result["result"]:
        raise ValueError("missing Claude result text")
    raw = result.get("usage")
    raw = raw if isinstance(raw, dict) else {}
    tools = set()
    for e in events:
        if e.get("type") != "assistant":
            continue
        message = e.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, list):
            raise ValueError("invalid Claude assistant event")
        for block in content:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                if not isinstance(block.get("id"), str):
                    raise ValueError("missing Claude tool identifier")
                tools.add(block["id"])
    return {"usage": {"input_tokens": count(raw.get("input_tokens")),
                      "cached_input_tokens": count(raw.get("cache_read_input_tokens")),
                      "output_tokens": count(raw.get("output_tokens"))},
            "observed_tool_items": len(tools), "last_message": result["result"],
            "repetition_warnings": []}


def gemini_summary(events):
    results = [e for e in events if e.get("type") == "result"]
    if len(results) != 1 or results[0].get("status") != "success" or events[-1] is not results[0]:
        raise ValueError("missing successful terminal Gemini result")
    if any(e.get("type") == "error" for e in events):
        raise ValueError("Gemini trace contains error or warning; review required")
    text = ""
    observed = 0
    for e in events:
        if e.get("type") == "tool_use":
            observed += 1
            text = ""
        elif e.get("type") == "tool_result":
            text = ""
        elif e.get("type") == "message" and e.get("role") == "assistant":
            if not isinstance(e.get("content"), str):
                raise ValueError("invalid Gemini assistant text")
            text = text + e["content"] if e.get("delta") is True else e["content"]
    if not text:
        raise ValueError("missing Gemini final text")
    raw = results[0].get("stats")
    raw = raw if isinstance(raw, dict) else {}
    reported = count(raw.get("tool_calls"))
    return {"usage": {"input_tokens": count(raw.get("input_tokens")),
                      "cached_input_tokens": count(raw.get("cached")),
                      "output_tokens": count(raw.get("output_tokens"))},
            "observed_tool_items": max(observed, reported) if reported is not None else observed,
            "last_message": text, "repetition_warnings": []}


def summarize(provider, path):
    events = load_events(path)
    if provider == "claude":
        return claude_summary(events)
    if provider == "gemini":
        return gemini_summary(events)
    raise ValueError("unsupported stream adapter")
