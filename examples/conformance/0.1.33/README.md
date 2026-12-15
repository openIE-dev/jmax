# JMax 0.1.33 platform checks

[Installers and archives](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33) · [Checksums](SHA256SUMS) · [Previous release](https://github.com/openIE-dev/jmax/releases/tag/v0.1.32) · [Changes](../../../CHANGELOG.md) · [Replay the format study](../development/format/)

The five command line programs ran the [module checks](../development/format/verify_format.py) and scientific regression studies. A working executable and a clean installation are separate checks.

| Target | Observed execution | Installer result | Remaining checks |
|---|---|---|---|
| Apple silicon | Native ARM64 | Universal package and both executable signatures verified | Apple notarization, clean installation, upgrade, rollback and removal |
| Intel Mac | x86-64 under Rosetta | Same universal package | Intel hardware run and the macOS installer checks above |
| Linux x86-64 | Native | Ubuntu 24.04 and Debian 13 fresh installation, upgrade, downgrade, re-upgrade and purge | Other distributions |
| Linux ARM64 | Native | Same two distributions and complete package cycle | Other distributions |
| Windows x86-64 | Windows PowerShell and PowerShell 7 | Unsigned MSI administrative extraction and executable comparison | Signing, clean installation, repair, upgrade, rollback and removal |
| Studio | Chromium at 390 and 1350 pixels | Editor, undo, original input recovery, saved file and mapped error locations | Other browser engines and independent accessibility acceptance |

## Rollback and recovery

Keep the original project files and verify both releases against their respective checksums. The 0.1.32 executables predate `fmt` and semicolon matrix rows. Use nested rows for files that must also run there. A downgrade cannot translate a newer script. The [Linux replay](../check-linux.sh) runs in disposable network-isolated containers. It compares executable digests across the round trip, checks the original script and its formatted copy, then verifies removal. Debian 12 must reject these packages because its glibc is older than 2.39.

## Reproduce the Debian packages

Download the two Linux `.tar.gz` files into a directory. On Linux with Python 3.10+ and dpkg-deb 1.23.7, run `python3 rebuild.py /path/to/archives`. Add an existing empty output directory as a second argument to retain both rebuilt packages. The verifier compares the archives and resulting packages with [the recorded SHA-256 hashes](SHA256SUMS). Packaging fixes ownership, permissions, timestamps and compression. This check starts with published executables. Reproducing the compiler build and signed installers from source remains open.

## Check command and browser interfaces

Place both Linux x86-64 executables in separate folders and name each `jmax`. Run `python3 check-api.py ./previous/jmax ./current/jmax` here. This checks usage lines and long options for the 98 commands present in 0.1.32 and compares 16 exported TypeScript function declarations. The additions are `fmt` and `format_module`. These interface checks cannot establish equivalence of numerical behavior or ABI compatibility.

[Observed outputs](observed.txt) include the packaging tool version, digests, interface counts, distribution image identifiers and installation results.
