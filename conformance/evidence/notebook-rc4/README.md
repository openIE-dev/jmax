# JMax 0.1.34-rc.4 · Dependency and numerical review

[Download](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.4) · [Install and roll back](https://openie-dev.github.io/jmax/install.html) · [Dashboard](https://openie-dev.github.io/jmax/reference/dashboard.html)

## What changed

The native preview and WebAssembly kernel use the time crate for calendar dates. The native matrix stack uses pastey. The dependency review removed chrono and paste from the resolved graph. The audit has no ignored advisories.

| Review on 29 December 2026 | Components | Known vulnerabilities | Warnings |
|---|---:|---:|---:|
| [Release lock](audit-locked.json) | 425 | 0 | 0 |
| [Same graph with upstream identities restored](audit-upstream.json) | 425 | 0 | 0 |
| [Legacy standalone CLI lock](legacy.json) | 268 | 0 | 0 |

The [inventory](inventory.json) covers 41 first-party packages, 375 unchanged registry packages and nine [modified upstream packages](origins.json). The review checks all nine against pinned upstream checksums and current source digests. The eight matrix and SIMD packages use a dependency alias. The internal Arrow build omits chrono calendar and timezone helpers unused by the JMax table codec. Its debug view prints physical values. This profile is specific to JMax. The Rust inner type of Column::Date changed to time::Date. [Package lists](check.json) and [strict license results](deny-strict.log) cover the approved dual license and dependency declarations.

## Measured behavior

| Check | Linux x86-64 | Apple silicon |
|---|---|---|
| CLI, data frames, matrices, statistics, notebook | [361 Rust tests](linux/build.txt) | [361 on each of two Studios](mac/build.txt) |
| Wide matrix, 65,536 columns | [Rank 1 and singular value 256 under 512 MiB](linux/wide.json) | [Same result without a memory ceiling](mac/wide.json) |
| Saved Julia, R and Octave comparisons | [124 native](linux/native.json) · [124 browser kernel](linux/browser.json) | [124 native](mac/native.json) · [124 browser kernel](mac/browser.json) |
| Manual commands including Lean | [141 passed](linux/manual.json) | [141 passed](mac/manual.json) |
| CLI and MCP declarations | [99 and 92](linux/interfaces.json) | [99 and 92](mac/interfaces.json) |
| Grant checks and transport limits | [Grants](linux/grants.json) · [MCP](linux/mcp.json) | [Grants](mac/grants.json) · [MCP](mac/mcp.json) |
| Stable to preview, rollback, update and five damage checks | [Passed](linux/cycle.json) | [Passed](mac/cycle.json) |

The calendar test covers a complete 400-year Gregorian cycle and the supported year boundaries. Rank, pseudoinverse and condition number use compact factors. A wide full-row-rank matrix with singular values 5 and 2 now returns condition number 2.5. The full Rust svd API retains its existing shape. The native spectral file readers reject over 32 MiB or one million entries. Unix MCP input opens reject final symlinks and nonregular files and compare device and inode before reading.

Both native executables matched on repeated builds. Linux used two target directories on one host. Apple used two hosts. Both tar archives reproduced identically. The [offline check](offline.txt) ran with networking disabled, a read-only Debian 13 container and a temporary home. The [guide commands](../../../examples/conformance/manual-v1/) are a selected subset. Stored reference comparisons do not count as new MATLAB, Mathematica or participant runs.

## Verification

Use a trusted copy of the build public key from rc.2. Run these commands from this directory with Python 3.11 or newer and OpenSSH. The optional two arguments to verify.py are the private checkout and a directory containing both release archives, install.py and SHA256SUMS. The checksum signature is independent of operating-system signing.

```sh
cmp allowed_signers ../notebook-rc2/allowed_signers
python3 -B verify.py
python3 -B record.py /path/to/jmax
python3 -B wide.py /path/to/jmax
python3 -B cycle.py /path/to/preview-archives /path/to/stable-archives
```

This preview targets Linux x86-64 with glibc 2.39 or newer and Apple silicon macOS. Mac executables carry an ad hoc signature without notarization. The Windows installer and stable 0.1.33 releases remain unchanged. First-party JMax packages are available under Apache-2.0 OR MIT, copyright 2026 Open Interface Engineering, Inc. Third-party terms are included with each archive.
