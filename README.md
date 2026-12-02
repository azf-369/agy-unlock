> **Modifications (2026-12-01/02, GPL-3.0 §5a):** this fork adds CLI discovery,
> the CLI 1.5.x auth gate, the non-interactive entry, tests and docs.
> See [`NOTICE`](NOTICE) and [`CHANGELOG.md`](CHANGELOG.md).

# agy-unlock

**English** · [简体中文](README.zh-CN.md)

> Unofficial fork. Not affiliated with, endorsed by, or sponsored by AvenCores
> or Google. "Antigravity" and "agy" are Google product names used descriptively.
> The repository name is provisional and may change.

Makes the **Antigravity CLI (`agy`)** work where the app reports the account as
ineligible, by patching two eligibility checks in the `agy` binary. Based on
[AvenCores/open-antigravity-patcher](https://github.com/AvenCores/open-antigravity-patcher)
(GPL-3.0).

## Support matrix

| Target | Status | Notes |
|---|---|---|
| CLI `agy` | **supported** | verified with `agy` 1.5.21 on Windows 11 x64 |
| Antigravity Desktop (`language_server`) | optional, upstream as-is | the tool never patches it unless you ask; apply at your own risk |
| Antigravity IDE (`main.js`) | **not supported** | patched upstream code is kept, but the "account is ineligible" screen persists on 2.9.0 |
| VS Code extension | upstream as-is | unchanged by this fork |

## Requirements

- Python 3.9+ (`packaging` is the only runtime dependency)
- Antigravity CLI installed **and already signed in** (it authenticates silently
  from the OS keyring; no token is stored in this repository)
- Network access to Google. The `agy` backend is a Go program: it reads
  `HTTPS_PROXY`, `HTTP_PROXY` and `ALL_PROXY` from the environment and
  **never** the Windows system proxy.

```bat
set HTTPS_PROXY=http://127.0.0.1:<port>
```
```bash
export HTTPS_PROXY=http://127.0.0.1:<port>
```

## Quick start

```bash
git clone <repository-url> agy-unlock
cd agy-unlock
python -m pip install -r source/requirements.txt

# 1. read-only: where is agy and is it patched?
python source/patcher/automation.py status --target agy

# 2. apply (creates <agy>.agybak next to the binary)
python source/patcher/automation.py patch --target agy --yes

# 3. verify
agy models
agy -p "reply with one short sentence"

# 4. undo
python source/patcher/automation.py restore --target agy --yes
```

Non-standard install location? Pass it explicitly instead of editing the source:

```bash
python source/patcher/automation.py status --target agy --path "<file-or-directory>"
```

Exit codes: `0` success, `2` target not found, `3` missing `--yes`,
`4` post-check failed (nothing changes on failure).

## Known limitations

- **IDE is not supported.** Both `main.js` and the backend can be patched and
  the ineligible screen still appears (reproduced on Antigravity IDE 2.9.0).
- Server-side answers (`403 SUBSCRIPTION_REQUIRED`, `LOCATION_NOT_ELIGIBLE`,
  HTTP 500) are account/region decisions; no local patch changes them.
- `agy` auto-updates overwrite the patch — re-run `patch` after an update.
- Windows x64 is the only verified platform; macOS/Linux discovery exists but
  is untested here.
- Patching modifies an unsigned binary; antivirus or Smart App Control may warn.

## Documentation

- [docs/VERSIONS.md](docs/VERSIONS.md) — verified versions and gate signatures
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) — failure modes and fixes
- [docs/REPRODUCE.md](docs/REPRODUCE.md) — clean-machine walkthrough
- [docs/README.ru.md](docs/README.ru.md) — archived Russian README from the
  upstream lineage (kept for reference and attribution)

## License and attribution

GPL-3.0 — see [LICENSE](LICENSE). This repository is a derivative work of
[AvenCores/open-antigravity-patcher](https://github.com/AvenCores/open-antigravity-patcher)
(upstream commit `b59258f`), copyright © AvenCores and contributors.

Upstream credits [eligibility-antigravity-patcher](https://github.com/QNIX-Dev/eligibility-antigravity-patcher)
by QNIX-Dev (MIT); that attribution is retained. A list of every change made by
this fork is in [NOTICE](NOTICE) and [CHANGELOG.md](CHANGELOG.md); those changes
are released under GPL-3.0 as part of this derivative work.

No warranty. Use at your own risk; patching software may violate its terms of
service.
