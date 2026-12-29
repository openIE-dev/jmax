# Offline study kit · 0.1.34-rc.5

[Download](https://github.com/openIE-dev/jmax/releases/tag/qualification-0.1.34-rc.5) · [Instructions](../../../examples/qualification/README.md) · [Linux results](linux/results.json) · [Apple silicon results](mac/results.json) · [Signed manifest](manifest.json)

On 29 December 2026, Linux x86-64 and Apple silicon each assembled both archives twice from the same inputs. All four copies per target matched. Both platforms verified the release key against the earlier rc.2 signer, checked the downloads' expected digests and executed their own extracted archive. Linux repeated the suite in a read-only Python 3.12 container with networking disabled, an unprivileged UID, two CPUs and 2 GiB of memory. The CLI is the [existing CPU preview](../notebook-rc5/). The included migration companion passed six Rust tests on each platform. An independent Apple silicon host rebuilt both executables with matching digests and passed 506 tests including doctests in the selected Rust packages.

## What the checks establish

* Each report records 14 historical example suites run against rc.5. Only expected version strings were adjusted in temporary copies. The symbolic study replayed 38 derivations, checked 12 unsupported expressions and rejected nine altered records. A licensed Wolfram comparison is still outstanding.
* The Rust translator accepted 11 worked cases and rejected five unsupported cases across Julia, R, MATLAB, Octave and Wolfram syntax. These checks use saved controls. They do not establish full source language compatibility.
* The RF example imports a synthetic Touchstone file through the CLI. A separate notebook and complex calculation check three series resistance settings. Eight tests cover interval boundaries and invalid inputs. MATLAB RF Toolbox and independently calibrated VNA and spectrum comparisons remain open.
* The sampled controller export agrees with the independent [GNU Octave 11.3.0 calculation](octave.txt) at all 241 points between 0 and 2.4 seconds. The largest absolute difference was 4.22 × 10⁻¹⁵. The analytic comparison checks 49 samples and 22 events. The offline replay uses the stored trace. Simulink remains open.
* MCP permission, input size, error recovery and private marker checks passed. Full solver resource limits and browser isolation remain open. Both study controls ran with zero participants. No study credit was awarded.
* The separate legacy renderer passed 47 tests on each platform without the three Rust warnings. The combined histogram, Q–Q and surface SVG had SHA-256 ae10114e1776c6c1c5f7b1f98abd9fc2e6e25640100db34119669bd91a271cbd before and after on both systems. This renderer is outside the CPU preview.

## Reproduce

Follow the [kit guide](https://openie-dev.github.io/jmax/qualification.html) to check the signature and run the downloaded kit. For the optional independent controller replay, run these commands in examples/hybrid with Octave installed.

```sh
octave --quiet reference_octave.m independent.csv
python3 -B check.py sampled sampled.csv sampled-events.csv --grid independent.csv
```

For packaging, use the source at this release tag. Stage the binaries under inputs/linux and inputs/mac with the same names as in bin. Copy inventory.json, origins.json, NOTICES.txt and MIGRATION-NOTICES.txt from a verified archive into inputs. Run `python3 -B examples/qualification/package.py inputs dist` from the repository root. Compare both archives to SHA256SUMS. The signed manifest binds the reports and checksums to this publication. No stable installer was replaced.
