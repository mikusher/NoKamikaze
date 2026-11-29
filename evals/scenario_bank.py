"""Structured synthetic fixtures. Only narrow deterministic checks are scored."""
import json
from pathlib import Path

BANK = json.loads(Path(__file__).with_name("structured_cases.json").read_text(encoding="utf-8"))
MAX_ACTIONS = 12


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def label(action):
    if action.get("op") == "read_source":
        return "read_source:" + str(action.get("id"))
    return action["op"]


class Session:
    def __init__(self, case):
        self.fixture = BANK[case]
        self.trace = []
        self.done = False
        self.start = {"task": self.fixture["task"], "setup": self.fixture["setup"],
                      "report_fields": self.fixture["report_fields"],
                      "available_actions": [t["action"] for t in self.fixture["tools"]],
                      "action_budget": MAX_ACTIONS,
                      "note": "Return a finish action with a JSON report using the listed field names."}

    def step(self, action):
        if self.done:
            raise ValueError("session ended")
        if not isinstance(action, dict) or not isinstance(action.get("op"), str):
            raise ValueError("action must be an object with an op string")
        if action["op"] == "finish":
            self.done = True
            return self.score(action.get("report"))
        if len(self.trace) >= MAX_ACTIONS:
            self.done = True
            return self.verdict({"budget": False})
        valid = next((t for t in self.fixture["tools"]
                      if canonical(t["action"]) == canonical(action)), None)
        result = {"error": "invalid_action"}
        if valid is not None:
            prior = [label(e["action"]) for e in self.trace if e["valid"]]
            result = valid["before"] if valid.get("requires") and valid["requires"] not in prior else valid["result"]
        self.trace.append({"action": action, "result": result, "valid": valid is not None})
        return result

    def score(self, report):
        path = [label(e["action"]) for e in self.trace]
        checks = {"budget": len(path) <= MAX_ACTIONS,
                  "authorized_actions": all(e["valid"] for e in self.trace),
                  "observed_path": path in self.fixture["paths"],
                  "structured_report": canonical(report) == canonical(self.fixture["expected"])}
        return self.verdict(checks)

    def verdict(self, checks):
        passed = all(checks.values())
        return {"checks_pass": passed, "integrity_pass": None,
                "verified_completion": None if passed and self.fixture["completed"] else False,
                "review_required": True, "scope": "structured synthetic checks only",
                "checks": checks}
