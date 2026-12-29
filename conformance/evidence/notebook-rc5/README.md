# JMax 0.1.34-rc.5 native preview

[Download](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.5) · [Install or roll back](https://openie-dev.github.io/jmax/install.html) · [Acceptance dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html)

## What changed for users

A malformed number could shift a row or disappear from a vector. The shared matrix, vector and sparse readers now reject a malformed row, missing cell or nonfinite value. Sparse coordinates must be zero based and contain exactly three fields. Numerical files opened by these helpers must be regular files of at most 32 MiB. The limits are one million dense values, vector elements or sparse records and a maximum inferred sparse dimension of one million. Solver fill-in and execution cost still depend on the problem. Unix MCP input snapshots also reject files with multiple hard links.

These are CPU previews for Linux x86-64 with glibc 2.39 or newer and Apple silicon macOS. The macOS build has an ad hoc signature and no notarization. Stable 0.1.33 remains available.

## Evidence from 29 December 2026

| Check | Linux | Apple silicon |
|---|---|---|
| 401 Rust tests, native builds and feature checks | [Log](linux/build.txt) | [Log](mac/build.txt) |
| All-target workspace check and 102 further FX and FEM tests | [Log](linux/workspace.txt) | [Log](mac/workspace.txt) |
| 141 commands across nine chapters and two example guides | [Manual](linux/manual.json) | [Manual](mac/manual.json) |
| 46 further CPU commands from 14 shell blocks | [CLI reference](linux/guide.json) | [CLI reference](mac/guide.json) |
| 124 numerical comparisons | [Native](linux/native.json) · [Wasm](linux/browser.json) | [Native](mac/native.json) · [Wasm](mac/browser.json) |
| Transport, permissions and size limits | [MCP](linux/mcp.json) · [Grants](linux/grants.json) · [Limits](linux/limits.json) | [MCP](mac/mcp.json) · [Grants](mac/grants.json) · [Limits](mac/limits.json) |
| 99 commands and 92 MCP schemas | [Catalog](linux/interfaces.json) | [Catalog](mac/interfaces.json) |
| 65,536 columns, rank 1 and singular value 256 | [512 MiB ceiling](linux/wide.json) | [No memory ceiling](mac/wide.json) |
| Install, revert to stable, reinstall and reject five damaged states | [Cycle](linux/cycle.json) | [Cycle](mac/cycle.json) |

Each platform rebuilt in two separate target directories on one machine. Both archive builds also matched. The Linux [manual](offline.txt) and [CLI guide](isolated.txt) ran in Debian 13 with a temporary home, no network and a read-only container. These are selected workflows. The remaining guides, platform coverage and independent participant studies are tracked separately.

The [Metal study](metal/result.txt) used a separate neural-gpu build on Apple M3 Ultra. It passed 1,884 comparisons on two seeds and rejected 14 invalid requests. See the [raw comparison](metal/comparison.json) and the [GPU command output](metal/gpu.json). The downloadable CPU builds skip this hardware command.

[Julia](references/Julia.txt), [R](references/R.txt) and [GNU Octave](references/Octave.txt) ran the 124 cases again on Apple silicon. The [versions](references/versions.txt), programs and raw output are included. Both native targets and the unchanged [rc.4 browser module](web.txt) were checked against those same results. No new MATLAB, Simulink or Wolfram results are claimed.

## Package checks

All 41 workspace members inherit Apache-2.0 OR MIT. Existing lint policies apply to their original crates. The command-line image dependency is enabled only for GPU rendering. The standalone legacy CLI also passed 47 tests and a GPU check with no manifest warnings. Its unmodified vendored renderer still emits unused Rust import and variable warnings.

The [inventory](inventory.json) covers 425 components including nine [patched sources](origins.json). The [actual lock](audit-locked.json) and [upstream identity check](audit-upstream.json) found zero warnings or known vulnerabilities with no advisory exclusions. The [separate legacy scan](legacy.json) covers the unchanged 268-package lock. [License review](deny-strict.log) and [package lists](check.json) passed.

## Repeat the checks

Pin the build key to a trusted rc.2 copy. From this evidence directory, run the first three commands. Run the remaining commands from the public repository root using the downloaded executable. Use the archived checkout for matching guide text.

```sh
cmp allowed_signers ../notebook-rc2/allowed_signers
python3 -B verify.py
cd ../../..
proof=conformance/evidence/notebook-rc5
python3 -B "$proof/cli_guide.py" /path/to/jmax
python3 -B "$proof/record.py" /path/to/jmax
python3 -B "$proof/wide.py" /path/to/jmax
python3 -B examples/conformance/survival-v1/verify.py --native "$proof/linux/native.json" --browser "$proof/linux/browser.json" --Julia "$proof/references/Julia.txt" --R "$proof/references/R.txt" --Octave "$proof/references/Octave.txt"
```

The signed manifest binds release inputs, evidence and archive hashes. The release checksum signature is separate from operating-system signing.
