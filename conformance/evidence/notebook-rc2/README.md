# JMax Notebook 0.1.34-rc.2 · 29 December 2026

[Open the radio study](https://charlot-lang.dev/notebook/?example=window) · [Acceptance dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html) · [Checklist](../../../docs/src/reference/completion.md)

This preview updates the Rust CLI and WebAssembly notebook kernel. The web interface declarations and unmodified JavaScript binding match rc.1. Deployment rewrites the module path. The previous web module and loader are retained for cached clients. The stable desktop installers have not changed.

| Evidence | Linux x86-64 | macOS arm64 | Browser |
|---|---|---|---|
| CLI, statistics and notebook Rust tests | 248 passed | 248 passed | Compiled to WebAssembly |
| Selected [numerical comparisons](../../../examples/conformance/survival-v1/) | [124/124](linux/native.json) | [124/124](mac/native.json) | [124/124](linux/browser.json) |
| Published command replay | [141/141](linux/manual.json) | [141/141](mac/manual.json) | Standalone exports require separate review |
| Migration fixtures | [11 accepted, 5 rejected](linux/migration.json) | [11 accepted, 5 rejected](mac/migration.json) | Native tool |
| Symbolic integration | [38 cases](linux/integrals.json) | [38 cases](mac/integrals.json) | Native proof replay |
| Evaluator limits | [8 cases](linux/limits.json) | [8 cases](mac/limits.json) | Same module on each host |
| Project permissions and redaction | [Local grants](linux/grants.json) | [Local grants](mac/grants.json) | Separate browser controls |
| MCP protocol recovery | [Record boundaries](linux/mcp.json) | [Record boundaries](mac/mcp.json) | Native service |
| Isolated upgrade and rollback | [Four activations](linux/rollback.json) | [Four activations](mac/rollback.json) | Prior assets retained |
| [Radio runtime](../../../examples/conformance/window-v1/) | [16 Lean checks and 32 corners](../window-v1/linux.json) | [Same proof and results](../window-v1/mac.json) | Fresh run at 390 and 1350 pixels |

The production browser suite passed on charlot-lang.dev. It includes keyboard access, offline startup, crash recovery, data export, RF optimization and notebook execution. The two-clock model matched 49 samples and 22 events at both widths, with maximum absolute error 1.78e−15 against the analytic model. R, Julia and Octave comparisons use the recorded values for the selected inputs. This is partial product coverage. The installed baseline in the earlier comparison file refers to the former binary.

## How to reproduce the checks

Use the trusted JMax executable for each platform. The public procedures cover [numerics](../../../examples/conformance/survival-v1/), [permissions](../../../examples/conformance/isolation-v1/), [limits](../../../examples/conformance/limits-v1/), [manual commands](../../../examples/conformance/manual-v1/), [migration](../../../examples/conformance/development/migration/) and [controller traces](../../../examples/hybrid/). The integration verifier defaults to the older release. In examples/integrals run the following for this preview.

```sh
python3 -B -c 'import verify_integrals as v; v.VERSION="0.1.34-rc.2"; v.main()' "$JMAX"
```

From this evidence directory run the following with two trusted native binaries. The check uses a temporary home and never switches the user's active executable. It exercises a fresh install, upgrade, rollback, upgrade and removal at the CLI level. It leaves production disaster recovery open.

```sh
python3 rollback.py "$RC1" "$RC2" ../../../examples/conformance/window-v1/window.jmnb
python3 verify.py
```

The verification script checks the [manifest](manifest.json), rejects altered content and checks all 20 replay hashes. OpenSSH must support ssh-keygen -Y. The local build evidence key fingerprint is **SHA256:VVQtmx9LQI9KW3UPXX6sLYg1t25b2b3B4dB7i86AAyE**. Compare the key against a separately trusted copy. A key in the same checkout cannot independently establish publisher identity. This signature does not establish platform signing or notarization.

## Remaining work

- **H05, O04, O05, R02 and X02.** The [RF fixture and measurement importer](../../../examples/conformance/rf-window-v1/) support a one-port example and two trace types. Native MATLAB, RF Toolbox, Simulink, Mathematica, calibrated measurements and the full workload matrix remain outstanding.
- **U02, U03 and U04.** More per-command resource and isolation coverage is required. The internal CycloneDX inventory covers 423 locked packages. Seven previously reported vulnerabilities cleared in the updated lock. Two maintenance warnings remain for chrono and paste. All 41 cargo-deny license errors concern first-party declarations. Thirty are absent and eleven require clarification of BSL-1.1. The review remains open.
- **V02, V03 and V05.** Public platform installers, signing, notarization, clean machine lifecycle and reproducibility across architectures remain open.
- **W02, W03 and W05.** [Two observer kits](../../../examples/conformance/sessions-v1/) are ready. The saved engineer results are control runs only. Both participants and full clean-machine documentation coverage remain pending.
- **X03, X04 and X05.** The two-host checks leave full independent reproduction, all critical defect closures, production recovery and independent final acceptance outstanding.

The [published study](../../../examples/conformance/window-v1/) earns W04 for an end-to-end research demonstration. It uses synthetic inputs and makes no claim of user participation or field validation.
