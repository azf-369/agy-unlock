"""Неинтерактивный режим патчера (автоматизация и тесты).

Позволяет применить/откатить патч CLI (agy) и IDE (main.js) без TUI,
переиспользуя те же discovery/gate/backup-механизмы, что и основное меню.

Desktop/Manager (`language_server`) сюда сознательно НЕ включён: его патч
должен применяться только через интерактивное меню (см. README).

Примеры:
    python source/patcher/automation.py status  --target agy
    python source/patcher/automation.py patch   --target agy --yes
    python source/patcher/automation.py restore --target ide --path "%LOCALAPPDATA%\\Programs\\Antigravity IDE" --yes
"""
import argparse
import json
import os
import sys

if __package__ in (None, ""):
    # запуск как скрипта: source/ должен быть в sys.path
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from patcher.agy.discovery import find_agy_binary, resolve_agy_path
from patcher.agy import patcher as agy_patcher
from patcher.ide.discovery import find_install_root, find_main_js
from patcher.ide import patcher as ide_patcher

TARGETS = ("agy", "ide")


def _clean(raw):
    return (raw or "").strip().strip('"').strip("'")


def resolve_target(target, path=""):
    """Возвращает путь к файлу-цели или '' если цель не найдена."""
    path = _clean(path)
    if target == "agy":
        return resolve_agy_path(path) if path else find_agy_binary()
    if target == "ide":
        if path:
            resolved = os.path.abspath(os.path.expandvars(os.path.expanduser(path)))
            if os.path.isdir(resolved):
                return find_main_js(resolved)
            return resolved
        root = find_install_root()
        return find_main_js(root) if root else ""
    raise ValueError(f"unknown target: {target}")


def get_status(target, path=""):
    resolved = resolve_target(target, path)
    if not resolved or not os.path.isfile(resolved):
        return {"target": target, "path": "", "status": "not_found"}
    if target == "agy":
        status, _ = agy_patcher.get_status(resolved)
    else:
        with open(resolved, "r", encoding="utf-8", errors="replace") as f:
            status = "patched" if ide_patcher.is_already_patched(f.read()) else "unpatched"
    return {"target": target, "path": resolved, "status": status}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Non-interactive patcher for Antigravity CLI/IDE")
    parser.add_argument("action", choices=("status", "patch", "restore"))
    parser.add_argument("--target", required=True, choices=TARGETS)
    parser.add_argument("--path", default="", help="file or install dir (optional)")
    parser.add_argument("--yes", action="store_true", help="assume yes for every prompt")
    args = parser.parse_args(argv)

    info = get_status(args.target, args.path)
    if info["status"] == "not_found":
        print(json.dumps(info, ensure_ascii=False))
        print(f"[!] target not found: {args.target}", file=sys.stderr)
        return 2

    target_path = info["path"]
    print(json.dumps(info, ensure_ascii=False))

    if args.action == "status":
        return 0

    if not args.yes:
        print("[!] refusing to modify files without --yes", file=sys.stderr)
        return 3

    if args.target == "agy":
        if args.action == "patch":
            ok = agy_patcher.do_patch_agy(target_path, assume_yes=True)
        else:
            ok = agy_patcher.do_restore_agy(target_path, assume_yes=True)
    else:
        if args.action == "patch":
            ok = ide_patcher.do_patch(target_path, assume_yes=True)
        else:
            ok = ide_patcher.do_restore(target_path, assume_yes=True)

    after = get_status(args.target, args.path)
    print(json.dumps(after, ensure_ascii=False))
    if after["status"] == ("patched" if args.action == "patch" else "unpatched"):
        print("[+] OK")
        return 0
    print("[!] post-check failed", file=sys.stderr)
    return 4


if __name__ == "__main__":
    sys.exit(main())
