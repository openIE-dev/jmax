# Install JMax 0.1.33

[Download JMax for your platform](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33).
The archive contains the native command line program. No Rust toolchain is required.
For an interactive editor, open [Studio](https://charlot-lang.dev/studio/)
or the [Notebook](https://charlot-lang.dev/notebook/) in a browser.

[Review the platform checks and rollback results](https://github.com/openIE-dev/jmax/tree/v0.1.33/examples/conformance/0.1.33).

## Native installers

Choose one installation method per computer to avoid shadowing the executable on your path. Verify the matching SHA-256 checksum on the [release page](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33) before installation.

- **macOS** — The [universal package](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax-0.1.33-universal-macos.pkg) installs both architectures at `/usr/local/bin/jmax`. It carries a Developer ID signature. Apple notarization is unconfirmed, so macOS may block installation.
- **Windows** — The [x64 MSI](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax-0.1.33-x86_64-pc-windows-msvc.msi) installs to `C:\Program Files\JMax`. Run `& "$env:ProgramFiles\JMax\jmax.exe" --version` in PowerShell. The MSI is unsigned. The ZIP below is the portable option.
- **Debian and Ubuntu** — Choose [amd64](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax_0.1.33_amd64.deb) or [arm64](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax_0.1.33_arm64.deb). The installer includes both license texts in the standard copyright file. We tested clean installation, upgrades, study replay and removal on Ubuntu 24.04 and Debian 13 on native x86-64 and ARM64 hosts using isolated containers. Debian 12 has glibc 2.36 and cannot run this build.

For Linux packages, verify the matching [amd64 checksum](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax_0.1.33_amd64.deb.sha256) or [arm64 checksum](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax_0.1.33_arm64.deb.sha256) before installation. Keep the package and checksum in the same folder. The release also includes SHA256SUMS for all nine payloads.

```sh
arch=$(dpkg --print-architecture)
file="jmax_0.1.33_${arch}.deb"
sha256sum -c "$file.sha256" && sudo apt install "./$file"
```

The command `jmax --version` reports 0.1.33. Check the packaging revision with `dpkg-query -W jmax`. Remove the package with `sudo apt remove jmax`.

## macOS and Linux

With Homebrew, install the release with `brew install openie-dev/jmax/jmax`.
For an existing installation run `brew update` and `brew upgrade jmax`.

For a standalone installation, choose the target that matches your computer.

| Platform | Target |
|---|---|
| macOS on Apple silicon | `aarch64-apple-darwin` |
| macOS on Intel | `x86_64-apple-darwin` |
| Linux on x86-64 | `x86_64-unknown-linux-gnu` |
| Linux on ARM64 | `aarch64-unknown-linux-gnu` |

This example installs the Apple silicon build for your user account.
Set `target` to another value from the table as needed.

```sh
(
  set -eu
  version=0.1.33
  target=aarch64-apple-darwin
  name="jmax-$version-$target"
  base="https://github.com/openIE-dev/jmax/releases/download/v$version"
  work=$(mktemp -d)
  cd "$work"
  curl -fLO "$base/$name.tar.gz"
  curl -fLO "$base/$name.tar.gz.sha256"
  if command -v sha256sum >/dev/null; then
    sha256sum -c "$name.tar.gz.sha256"
  else
    shasum -a 256 -c "$name.tar.gz.sha256"
  fi
  tar -xzf "$name.tar.gz"
  mkdir -p "$HOME/.local/bin"
  install -m 755 "$name/jmax" "$HOME/.local/bin/jmax"
  "$HOME/.local/bin/jmax" --version
)
```

Add `$HOME/.local/bin` to your shell's `PATH` if needed.

## Windows on x86-64

Run these commands in PowerShell to download and verify the archive.
The extracted folder contains `jmax.exe`.

```powershell
$ErrorActionPreference = 'Stop'
$name = 'jmax-0.1.33-x86_64-pc-windows-msvc'
$base = 'https://github.com/openIE-dev/jmax/releases/download/v0.1.33'
Invoke-WebRequest "$base/$name.zip" -OutFile "$name.zip"
Invoke-WebRequest "$base/$name.zip.sha256" -OutFile "$name.zip.sha256"
$expected = (Get-Content "$name.zip.sha256" -Raw).Split(' ')[0]
if ((Get-FileHash "$name.zip" -Algorithm SHA256).Hash -ne $expected) {
  throw 'The downloaded archive failed verification.'
}
Expand-Archive "$name.zip" -DestinationPath .
& ".\$name\jmax.exe" --version
```

Add the extracted directory to your user `Path` to use `jmax` from any folder.

## Package companion

[Download the native SDK](./reference/interop.md) for C, Rust and Python. It includes its own library.

[Install jmax-pkg](./reference/packages.md) separately to resolve signed source libraries, restore projects offline and [profile typed calculations](./reference/composition.md).

## First run

`jmax --version` should print `jmax 0.1.33`. Run `jmax --help` to see the
available commands. [Replay a notebook](./reference/cli.md#studio-and-notebooks)
or [check an energy receipt](./reference/simulation.md#measuring-energy).
