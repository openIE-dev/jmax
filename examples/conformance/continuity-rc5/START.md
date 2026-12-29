# Run a signed JMax project offline

Install [jmax-pkg 0.2.0](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0) and either [stable 0.1.33](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33) or the [0.1.34-rc.5 CPU preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.5). Verify the releases. Use Linux x86-64 with glibc 2.39 or newer, or Apple silicon macOS. The Mac preview has an ad hoc signature without notarization.

From the unzipped jmax-projects folder, set the paths to your two executables. If they are on PATH, these commands select the matching project.

```sh
engine="$(command -v jmax)"
tool="$(command -v jmax-pkg)"
version=$("$engine" --version)
case "$version" in
  "jmax 0.1.33") project=0.1.33 ;;
  "jmax 0.1.34-rc.5") project=0.1.34-rc.5 ;;
  *) echo "Choose a supported runtime" >&2; exit 1 ;;
esac
```

The examples use demonstration keys. Review the sources before running. Each directory trusts only its own sample publisher. Keep those keys separate from your own projects. The prerelease has its own exact version requirement. Avoid moving lockfiles between engines or platforms.

## Restore a solar study

```sh
(
  set -eu
  cd "$project/packages"
  policy=catalog/trust.json
  "$tool" lock canopy catalog/registry "$policy" "$engine"
  "$tool" run canopy "$policy" "$engine"
  digest=$("$tool" bundle canopy "$policy" "$engine" canopy.jmb)
  "$tool" restore canopy.jmb "$digest" "$policy" "$engine" restored
  "$tool" run restored "$policy" "$engine"
)
```

Both runs should give 304 simulated watts. Start from a fresh extraction to repeat the restore. The companion refuses to overwrite a destination.

## Profile a typed calculation

```sh
(
  set -eu
  cd "$project/composition"
  policy=catalog/trust.json
  "$tool" lock plant catalog/registry "$policy" "$engine"
  "$tool" run plant "$policy" "$engine"
  "$tool" source plant "$policy" "$engine" combined.jm
  "$tool" profile plant "$policy" "$engine"
)
```

Check for a sensitivity of 1 watt per unit input. The profile should have a stable result and 31 warm evaluations. Inspect combined.jm for the assembled source. Use Python 3.11+ in a fresh copy of either example to run `python3 check.py "$tool" "$engine" export`. The composition directory also includes `python3 compare.py export measurements` for comparison with a local Julia installation.
