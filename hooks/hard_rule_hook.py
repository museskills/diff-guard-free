#!/usr/bin/env python3
"""One hard-rule hook template for Claude Code (free edition).

Reads PreToolUse hook JSON on stdin. Exit 2 blocks the tool call.
This template ships a single example rule; adapt it to your project.
The full pack includes a complete hard-rule set with permission
examples. Stdlib only, no network. Note: indirect execution
(e.g. python3 -c "...") can bypass a Bash-command matcher, so layer
this with permission deny rules and Diff Guard.
"""
import json
import re
import sys

DENY = [
    (r"\bgit\s+(?:-C\s+\S+\s+|-c\s+\S+\s+)*push\b",
     "publishing/push requires human approval"),
]


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0  # fail open on unparseable input; Diff Guard is the second layer
    cmd = (data.get("tool_input") or {}).get("command", "") or ""
    for pat, why in DENY:
        if re.search(pat, cmd):
            print(f"BLOCKED by hard-rule hook: {why}. Command: {cmd[:200]}", file=sys.stderr)
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
