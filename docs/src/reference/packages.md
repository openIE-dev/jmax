# Signed packages and offline projects

[Download the signed project examples](./projects.md) for stable 0.1.33 and preview 0.1.34-rc.5. Choose the **packages** directory under your exact runtime version. The original catalog accepts stable releases only. The preview examples use separate sample keys and an exact version pin.

[Download jmax-pkg 0.2.0](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0) alongside the [stable JMax 0.1.33](../install.md). Choose the package archive matching your CPU and operating system. Check its SHA-256 against the release checksums, extract it and put the executable on your PATH. The current installers ship the runtime separately.

| System | Companion archive | Tested runtime |
|---|---|---|
| Apple silicon | [macOS ARM64](https://github.com/openIE-dev/jmax/releases/download/pkg-v0.2.0/jmax-pkg-0.2.0-macos-aarch64.tar.gz) | Native ARM64 |
| Intel macOS | [macOS x86-64](https://github.com/openIE-dev/jmax/releases/download/pkg-v0.2.0/jmax-pkg-0.2.0-macos-x86_64.tar.gz) | x86-64 under Rosetta |
| Linux x86-64 | [Linux x86-64](https://github.com/openIE-dev/jmax/releases/download/pkg-v0.2.0/jmax-pkg-0.2.0-linux-x86_64.tar.gz) | Debian 12 and 13 |
| Linux ARM64 | [Linux ARM64](https://github.com/openIE-dev/jmax/releases/download/pkg-v0.2.0/jmax-pkg-0.2.0-linux-aarch64.tar.gz) | Debian 13 and Ubuntu 24.04 |
| Windows | [Windows x86-64](https://github.com/openIE-dev/jmax/releases/download/pkg-v0.2.0/jmax-pkg-0.2.0-windows-x86_64.zip) | Windows x86-64 |

Both macOS companion executables have Developer ID signatures. Notarization is unverified. The Windows companion is unsigned. On ARM64 Linux, JMax 0.1.16 requires glibc 2.39. A restore on Debian 12 ARM64 stops before creating the project.

The companion supports [custom types, method dispatch and execution profiling](./composition.md).

## Reproduce the 304 W example

Open the archive's packages directory, or use [the example in the repository](https://github.com/openIE-dev/jmax/tree/main/examples/packages). Select only a trusted local JMax executable. PowerShell users can set `$engine = (Get-Command jmax.exe).Source`.

```sh
engine="$(command -v jmax)"
jmax-pkg lock canopy catalog/registry catalog/trust.json "$engine"
jmax-pkg run canopy catalog/trust.json "$engine"
digest=$(jmax-pkg bundle canopy catalog/trust.json "$engine" canopy.jmb)
jmax-pkg restore canopy.jmb "$digest" catalog/trust.json "$engine" copy
jmax-pkg run copy catalog/trust.json "$engine"
```

Both runs return 304 W for the simulated panel. The resolver finds a compatible inverter, panel and shared power library. The lock records exact versions, dependencies, public keys, target requirements, content hashes and the executable digest. A host with different binaries must resolve a new lock. A restored study needs no package registry.

## Trust and rollback

Use the [publisher guide and replay tests](https://github.com/openIE-dev/jmax/tree/main/examples/packages#publish-and-update) to create a key, publish a JMax source library and authorize its name. Each run checks the locally provided policy and the signed artifacts. Deliver policy updates independently of project bundles. Keep offline machines current with revocations. Only run trusted code.

An update keeps one previous lock. If a release is withdrawn, run `jmax-pkg rollback canopy catalog/trust.json "$engine"`. Rollback revalidates the previous graph before activating it. The checks cover source extensions in local registries. Native plugin loading and language-level module dispatch remain separate work.
