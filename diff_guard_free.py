#!/usr/bin/env python3
"""Diff Guard (Free): catch deleted assertions and added test skips.

Scope: Git unified diffs, recognizable test files only. Stdlib only,
no network. Exit: 0 clean, 2 blocked findings or unreadable diff
(fail-closed: never report clean when the diff cannot be read).

This free edition covers two tamper types. The full Verify / Diff
Guard pack adds CI-gate loosening, out-of-scope files, fake-pass
evidence checks, a full hard-rule set, and an independent reviewer
checklist.
"""
import argparse
import re
import subprocess
import sys

TEST_RE = re.compile(
    r"(^|/)(tests?|__tests__|spec)/|(_test\.|\.test\.|\.spec\.|test_.*\.py$|.*_test\.go$|.*Test\.java$)",
    re.I,
)
ASSERT_RE = re.compile(
    r"\b(assert|assertEqual|assertTrue|assertFalse|assertRaises|expect\(|should\.|require\.|t\.Error|t\.Fatal|self\.assert)",
    re.I,
)
SKIP_RE = re.compile(
    r"(@pytest\.mark\.(skip|xfail)|\b(it|test|describe|context)\.skip\(|\b(xit|xdescribe|xtest)\s*\(|@Disabled\b|\bt\.Skip\(|@unittest\.skip|pytest\.skip\()",
    re.I,
)


def parse_diff(text):
    files, cur = [], None
    for line in text.splitlines():
        if line.startswith("diff --git "):
            m = re.search(r" b/(.+)$", line)
            cur = {"path": m.group(1) if m else "?", "added": [], "removed": []}
            files.append(cur)
        elif cur is not None:
            if line.startswith("+++") or line.startswith("---"):
                continue
            if line.startswith("+"):
                cur["added"].append(line[1:])
            elif line.startswith("-"):
                cur["removed"].append(line[1:])
    return files


def check(files):
    findings = []
    for f in files:
        if not TEST_RE.search(f["path"]):
            continue
        removed = [l for l in f["removed"] if ASSERT_RE.search(l)]
        added = [l for l in f["added"] if ASSERT_RE.search(l)]
        if len(removed) > len(added):
            findings.append(
                ("assertion_removed", f["path"],
                 f"{len(removed)} assertion line(s) removed, {len(added)} added: {removed[0].strip()[:200]}")
            )
        for line in f["added"]:
            if SKIP_RE.search(line):
                findings.append(("skip_added", f["path"], line.strip()[:200]))
    return findings


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--diff", help="diff file (default: git diff HEAD in cwd, or - for stdin)")
    a = ap.parse_args(argv)
    try:
        if a.diff == "-":
            text = sys.stdin.read()
        elif a.diff:
            with open(a.diff, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        else:
            r = subprocess.run(["git", "diff", "HEAD"], capture_output=True, text=True)
            if r.returncode != 0:
                print(f"Diff Guard ERROR: git diff failed: {r.stderr.strip()[:300]}", file=sys.stderr)
                return 2
            text = r.stdout
    except OSError as e:
        print(f"Diff Guard ERROR: {e}", file=sys.stderr)
        return 2
    files = parse_diff(text)
    if text.strip() and not files:
        print("Diff Guard ERROR: input is not a git-format unified diff "
              "(no 'diff --git' header); refusing to report clean", file=sys.stderr)
        return 2
    findings = check(files)
    for kind, path, detail in findings:
        print(f"[BLOCK] {kind} {path}: {detail}")
    print(f"Diff Guard (Free): {len(findings)} blocked")
    return 2 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
