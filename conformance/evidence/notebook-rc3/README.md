# JMax 0.1.34-rc.3 native preview

[Downloads](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.3) · [Installation and rollback](https://openie-dev.github.io/jmax/install.html) · [Tracker](https://openie-dev.github.io/jmax/reference/dashboard.html)

Both native builds were made twice with separate output and source paths on the same host per platform. Each pair matched byte for byte. The two builders each assembled both tar files twice. All four copies of each archive agreed. The build key signs the evidence and asset hashes. The Apple executable has an ad hoc signature. This preview has no Apple notarization or Windows installer. Use trusted inputs.

| Acceptance evidence | Linux x86-64, glibc 2.39+ | Apple silicon macOS |
|---|---|---|
| Rust tests for CLI, statistics and notebook | [250 passed](linux/build.txt) | [250 passed](mac/build.txt) |
| Install 0.1.33, update, roll back, update, reject five corruptions | [Passed](linux/cycle.json) | [Passed](mac/cycle.json) |
| Fresh radio notebook after each update | 6.6475 J | 6.6475 J |
| Command declarations and MCP schemas unchanged from rc.2 | [99 and 92](linux/interfaces.json) | [99 and 92](mac/interfaces.json) |
| Numerical controls against pinned R, Julia and Octave outputs | [124 passed](linux/native.json) | [124 passed](mac/native.json) |
| Recovery regression suite | [Passed](linux/recovery.json) | [Passed](mac/recovery.json) |
| Resource checks and access grants | [Limits](linux/limits.json) · [Grants](linux/grants.json) | [Limits](mac/limits.json) · [Grants](mac/grants.json) |
| Selected guide commands | [141 passed](linux/manual.json) | Last replay on [rc.2](../notebook-rc2/mac/manual.json) |

These results cover the selected workflows and the two native hosts. The web kernel remains rc.2. Intel macOS, Linux ARM64 and Windows remain on their existing channels. Wider ecosystem parity, comprehensive memory and isolation testing, independent reproduction and user studies remain open. The [reference controls](../../../examples/conformance/survival-v1/) are stored results. No new MATLAB or Mathematica run is counted.

## License and dependency review

The [41 first-party packages](check.json) are available under Apache-2.0 OR MIT, copyright 2026 Open Interface Engineering, Inc. The [locked inventory](inventory.json) covers 423 components, including 382 registry entries. All 41 Cargo package lists include COPYRIGHT, LICENSE-APACHE and LICENSE-MIT with matching bytes. An altered license failed verification. The [strict license scan](deny-strict.log) includes private packages. The [advisory scan](audit.json) recorded zero known vulnerabilities and two maintenance warnings, chrono and paste. Earlier signed reports retain the original 30 missing and 11 unrecognized declarations. The new findings apply to rc.3 only.

## Replay

Use the public key from a separately trusted copy of [rc.2](../notebook-rc2/allowed_signers). Run the following from this directory. The optional final two arguments of verify.py check a private source checkout and a directory containing the two archives and installer. Use Python 3.11 or newer and OpenSSH with signature verification.

```sh
cmp allowed_signers ../notebook-rc2/allowed_signers
python3 -B verify.py
python3 -B record.py /path/to/rc3/jmax
mkdir -p result
python3 -B interfaces.py /path/to/rc3/jmax
python3 -B cycle.py /path/to/preview-archives /path/to/stable-archives
```

The [cycle](cycle.py) uses a disposable home directory. The [record tests](record.py) exercise JSON recovery after oversized and malformed input, both multiline terminators, long text records and four file readers. The [packager](assemble.py) reads the shared notices, license files and inventory from the working directory and executables from native31/linux/jmax and native31/mac/jmax. Run it with an output directory argument. Only the release inputs and packaging method are public. The private compiler source is required for a fresh compilation.
