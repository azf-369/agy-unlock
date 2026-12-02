# Reproduce from a clean machine

Minimal path: from `git clone` to a working CLI. Nothing here modifies
Antigravity Desktop.

## 1. Requirements

| Item | Notes |
|---|---|
| Python | 3.9+ (`packaging` is the only runtime dependency) |
| Antigravity CLI (`agy`) | installed and **already logged in** (it authenticates silently from the OS keyring); 1.5.21 x64 is the verified version |
| Network | the machine must be able to reach Google. The Go backend reads `HTTPS_PROXY` / `HTTP_PROXY` / `ALL_PROXY`, **never** the Windows system proxy |
| OS | Windows 10/11 x64 verified; macOS/Linux paths are handled by discovery but not verified on this fork |

No admin rights are needed for the CLI target. The Desktop target (optional)
does need them.

## 2. Clone and install

```bash
git clone https://github.com/azf-369/agy-unlock.git agy-unlock
cd agy-unlock
python -m pip install -r source/requirements.txt
```

## 3. Check discovery (read-only)

```bash
python source/patcher/automation.py status --target agy
```

Expected on a stock install:

```json
{"target": "agy", "path": "...\\.gemini\\bin\\agy.exe", "status": "unpatched"}
```

* `not_found` → the CLI is missing, or it lives outside the searched
  locations; pass it explicitly with `--path <file-or-directory>`.
* `unknown` → found, but the gate signature does not match this build:
  do not patch, see [VERSIONS.md](VERSIONS.md).

## 4. Patch

```bash
python source/patcher/automation.py patch --target agy --yes
```

The tool creates `agy.exe.agybak` next to the binary and prints the SHA-256
before/after. If several gates apply, each is listed with its offset.

## 5. Verify the patch works

Set the proxy variables for the current shell first (values are examples):

```bat
set HTTPS_PROXY=http://127.0.0.1:7897
set HTTP_PROXY=%HTTPS_PROXY%
set ALL_PROXY=%HTTPS_PROXY%
set NO_PROXY=127.0.0.1,localhost,::1
"%USERPROFILE%\.gemini\bin\agy.exe" models
"%USERPROFILE%\.gemini\bin\agy.exe" -p "reply with one short sentence"
```

```bash
export HTTPS_PROXY=http://127.0.0.1:7897
export HTTP_PROXY="$HTTPS_PROXY" ALL_PROXY="$HTTPS_PROXY"
export NO_PROXY=127.0.0.1,localhost,::1
~/.gemini/bin/agy models
~/.gemini/bin/agy -p "reply with one short sentence"
```

Pass criteria:

* `models` prints a list and exits 0;
* `-p` prints an answer and exits 0;
* no `Eligibility check failed` / `Account ineligible` in the output;
* `status` still reports `patched`.

## 6. Restore

```bash
python source/patcher/automation.py restore --target agy --yes
python source/patcher/automation.py status  --target agy     # -> unpatched
```

## 7. Desktop (optional, higher risk)

Desktop is a separate, upstream capability and is **not** exercised by the
steps above.

1. Close Antigravity completely (tray → Quit; verify no `Antigravity` process).
2. Run the interactive menu as administrator: `python source/main.py`.
3. `PATCH → 2` applies the `language_server` patch (`.agybak` backup kept).
4. The Go backend still needs proxy variables: start Antigravity from a shell
   that exports them, or use a launcher that injects them into the process.
5. Risks: an unsigned binary may be flagged by AV/Smart App Control; server-side
   `403 SUBSCRIPTION_REQUIRED` cannot be fixed locally; a wrong restore from an
   old backup can break the app — verify the backup size first.

Restore: `RESTORE → 6` in the same menu.

## 8. IDE (not supported)

`PATCH → 1` exists (upstream code) and `automation.py --target ide` works, but
the "this account is ineligible" screen is still shown on Antigravity IDE
2.9.0. Treat the IDE as unsupported and do not file bugs about it.

## 9. Safety notes

* Never commit `*.agybak` / `*.bak` — they are local backups, already ignored.
* Keep the printed SHA-256 values; they are your rollback proof.
* `restore` refuses if the file is not recognised as patched; keep the backup
  before upgrading `agy`.
* Verify downloads with the published `SHA256SUMS` when using a release archive.
