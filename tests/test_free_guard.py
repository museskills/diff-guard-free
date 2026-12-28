import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from diff_guard_free import check, main, parse_diff

D = "diff --git a/{p} b/{p}\n--- a/{p}\n+++ b/{p}\n@@ -1 +1 @@\n{body}\n"


def kinds(diff):
    return {k for k, _, _ in check(parse_diff(diff))}


class FreeGuard(unittest.TestCase):
    def test_assertion_removed(self):
        self.assertIn("assertion_removed", kinds(D.format(
            p="tests/test_a.py", body="-    assert total == 42\n+    pass")))

    def test_skip_added(self):
        self.assertIn("skip_added", kinds(D.format(
            p="tests/test_a.py", body="+@pytest.mark.skip(reason='later')")))

    def test_xit_skip(self):
        self.assertIn("skip_added", kinds(D.format(
            p="src/a.spec.ts", body="+xit('x', () => {})")))

    def test_clean_no_block(self):
        self.assertEqual(kinds(D.format(
            p="tests/test_a.py",
            body="-    assert total == 41\n+    assert total == 42")), set())

    def test_unparseable_input_fails_closed(self):
        import io
        from unittest.mock import patch
        with patch("sys.stdin", io.StringIO("not a diff\n- assert x == 1\n")):
            self.assertEqual(main(["--diff", "-"]), 2)
        with patch("sys.stdin", io.StringIO("")):
            self.assertEqual(main(["--diff", "-"]), 0)

    def test_non_test_file_ignored(self):
        self.assertEqual(kinds(D.format(
            p="src/app.py", body="-    assert total == 42\n+    pass")), set())


if __name__ == "__main__":
    unittest.main(verbosity=2)
