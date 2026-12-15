# Restore a solar study offline

[Get jmax-pkg 0.2.0](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0) for your operating system and architecture. Verify the published SHA-256, extract the archive, and install the companion on your PATH alongside [JMax 0.1.16](https://github.com/openIE-dev/jmax/releases/tag/v0.1.16). You can also use their absolute paths. Run these commands from this directory.

## Resolve and run

```sh
engine="$(command -v jmax)"
jmax-pkg lock canopy catalog/registry catalog/trust.json "$engine"
jmax-pkg verify canopy catalog/trust.json "$engine"
jmax-pkg run canopy catalog/trust.json "$engine"
```

PowerShell users can set `$engine = (Get-Command jmax.exe).Source` and run the same three commands. The expected answer is **304 W**. The simulated panel receives 800 W/m² on 2 m², converts 20% to direct current, and the inverter retains 95% of that power.

| Source | Resolved | Reason |
|---|---|---|
| panel | 1.0.0 | 1.1.0 requires power 2, which conflicts with the inverter |
| inverter | 1.1.0 | 1.2.0 targets a different platform and 1.3.0 requires a newer runtime |
| power | 1.1.0 | Highest common version satisfying both dependency constraints |

`JMax.lock` pins the runtime executable by SHA-256, the OS and CPU architecture, the project inputs and each signed package. Keep the lock with the project. The local `.jmax` directory holds content-addressed copies. A run rereads the trust policy and verifies the entire graph without using the registry. After editing the project, resolve again. Running with a different engine build or platform requires a new lock.

## Move the project

```sh
digest=$(jmax-pkg bundle canopy catalog/trust.json "$engine" canopy.jmb)
printf '%s\n' "$digest"
jmax-pkg restore canopy.jmb "$digest" catalog/trust.json "$engine" restored
jmax-pkg run restored catalog/trust.json "$engine"
```

On PowerShell, assign `$digest = jmax-pkg bundle canopy catalog/trust.json "$engine" canopy.jmb`. Both the bundle file and restoration directory must be new. Transfer the bundle, the matching executables and the current trust policy to the offline system. Authenticate the digest and policy separately. The bundle includes project source and selected packages. The recipient supplies the policy and binaries. Never use a policy supplied by an unknown publisher to authenticate that publisher.

## Publish and update

Each directory under [sources](sources/) has a `JMax.json` manifest and a UTF-8 `lib.jm`. Export functions or structs named `package__name`. The exported name begins with a letter and allows ASCII letters, digits and single underscores. Distinct typed methods may share a function name. Projects use a single `main` function in `main.jm`. The resolver assembles functions in dependency order into a temporary JMax program. This release supports JMax source extensions with one version per name. Native libraries, install scripts, network registries, general module imports and arbitrary project assets are outside the format.

```sh
jmax-pkg keygen /private/path/seed publisher.hex
jmax-pkg publish sources/panel-1.0.0 /private/path/seed my-registry
```

Keep the seed outside the registry and source tree, with owner-only permissions. On Windows, use a private directory with a restricted ACL. Approve the public key for specific package names in a separate policy following [the example](catalog/trust.json). Publish dependencies too. A version cannot overwrite a file already in the registry. Add a new version to update.

- Run `lock` again to select compatible versions. Resolution searches package names in lexical order and versions in descending SemVer order, backtracking on conflicts. Failed resolution preserves the old lock.
- To withdraw a release, add its exact `name@version` to `revoked_packages`. To withdraw a publisher, add its lowercase public key to `revoked_keys`. Distribute the revised policy to every machine, including offline ones. No background service refreshes it.
- Run `jmax-pkg rollback canopy catalog/trust.json "$engine"` to reactivate the previous lock if the project and runtime still match and all prior dependencies remain trusted. Only one previous lock is kept. Rollback does not undo source edits.

The included catalog uses a disposable example signing key. Its public key is scoped to this example. Signing authenticates the package contents. Run only code you have reviewed in a suitable environment. The tool has no execution sandbox. Projects and policy files must be protected from untrusted local writers.

## Independent checks

```sh
python3 verify_catalog.py
python3 check.py "$(command -v jmax-pkg)" "$engine" export
bash offline.sh "$(command -v jmax-pkg)" "$engine" catalog/trust.json export
```

The first command uses OpenSSL 3 to check every source and signature and reject altered messages. The second creates a temporary registry, exercises conflicts, revocation, tampering and rollback, then bundles the fixed example into a new export directory. The third is Linux-only and requires Docker with local Debian bookworm and trixie images plus Ubuntu 24.04 on ARM64. It starts clean containers with networking disabled. The released ARM64 runtime needs glibc 2.39, so Debian 12 ARM64 must fail before writing the destination.
