# Tested versions

This fork is verified against the versions below. `agy` ships as a self-updating
binary, so an update can invalidate a patch: always re-run
`automation.py status --target agy` after updating.

## CLI (supported)

| Version | Platform | Result | Notes |
|---|---|---|---|
| 1.5.21 | Windows 11 x64 | **verified working** | both x64 gates present; `agy models` returned 20 models; `agy -p` exit code 0 |
| 1.5.8 | Windows x64 | gate A matched, not re-verified | replaced by auto-update before full verification |
| 1.2.7 | arm64 (upstream test) | upstream gates only | not verified on this fork |

## Other targets

| Target | Version | Status | Notes |
|---|---|---|---|
| Antigravity IDE | 2.9.0 (Windows) | **unsupported** | `main.js` patched, backend patched, yet the "account is ineligible" screen persists |
| Antigravity Desktop | 2.36.0 (Windows) | upstream capability, as-is | this fork does not change `manager/*` |

## Gates used by the CLI patch (x64)

| Gate | Signature core | Fix |
|---|---|---|
| A — eligibility screen | `48 85 c0 0f 84 .... 80 78 08 00 0f 85 ....` | `48 85 c0 90` (at +9) |
| B — auth verdict (1.5.x) | `48 85 c0 0f 85 .... 48 85 c9 0f 84 .... 80 79 08 00 0f 85 ....` | `48 85 c9 90` (at +18) |

Gate B is registered through `OptionalGate`: on builds that do not contain it,
only gate A is applied and behaviour is unchanged.

If **gate A** is not found, the tool refuses to write and prints
`gate signature not found (unsupported version?)`. Do not guess offsets —
open an issue with the output of `agy --version` and `automation.py status`.

## Known gaps

- **arm64 builds are not covered.** Running the upstream `test_cli_releases.py`
  against release 1.5.21 reports four failures (`agy_cli_linux_arm64`,
  `agy_cli_linux_arm64_musl`, `agy_cli_mac_arm64`, `agy_cli_windows_arm64`:
  `no gate matched`). All x64 archives matched. This fork patches and verifies
  x64 only; CI runs the offline tests and skips the network release test.
