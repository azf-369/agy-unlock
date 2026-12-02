"""End-to-end tests for the non-interactive entry point (automation.py).

Everything runs on a temporary copy of a synthetic agy binary; the real
installation is never touched.
"""

import contextlib
import hashlib
import io
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "source")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from patcher import automation  # noqa: E402

# Both x64 gates, so a complete patch/restore cycle is exercised.
SCREEN_GATE = (b"\x48\x85\xc0\x0f\x84\x00\x00\x00\x00"
               b"\x80\x78\x08\x00\x0f\x85\x00\x00\x00\x00")
AUTH_GATE = (b"\x48\x85\xc0\x0f\x85\x00\x00\x00\x00"
             b"\x48\x85\xc9\x0f\x84\x00\x00\x00\x00"
             b"\x80\x79\x08\x00\x0f\x85\x00\x00\x00\x00")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = automation.main(argv)
    return code, out.getvalue() + err.getvalue()


class AutomationCliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="agy_auto_")
        self.target = os.path.join(self.tmp, "agy.exe" if os.name == "nt" else "agy")
        with open(self.target, "wb") as f:
            f.write(b"\x00" * 64 + SCREEN_GATE + b"\x00" * 32 + AUTH_GATE + b"\x00" * 512)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_status_reports_unpatched(self):
        code, out = run_main(["status", "--target", "agy", "--path", self.target])
        self.assertEqual(code, 0, out)
        self.assertIn("unpatched", out)

    def test_patch_requires_yes(self):
        before = sha(self.target)
        code, out = run_main(["patch", "--target", "agy", "--path", self.target])
        self.assertEqual(code, 3, out)
        self.assertEqual(sha(self.target), before, "file must not change without --yes")

    def test_patch_then_restore(self):
        before = sha(self.target)
        code, out = run_main(["patch", "--target", "agy", "--path", self.target, "--yes"])
        self.assertEqual(code, 0, out)
        patched = sha(self.target)
        self.assertNotEqual(patched, before)
        self.assertTrue(os.path.exists(self.target + ".agybak"))
        self.assertEqual(sha(self.target + ".agybak"), before)

        code, out = run_main(["status", "--target", "agy", "--path", self.target])
        self.assertEqual(code, 0, out)
        self.assertIn("patched", out)

        code, out = run_main(["restore", "--target", "agy", "--path", self.target, "--yes"])
        self.assertEqual(code, 0, out)
        self.assertEqual(sha(self.target), before)

    def test_not_found_returns_2(self):
        missing = os.path.join(self.tmp, "nope", "agy")
        code, out = run_main(["status", "--target", "agy", "--path", missing])
        self.assertEqual(code, 2, out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
