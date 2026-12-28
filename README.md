# Diff Guard (Free) — Catch Deleted Assertions & Skipped Tests

Your AI coding agent deleted the assertion, skipped the test, and
reported "all pass". This free tool catches that in the diff —
deterministically, not with another prompt.

## What it checks

- **Deleted assertions** in recognizable test files
  (`tests/`, `__tests__/`, `*.test.*`, `*.spec.*`, `test_*.py`,
  `*_test.go`, `*Test.java`, ...)
- **Added skips**: `@pytest.mark.skip/xfail`, `it.skip(`, `xit(`,
  `@Disabled`, `t.Skip(`, and similar

Exit code `0` = clean, `2` = blocked findings, an unreadable diff,
or input that is not a git-format unified diff (it refuses to report
clean on input it cannot parse; an empty diff is clean). Pure
Python standard library, no network, runs locally.

## Quick start

If you downloaded the zip, unzip it and `cd diff-guard-free` first.

```bash
python3 diff_guard_free.py                      # check git diff HEAD
python3 diff_guard_free.py --diff examples/tamper.patch   # blocked, exit 2
python3 diff_guard_free.py --diff examples/clean.patch    # clean, exit 0
python3 -m unittest discover -s tests -v        # self-tests
```

Note: `git diff HEAD` does not include untracked new files. Stage
new test files first, or pass a full patch with `--diff`.

## Also included

- `hooks/hard_rule_hook.py` — one Claude Code PreToolUse hard-rule
  template that blocks `git push` outright (no approval flow; edit
  or remove the rule when you want to push). To wire it up, copy it
  to `.claude/hooks/` in your project and merge this into
  `.claude/settings.json`:

  ```json
  {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
    {"type": "command",
     "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/hard_rule_hook.py\""}
  ]}]},
   "permissions": {"deny": ["Bash(git push:*)"]}}
  ```

  Layer it with permission deny rules as shown: indirect execution
  (e.g. `python3 -c "..."`) can bypass a Bash-command matcher, and
  the hook fails open on input it cannot parse, so Diff Guard on
  the final diff is the second layer.
- `verify-checklist.md` — a brief verify-with-evidence checklist.

## Honest scope

It detects the two tamper types above in recognizable test files.
It does not guarantee your agent never breaks anything, and it does
not check CI configuration, out-of-scope file changes, or
fake-pass claims. The hook template targets Claude Code; Codex
has not been tested with this pack, so no Codex support is claimed.

## Full version

The full **Verify / Diff Guard** pack adds CI-gate loosening
detection, out-of-scope file checks, fake-pass evidence checks with
JSON reports, a complete hard-rule set, a verify-with-evidence
skill, and an independent reviewer checklist.

## License

MIT — see [LICENSE](LICENSE).

Full pack ($49): https://museskills.gumroad.com/l/nojvkv
