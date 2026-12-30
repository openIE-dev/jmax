# Versioned acceptance matrix · 0.1.34-rc.5 and 0.1.33

[Download offline installers and rollback files](https://github.com/openIE-dev/jmax/releases/tag/recovery-0.1.34-rc.5) · [Changelog](../../../CHANGELOG.md) · [Build recipe](../../../examples/conformance/delivery-rc5/) · [Checksums](SHA256SUMS) · [Signature](SHA256SUMS.sig)

## Release checks on 30 December 2026

Both builders generated both installer archives from four pinned release files. The Linux and Apple silicon builds matched byte for byte. The detached SSH signature authenticates their hashes. Fresh downloads passed verification with the previously published key, installation, status checks and rollback. Each native run also rejected damaged inputs, checked recovery after an altered installation and evaluated the nine-step radio notebook.

| Version pair | Installer rebuilt | Download and restore | CLI comparison | MCP permissions |
| --- | --- | --- | --- | --- |
| Linux x86-64 · 0.1.33 ↔ 0.1.34-rc.5 | [Pass](delivery37f.log) | [Pass](download-f.log) | [99 commands](../continuity-rc5/linux/api.json) | [92 schemas](../continuity-rc5/linux/permissions.json) |
| Apple silicon · 0.1.33 ↔ 0.1.34-rc.5 | [Pass](delivery37m.log) | [Pass](download-m.log) | [99 commands](../continuity-rc5/mac/api.json) | [92 schemas](../continuity-rc5/mac/permissions.json) |

The comparison checks command usage and long options plus MCP input schemas. Four new MCP flags grant specific access. All 8,372 disallowed tool pairs were denied per platform. API evidence here does not establish downstream Rust ABI or numerical parity. See [native build evidence](../notebook-rc5/) for executable reconstruction and source licensing.

V05 covers publication for both shipped CPU preview targets. This release does not establish Apple notarization, Intel Mac support, a signed Windows installer or a repeatable private signing ceremony. Those distribution and platform checks remain separate. Stable users remain on 0.1.33.

## Independent replay and remaining work

A second Linux host ran the [isolated replay](../browser-rc5/README.md) with [matching results](independent.log) after excluding the unittest duration. It rebuilt the web client from the same commit and completed the [Chromium checks](chromium.log) including offline recovery, keyboard controls and chart exports. It also repeated [69 high-precision comparisons and 45 invalid inputs](boundaries.log), ran [seven book examples in the browser engine](workflows.log) and collected a [fresh native timing and CPU package sample](frame37.json). Package energy includes other activity. [Historical performance checks](gate37.json) and [rejection tests](challenge37.json) address the published performance dataset. They do not certify performance of the preview on every platform.

The [workflow inventory](catalog.csv) identifies 433 fenced blocks. A row marked for review may be output, a fixture, an archived version or a task requiring a distinct environment. See the [replay scripts](../../../examples/conformance/workflows-rc5/). W05 and X03 still require broader coverage. No human observation or calibrated physical measurement is inferred from automated controls.
