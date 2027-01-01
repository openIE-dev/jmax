# Work limits for dense matrices in JMax rc.20

[Download the signed Linux preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.20) · [Reproduce the measurements](../../../examples/conformance/paired-rc19/README.md)

Two independent Linux x86-64 builds produced SHA-256 `a2e746e77ebeaacc481c2dcda7447d64e6fce731824ca942173f49000de84160`. The [workspace suite](workspace20.log) passed 3,162 tests with two ignored. The other machine passed [73 linear algebra tests](linalg.log). Stable 0.1.33 and earlier previews stay in their own folders.

## What changes for a script

A 49 × 50 times 50 × 49 product inside a trace used to require 3,688 units. The new minimum is 123,738. The additional 120,050 units account for the product before dispatch to the external library. The 48 × 48 control kept its existing small-loop charge. The [eight cases](dense.json) also include LU solve, inverse, Cholesky, eigenvalues, QR and SVD. Each returned the same output as rc.19, refused a limit one unit below the new minimum without an answer and recovered at the minimum. The two machines returned identical records.

The [124 JSON cases](json-limits.json) combine five budgets in batch and streaming modes. Both machines agreed on the limits, response hashes and 1,240 single-budget refusals. The [frame controls](boundaries20.log) include empty final delimiters, LF and CRLF. The [signed package](installer20.log) passed 100 command entries, 200 refusals, restoration to 0.1.33 and reinstallation. Two synthetic projects with the same filename passed [24 denied requests and 24 replays](projects.json).

## Scope

These are CLI admission costs. They do not establish deterministic limits for all implicit work, all external memory, browser evaluation or every embedding. The [symbolic](pulse58.json) and [RF](rf58.json) controls use existing test inputs. They cannot replace a licensed system comparison or calibrated measurements. See [test output](controls.log). The preview leaves operating system scheduling at its default and makes no latency guarantee.
