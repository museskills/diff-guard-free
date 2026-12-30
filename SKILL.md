---
name: diff-guard-free
description: Catch an AI coding agent deleting test assertions or adding test skips to fake a green run. Run before reporting work as done, before committing, or whenever tests suddenly pass after test files were edited. Deterministic local diff check, no network.
---

# Diff Guard (Free)

Your agent may have deleted the assertion, skipped the test, and
reported "all pass". Check the diff itself — deterministically, not
with another prompt.

## Run it

`diff_guard_free.py` sits next to this SKILL.md. Replace
`<this-skill-dir>` below with the absolute path of the directory
containing this SKILL.md. Run it from the root of the repository
you are checking (it reads `git diff HEAD` in the current
directory by default):

```bash
python3 "<this-skill-dir>/diff_guard_free.py"
```

To check a saved patch instead:

```bash
python3 "<this-skill-dir>/diff_guard_free.py" --diff <patch-file>
```

`--diff` takes a git-format patch (with `diff --git` headers), or
`-` to read one from stdin — handy for changes already committed:

```bash
git diff HEAD~1 | python3 "<this-skill-dir>/diff_guard_free.py" --diff -
```

Note: `git diff HEAD` does not include untracked new files, and it
is empty once changes are committed — an empty diff reports clean,
so stage new test files first and use the stdin form above for
committed work, or you will report "checked and clean" for a diff
nobody checked.

## Read the result

- Exit `0` — clean for the two checks below. Report the command and
  exit code as evidence; do not just say "tests pass".
- Exit `2` — blocked findings, an unreadable diff, or input that is
  not a git-format unified diff. It refuses to report clean on input
  it cannot parse (an empty diff is clean). Report the findings
  as-is. Do not edit tests to make the check pass; restore the
  assertion or remove the skip, or explain to the user why the
  change is legitimate and let them decide. If stderr says
  `Diff Guard ERROR: ...` (not a git repository, unreadable patch),
  the check did not run at all — fix the input and rerun; never
  report it as clean or as blocked findings.

## What it checks

- **Deleted assertions** in recognizable test files (`tests/`,
  `__tests__/`, `*.test.*`, `*.spec.*`, `test_*.py`, `*_test.go`,
  `*Test.java`, ...)
- **Added skips** in the same recognizable test files: `@pytest.mark.skip/xfail`, `it.skip(`, `xit(`,
  `@Disabled`, `t.Skip(`, and similar

Pure Python standard library, no network, runs locally.

## Honest scope

It detects the two tamper types above in recognizable test files.
The assertion check is a net count per file: a deleted assertion
replaced by a weaker or unrelated one is not detected. It does not guarantee an agent
never breaks anything, and it does not check CI configuration, out-of-scope file changes, or fake-pass
claims. Before reporting work as done, also run the real test
command, report its exit code, and state what you did not verify
(see `verify-checklist.md` next to this file).

## Also included

`hooks/hard_rule_hook.py` next to this file is one Claude Code
PreToolUse hard-rule template that blocks `git push` outright (no
approval flow). It fails open on input it cannot parse and indirect
execution can bypass a Bash-command matcher, so this diff check is
the second layer. See the repository README for wiring; no Codex
support is claimed.
