#!/usr/bin/env python3
"""Build a reproducible source archive from git-tracked files.

The archive is produced with `git archive`, so it contains exactly the files
that are tracked at HEAD (no caches, no *.bak/*.agybak, no untracked scratch
files) and respects .gitattributes.

Usage:
    python scripts/dist.py                 # build dist/<name>.zip + SHA256SUMS
    python scripts/dist.py --verify        # also extract and run `status`
    python scripts/dist.py --allow-dirty   # build from a dirty tree (not for release)
"""

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACKAGE = "antigravity-unlock"


def run(cmd, cwd=None):
    return subprocess.run(
        cmd, cwd=cwd or ROOT, check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )


def git(*args):
    return run(["git", "-C", ROOT, *args]).stdout.strip()


def read_version():
    path = os.path.join(ROOT, "VERSION")
    if os.path.isfile(path):
        with open(path, "r", encoding="utf-8") as f:
            value = f.read().strip()
        if value:
            return value
    try:
        return git("describe", "--tags", "--always")
    except subprocess.CalledProcessError:
        return "0.0.0"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build(out_dir, allow_dirty):
    dirty = git("status", "--porcelain")
    if dirty and not allow_dirty:
        print("working tree is dirty; commit first or pass --allow-dirty", file=sys.stderr)
        print(dirty, file=sys.stderr)
        return None

    version = read_version()
    name = "%s-%s" % (PACKAGE, version)
    os.makedirs(out_dir, exist_ok=True)
    archive = os.path.join(out_dir, name + ".zip")

    run(["git", "-C", ROOT, "archive", "--format=zip",
         "--prefix=%s/" % name, "-o", archive, "HEAD"])

    digest = sha256(archive)
    sums = os.path.join(out_dir, "SHA256SUMS")
    with open(sums, "w", encoding="utf-8", newline="\n") as f:
        f.write("%s  %s\n" % (digest, os.path.basename(archive)))

    with zipfile.ZipFile(archive) as zf:
        names = zf.namelist()

    print("version : %s" % version)
    print("archive : %s" % archive)
    print("files   : %d" % len(names))
    print("sha256  : %s" % digest)
    print("sums    : %s" % sums)
    return archive


def verify(archive):
    tmp = tempfile.mkdtemp(prefix="agdist_")
    try:
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(tmp)
        roots = [d for d in os.listdir(tmp) if os.path.isdir(os.path.join(tmp, d))]
        if len(roots) != 1:
            print("unexpected archive layout: %r" % roots, file=sys.stderr)
            return False
        script = os.path.join(tmp, roots[0], "source", "patcher", "automation.py")
        if not os.path.isfile(script):
            print("automation.py missing from archive", file=sys.stderr)
            return False
        proc = subprocess.run(
            [sys.executable, script, "status", "--target", "agy"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        print("verify  : %s" % proc.stdout.strip())
        return proc.returncode == 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the source archive")
    parser.add_argument("--out", default=os.path.join(ROOT, "dist"))
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--allow-dirty", action="store_true")
    args = parser.parse_args(argv)

    archive = build(args.out, args.allow_dirty)
    if not archive:
        return 1
    if args.verify and not verify(archive):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
