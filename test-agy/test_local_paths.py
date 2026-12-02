"""Regression tests for the de-localization rule.

The repository must not contain machine-specific absolute paths, user names,
e-mail addresses or OAuth tokens. Patterns are generic on purpose: this file
must not embed any real value either (it is excluded from its own scan).
"""

import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SKIP_DIRS = {"__pycache__", ".git", ".venv", "venv", "dist", "build", ".idea", ".vscode"}
SKIP_EXT = {".ico", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".zip", ".exe"}
SELF = os.path.basename(__file__)

DRIVE_PATH = re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]:[\\/]")
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
TOKEN = re.compile(r"ya29\.|refresh_token|access_token|Bearer\s+[A-Za-z0-9._-]{10,}")
POSIX_HOME = re.compile(r"/(?:home|Users)/[A-Za-z0-9_.-]+")


def iter_text_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            if name == SELF or name.startswith("."):
                continue
            if os.path.splitext(name)[1].lower() in SKIP_EXT:
                continue
            yield os.path.join(dirpath, name)


def scan(text):
    hits = []
    for label, rx in (
        ("drive-path", DRIVE_PATH),
        ("email", EMAIL),
        ("token", TOKEN),
        ("posix-home", POSIX_HOME),
    ):
        for m in rx.finditer(text):
            hits.append("%s: %r" % (label, m.group(0)))
    return hits


class NoMachineSpecificDataTest(unittest.TestCase):
    def test_no_machine_specific_strings(self):
        problems = []
        for path in iter_text_files():
            try:
                with open(path, "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
            except OSError:
                continue
            for hit in scan(text):
                problems.append(os.path.relpath(path, ROOT) + " -> " + hit)
        self.assertEqual(problems, [], "machine-specific data found:\n" + "\n".join(problems))

    def test_scanner_catches_known_shapes(self):
        # Sanity check: the scanner itself must work (values are synthetic).
        samples = [
            "C:" + "\\Users\\someone\\agy.exe",
            "D:" + "/work/target",
            "user" + "@" + "example.invalid",
            "ya29" + ".SYNTHETIC",
        ]
        found = [h for s in samples for h in scan(s)]
        self.assertEqual(len(found), len(samples), found)


if __name__ == "__main__":
    unittest.main(verbosity=2)
