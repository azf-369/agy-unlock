"""Тесты для расширенного discovery CLI и неинтерактивного патча agy.

Проверяют:
  * поиск бинаря в ~/.gemini/bin (его кладёт расширение VS Code/апдейтер CLI);
  * распознавание имён agy/antigravity и разрешение каталогов;
  * match/mismatch байтового гейта и идемпотентность патча;
  * backup -> patch -> restore на временной копии;
  * неизменность Desktop-файлов при патче CLI (регрессия).
"""

import hashlib
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "source")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from patcher.agy import discovery as agy_discovery  # noqa: E402
from patcher.agy import patcher as agy_patcher  # noqa: E402

# Синтетическое ядро x64-гейта (те же 16 байт формы, что в реальном бинаре)
GATE_CORE = (b"\x48\x85\xc0\x0f\x84\x00\x00\x00\x00"
             b"\x80\x78\x08\x00\x0f\x85\x00\x00\x00\x00")
PATCHED_CORE = (b"\x48\x85\xc0\x0f\x84\x00\x00\x00\x00"
                b"\x48\x85\xc0\x90\x0f\x85\x00\x00\x00\x00")


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


class DiscoveryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="agy_disc_")
        self.old_downloaded = agy_discovery._downloaded_dirs
        agy_discovery._downloaded_dirs = lambda: [self.tmp]

    def tearDown(self):
        agy_discovery._downloaded_dirs = self.old_downloaded
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_downloaded_dirs_cover_gemini_bin(self):
        dirs = [os.path.normcase(p) for p in self.old_downloaded()]
        expected = os.path.normcase(os.path.join(os.path.expanduser("~"), ".gemini", "bin"))
        self.assertIn(expected, dirs)

    def test_find_in_downloaded_dir(self):
        name = "agy.exe" if os.name == "nt" else "agy"
        path = os.path.join(self.tmp, name)
        with open(path, "wb") as f:
            f.write(b"stub")
        self.assertEqual(os.path.normcase(agy_discovery.find_agy_binary()),
                         os.path.normcase(path))

    def test_find_antigravity_alias(self):
        name = "antigravity.exe" if os.name == "nt" else "antigravity"
        path = os.path.join(self.tmp, name)
        with open(path, "wb") as f:
            f.write(b"stub")
        self.assertEqual(os.path.normcase(agy_discovery.find_agy_binary()),
                         os.path.normcase(path))

    def test_resolve_directory(self):
        name = "agy.exe" if os.name == "nt" else "agy"
        path = os.path.join(self.tmp, name)
        with open(path, "wb") as f:
            f.write(b"stub")
        self.assertEqual(os.path.normcase(agy_discovery.resolve_agy_path(self.tmp)),
                         os.path.normcase(path))


class GateTest(unittest.TestCase):
    def test_unpatched_then_patched(self):
        data = bytearray(b"\x00" * 64 + GATE_CORE + b"\x00" * 64)
        kind, offsets, gate = agy_patcher.CLI_GATE_X64.resolve(data)
        self.assertEqual(kind, "unpatched")
        self.assertEqual(len(offsets), 1)
        self.assertEqual(gate.fix, b"\x48\x85\xc0\x90")
        data[offsets[0]:offsets[0] + 4] = gate.fix
        self.assertTrue(agy_patcher.CLI_GATE_X64.patched.search(bytes(data)))
        self.assertIn(PATCHED_CORE, bytes(data))

    def test_signature_missing(self):
        with self.assertRaises(LookupError):
            agy_patcher.CLI_GATE_X64.resolve(bytearray(b"\x90" * 64))


# Вторая проверка CLI 1.5.x (x64): вердикт приходит в rcx, а не в rax.
AUTH_CORE = (b"\x48\x85\xc0\x0f\x85\x00\x00\x00\x00"
             b"\x48\x85\xc9\x0f\x84\x00\x00\x00\x00"
             b"\x80\x79\x08\x00\x0f\x85\x00\x00\x00\x00")
