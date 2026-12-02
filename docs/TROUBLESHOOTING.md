# Troubleshooting

## The patch is not applied / disappeared

`agy` auto-updates itself (and Antigravity IDE ships its own copy). An update
replaces the binary and the patch is gone.

```bash
python source/patcher/automation.py status --target agy
python source/patcher/automation.py patch  --target agy --yes
```

Check `docs/VERSIONS.md` if `status` reports `unknown`.

## `gate signature not found (unsupported version?)`

The build compiles the eligibility check differently. The tool deliberately
refuses to write in this case. Do **not** patch by hand. Collect:

* `agy --version`
* `python source/patcher/automation.py status --target agy`
* the exact error text

and report it. Existing gate descriptions are in
`source/patcher/agy/patcher.py`.

## `Eligibility check failed:` with an empty reason

Seen on CLI 1.5.x before gate B existed. Confirm both gates are patched:

```bash
python source/patcher/automation.py status --target agy
```

It must print `patched`. If it prints `unpatched`, apply the patch; if the
binary was replaced by an update, the signature may have moved.

## `Account ineligible` in the CLI log

The log lives in `%USERPROFILE%\.gemini\antigravity-cli\cli.log` (CLI) or
`%USERPROFILE%\.gemini\antigravity\cli.log` (IDE backend). If it appears while
`status` says `patched`, check that you are running the patched copy
(`find_agy_binary()` also accepts `%USERPROFILE%\.gemini\bin`).

## Antigravity IDE still shows "this account is ineligible"

Known limitation — **IDE is not supported by this fork**. `main.js` and the
backend can both be patched and the screen still appears (reproduced on 2.9.0).
Do not open issues about IDE support.

## Network errors / timeouts / empty model list

The Go backend does not read the Windows system proxy. Export proxy variables
for the process that launches `agy`:

```bat
set HTTP_PROXY=http://127.0.0.1:7897
set HTTPS_PROXY=http://127.0.0.1:7897
set ALL_PROXY=http://127.0.0.1:7897
set NO_PROXY=127.0.0.1,localhost,::1
```

```bash
export HTTPS_PROXY=http://127.0.0.1:7897
export HTTP_PROXY="$HTTPS_PROXY" ALL_PROXY="$HTTPS_PROXY"
export NO_PROXY=127.0.0.1,localhost,::1
```

Adjust the port to your own proxy. TUN mode is not required once the variables
are set.

## `HTTP 403` / `SUBSCRIPTION_REQUIRED` / `LOCATION_NOT_ELIGIBLE` / `HTTP 500`

Server-side decisions about the account, not about the local binary. No local
patch can change them. Use an account (and a network exit) in a supported
region, or a plan that covers the requested model.

## `Permission denied` while patching

* Windows: close Antigravity CLI / IDE first — the binary is locked while it runs.
* Desktop patch: run the patcher as administrator (upstream behaviour).
* POSIX: the tool replaces the binary atomically, a running process does not
  block it; check directory permissions instead.

## Restoring

```bash
python source/patcher/automation.py restore --target agy --yes
```

Backups: `agy.exe.agybak` next to the binary, `main.js.bak` for the IDE.
`restore` only works while the file is still recognised as patched; keep the
backup if you plan to downgrade.
