# JMax Notebook rc.2 release review and recovery

[Studio](https://charlot-lang.dev/studio/) · [Tracker](https://openie-dev.github.io/jmax/reference/dashboard.html) · [Reproduce the calculations](../../../examples/conformance/recovery-rc2/)

On 29 December 2026 the review covered the two native binaries, clean rebuilds and the live Studio and notebook kernel. The signed [manifest](manifest.json) links these results to the [earlier build provenance](../notebook-rc2/manifest.json). The source review and release decision below have different consequences.

## U04 · Dependency and build review

| Check | Result |
|---|---|
| Locked inventory | 423 components, including 382 registry packages with checksums and 41 local packages. The complete internal CycloneDX inventory matched the signed digest. |
| Remediation | The seven original matches no longer appear. The audit found zero known vulnerabilities in that lock at the recorded database revision. [Review](review.json) |
| Maintenance | Track chrono and paste through their upstream dependencies. The warnings remain visible. |
| Licensing | Hold native redistribution for rights review. Thirty local crates lack a declaration and eleven have an unrecognized BSL-1.1 value. No license metadata was rewritten. |
| Clean builds | Empty release targets, frozen Cargo resolution and cached sources. Rust 1.100.0 passed 248 tests each on [Apple silicon](mac.log) and [Linux x86-64](linux.log). Path-dependent binary hashes differ from the first build. |
| Provenance | The prior signature, nine material hashes and 20 replay hashes passed verification. A second signed record binds this review to both fresh executables. |

U04 requires an executed review, inventory, provenance, clean builds and remediation checks. It confers no license, distribution authorization, platform signature or notarization. Stable installers remain unchanged. The signing key is a local build-evidence key. Verify its fingerprint separately before relying on a downloaded checkout.

## X04 · Correctness and rollback

The five historical incidents in the [blueprint](../../../docs/src/reference/blueprint.md) cover clamping, discarded assertions, indexed assignment inside functions, rank and related decompositions, and loop state. All 14 checks passed on the [released Mac](mac-released.json), [clean Mac](mac-clean.json), [released Linux](linux-released.json), [clean Linux](linux-clean.json) and [production browser kernel](browser.json). An error case must stop. A later calculation must still work.

The [Studio record](studio.json) captures two isolated failures in fresh profiles against the candidate and the public service. With normal network access disabled in the test browser, the installed application recovered a previously deployed Studio shell after a local asset was deleted and again after its primary WebAssembly bytes were replaced. Both cases preserved the edited project and calculated 63. An online repair restored the primary build, which then ran offline. Removing saved files kept the project. The recovery scope here is the installed production application. No shared origin was switched, and no wider cloud outage was simulated.

## Additional checks with no extra credit

- The [offline Linux launcher](../../../examples/conformance/offline-linux/) passed four checks twice. [Raw results](offline.log). U02 and U03 still need wider execution coverage.
- The [guide replay](guides.json) covers 141 commands per clean build, 124 selected numerical cases, six figure panels at two widths and the interface inventory. Across 99 CLI commands only MCP help and grants changed. The 92 tool schemas match the earlier inventory. This does not exhaust every published workflow.
- V05 and X03 still require reproducible distribution and broader independent verification. X05 requires all earlier checks.

To check these records from the repository root, run `python3 -B conformance/track.py --check` with OpenSSH supporting ssh-keygen -Y. The verifier checks the pinned manifest, signature, source and result hashes and numerical controls. To rerun the live browser calculation use the [driver](../../../examples/conformance/recovery-rc2/replay.mjs).
