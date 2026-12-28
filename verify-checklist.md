# Verify checklist (free, brief)

Before reporting work as done:

1. Run the real test command. Report the command and its exit code,
   not just "tests pass".
2. If the exit code is non-zero, report the failure as-is. Do not
   edit tests to make it pass.
3. Run Diff Guard on your own diff and attach its output:
   `python3 diff_guard_free.py`
4. State what you did not verify.

The full Verify / Diff Guard pack automates this with an evidence
report (command, exit code, output hash) and an independent
reviewer checklist.
