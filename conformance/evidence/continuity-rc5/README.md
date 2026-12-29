# Project compatibility and offline execution · 2026-12-29

[Run the examples](https://openie-dev.github.io/jmax/reference/projects.html) · [Release](https://github.com/openIE-dev/jmax/releases/tag/projects-0.1.34-rc.5) · [Test code](../../../examples/conformance/continuity-rc5/) · [Signed evidence](manifest.json)

| Check | Linux x86-64 | Apple silicon |
|---|---|---|
| CLI usage, long options and MCP input schemas | [Difference](linux/api.json) | [Difference](mac/api.json) |
| One granted tool at a time | [92 sessions](linux/permissions.json) | [92 sessions](mac/permissions.json) |
| Guide outputs | [Replay](linux/guides.json) | [Replay](mac/guides.json) |
| SDK 0.1.0 | [C, Rust and Python](linux/sdk.txt) | [C, Rust and Python](mac/sdk.txt) |
| Both signed catalog pairs | [Projects](linux/projects.txt) | [Projects](mac/projects.txt) |
| Seven indexed CLI examples and twelve numerical cases | [Stable](linux/0.1.33.json) · [Preview](linux/0.1.34-rc.5.json) | [Stable](mac/0.1.33.json) · [Preview](mac/0.1.34-rc.5.json) |
| Resource limits and isolated execution | [Container](linux/offline.txt) | Native controls only |

Both platforms built projects.zip twice with the same SHA-256. Each used jmax-pkg 0.2.0 to resolve, authenticate, bundle and restore a simulated 304 W project. The original manifests exclude prereleases. The second pair of catalogs uses distinct demonstration publishers and pins compatible sources to 0.1.34-rc.5. The deliberate incompatible-runtime control remains in place. The original catalogs were preserved.

All 99 command usage lines and all 92 MCP input schemas were retained between 0.1.33 and rc.5. The mcp command adds four long options. File access now requires grants. These checks compare the published interface, not numerical or binary compatibility. For each of 92 individually granted tools on rc.5, the other 91 calls returned a denial, two synthetic private arguments were withheld, and the session responded to a ping. The matrix tests authorization before dispatch. It does not execute every tool with every data format.

The project guides passed from fresh extracted directories on both hosts. Linux repeated the instructions in an unprivileged network-disabled container with a read-only root. The separate offline launcher bounds a single trusted project's execution or an eval-only batch. Full limits on every command, browser persistence review, other installers and clean replays of every published workflow remain open.

The stable plot command treated the two vectors as one series. The example now supplies nine amplitudes against sample index. Each release produced nine points in the correct order with coordinates checked against a linear transform. The preview also preserved the title and both axis captions.

## Numerical references

Apple silicon ran Julia 1.13.5 with the local PowerDual and GridBalance packages, matching all six values and sensitivities on both [stable](mac/0.1.33/summary.csv) and [preview](mac/0.1.34-rc.5/summary.csv). Each CSV alongside the summary contains the cold evaluation and 31 warm evaluations. These timings describe this run only.

Linux checked each runtime with [mpmath](linux/0.1.34-rc.5-boundaries.txt) at 80 decimal digits, covering 69 comparisons and 45 intended rejections. [NumPy](linux/0.1.34-rc.5-modem.txt) checked the modem and [SciPy](linux/0.1.34-rc.5-signal-processing.txt) checked filter and sampling results, both in fresh and incremental modes. Full commercial reference comparisons and participant sessions remain independent requirements.