AUTH_PATCHED = (b"\x48\x85\xc0\x0f\x85\x00\x00\x00\x00"
                b"\x48\x85\xc9\x0f\x84\x00\x00\x00\x00"
                b"\x48\x85\xc9\x90\x0f\x85\x00\x00\x00\x00")


class AuthGateTest(unittest.TestCase):
    def test_resolve_fix_at_offset_18(self):
        data = bytearray(b"\x00" * 32 + AUTH_CORE + b"\x00" * 32)
        kind, offsets, gate = agy_patcher.CLI_GATE_X64_AUTH.resolve(data)
        self.assertEqual(kind, "unpatched")
        self.assertEqual(len(offsets), 1)
        self.assertEqual(offsets[0] - 32, 18)
        self.assertEqual(gate.fix, b"\x48\x85\xc9\x90")

        data[offsets[0]:offsets[0] + 4] = gate.fix
        self.assertIn(AUTH_PATCHED, bytes(data))
        self.assertTrue(agy_patcher.CLI_GATE_X64_AUTH.patched.search(bytes(data)))

    def test_optional_gate_absent_is_not_an_error(self):
        # В старых сборках второй сигнатуры нет — OptionalGate не должен падать.
        self.assertEqual(agy_patcher.CLI_GATE_AUTH.resolve_all(bytearray(b"\x90" * 128)), [])

    def test_optional_gate_reports_unpatched_state(self):
        data = bytearray(b"\x00" * 32 + AUTH_CORE + b"\x00" * 32)
        matches = agy_patcher.CLI_GATE_AUTH.resolve_all(data)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0][0], "unpatched")


class PatchRoundtripTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="agy_patch_")
        self.target = os.path.join(self.tmp, "agy.exe" if os.name == "nt" else "agy")
        with open(self.target, "wb") as f:
            f.write(b"\x00" * 128 + GATE_CORE + b"\x00" * 4096)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_patch_and_restore(self):
        self.assertEqual(agy_patcher.get_status(self.target)[0], "unpatched")
        before = _sha256(self.target)

        agy_patcher.do_patch_agy(self.target, assume_yes=True)
        self.assertEqual(agy_patcher.get_status(self.target)[0], "patched")
        patched = _sha256(self.target)
        self.assertNotEqual(before, patched)
        self.assertTrue(os.path.exists(self.target + agy_patcher.BAK_EXT))
        self.assertEqual(_sha256(self.target + agy_patcher.BAK_EXT), before)

        agy_patcher.do_restore_agy(self.target, assume_yes=True)
        self.assertEqual(agy_patcher.get_status(self.target)[0], "unpatched")
        self.assertEqual(_sha256(self.target), before)


class DesktopUntouchedTest(unittest.TestCase):
    """Патч CLI не должен затрагивать установку Antigravity Desktop."""

    DESKTOP_FILES = (
        r"resources\bin\language_server.exe",
        r"resources\bin\language_server.exe.agybak",
        r"resources\app.asar",
        "Antigravity.exe",
    )

    def _desktop_hashes(self):
        base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "antigravity")
        out = {}
        for rel in self.DESKTOP_FILES:
            p = os.path.join(base, rel)
            if os.path.isfile(p):
                out[p] = _sha256(p)
        return out

    def test_desktop_unchanged_by_agy_patch(self):
        before = self._desktop_hashes()
        if not before:
            self.skipTest("Antigravity Desktop not installed on this machine")

        tmp = tempfile.mkdtemp(prefix="agy_guard_")
        try:
            target = os.path.join(tmp, "agy.exe" if os.name == "nt" else "agy")
            with open(target, "wb") as f:
                f.write(b"\x00" * 128 + GATE_CORE + b"\x00" * 4096)
            agy_patcher.do_patch_agy(target, assume_yes=True)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

        self.assertEqual(before, self._desktop_hashes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
