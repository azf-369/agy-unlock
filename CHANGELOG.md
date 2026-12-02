# Changelog

All notable changes to this fork are documented here.
The project is a derivative of AvenCores/open-antigravity-patcher and remains
under GPL-3.0 (see LICENSE and NOTICE).

## [Unreleased] — 2026-12-01

### Added
- `agy`: discovery of the CLI binary in `~/.gemini/bin` and
  `~/.gemini/antigravity-cli/bin`, plus the `antigravity(.exe)` alias.
- `agy`: `CLI_GATE_X64_AUTH` — bypass for the second eligibility check in CLI
  1.5.x (`cmp byte[rcx+8],0` → `test rcx,rcx ; nop`), registered through the
  new `OptionalGate` so builds without this signature patch unchanged.
- `automation.py`: non-interactive `status` / `patch` / `restore` entry point
  for CLI and IDE (`--yes`). Desktop/Manager is intentionally not exposed.
- `test-agy/test_discovery_patch.py`: discovery, gate match/miss, OptionalGate,
  backup → patch → restore round-trip, and a regression test asserting that
  Antigravity Desktop files keep identical SHA-256.
- `NOTICE`: upstream (GPL-3.0) and third-party (MIT) attribution, plus the list
  of modifications (GPL-3.0 §5a).

### Changed
- `agy/discovery.py`: `_win_find` / `_posix_find` / `resolve_agy_path` now also
  consider the downloaded-binary directories and the `antigravity` name.
- `agy/patcher.py`, `ide/patcher.py`: `assume_yes` parameter for automation;
  default interactive behaviour is unchanged.
- `README.md`: documented the 1.5.x second check, the shared CLI/IDE binary and
  the non-interactive entry.

### Renamed
- Project/repository renamed to `agy-unlock`: README titles, clone examples,
  update source (`GITHUB_REPO`), package/archive name, CLI banner and PyInstaller
  metadata. Upstream attribution URLs are unchanged.

### Documentation
- `docs/VERSIONS.md` — tested versions and gate signatures.
- `docs/TROUBLESHOOTING.md` — failure modes (update overwrite, gate mismatch,
  proxy variables, server-side 403/500, restore).
- `docs/REPRODUCE.md` — clean-machine walkthrough, Desktop extra steps and
  IDE "not supported" note.
- `README.md` — English "This fork" section with support matrix and quick start.

- `README.md` rewritten as the concise English default; new
  `README.zh-CN.md` mirrors it; the previous Russian README is archived
  verbatim (with a note) as `docs/README.ru.md`.

### Known limitations
- Antigravity IDE is **not supported**: the "this account is ineligible" screen
  still appears on 2.9.0 even with `main.js` patched and the backend patched.
- Server-side rejections (`403 SUBSCRIPTION_REQUIRED`,
  `LOCATION_NOT_ELIGIBLE`, HTTP 500) cannot be bypassed locally.
- CLI auto-updates overwrite the patch; re-run the patch after an update.
- The Go backend does not read the Windows system proxy; `HTTPS_PROXY` /
  `HTTP_PROXY` / `ALL_PROXY` must be set for the process.
