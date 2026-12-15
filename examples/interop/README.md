# JMax native SDK 0.1.0

Use the JMax tensor, frame and learning kernels inside an existing program. This SDK runs in process. You can train a model, work with nullable data and export predictions without installing the command-line runtime.

## Install and try it

1. Choose your operating system and **process architecture** on the [SDK release](https://github.com/openIE-dev/jmax/releases/tag/sdk-v0.1.0). Compare the downloaded archive's SHA-256 with the entry in SHA256SUMS using `shasum -a 256`, `sha256sum` or `Get-FileHash -Algorithm SHA256`.
2. Extract the archive into a new writable directory. Run the examples from its root. The source examples in Git omit the native library. Use the matching release archive for the complete kit.
3. Start Python 3 and run the example below. Standard Python is sufficient. NumPy is optional.

```python
import sys, json
from pathlib import Path
sys.path.insert(0, "python")
import jmax as jm

columns = json.loads(Path("data/solar.json").read_text(encoding="utf-8"))
with jm.Table(columns) as sites, sites.column("power_W") as power:
    with jm.Array((), [2]) as factor, power * factor as doubled:
        with sites.append("double_W", doubled) as samples:
            with samples.group("站点", "double_W") as summary:
                print(summary.columns()[1]["values"])  # [192.0, 60.0, 6.0]
```

This simulated example doubles the readings and sums them by site. The rows with missing site or power are excluded. An empty label is a real third site. A sum of instantaneous readings is a test statistic, not an energy measurement.

## Fit and reuse a model

Run this in the same Python session. The nine input rows use a different column order. The model matches feature names.

```python
def read(name):
    return json.loads(Path("data", name + ".json").read_text(encoding="utf-8"))

report = jm.learn(read("ridge"))
model = report["model"]
print(jm.learn(dict(op="predict", model=model, **read("batch")))["predictions"][0])
# 35.00304964529791, within floating-point tolerance
```

Replace ridge with logistic or kmeans to run the other two studies. Keep the model JSON with its feature names and preprocessing parameters. See data/ for requests, fitted reports and expected predictions.

## Bindings

| Host | Entry point | Object ownership |
|---|---|---|
| C11 | include/jmax.h and tests/client.c | Release each successful object once with `jm_release`. Use `jm_clone` for another owner. |
| Rust 2024 | rust/ and rust/examples/client.rs | Add a path dependency on jmax-client. Drop releases the token. Use `try_clone()` to share. Errors are owned Result values. |
| Python | python/jmax.py and tests/client.py | Use with blocks or close(). clone() creates a separate owner. Native errors raise JMaxError with a numeric code. |

Keep lib/ alongside the wrappers. For separate installations, point JMAX_LIB_DIR at the Rust link directory and JMAX_LIBRARY at the full Python library path. Set the runtime library search path in your launcher or link with an rpath. Only load trusted native libraries.

### Data contract

- Arrays contain row-major doubles. A scalar has rank zero and one value. Zero axes are preserved. Axis and column indices start at zero. Operations include broadcasting, rank-two matrix products, reshaping, axis permutations, sums and means. Mean over an empty axis is an error. Python from_numpy() and numpy() copy real data.
- Tables use an ordered JSON array of columns. Each column has a unique name, a type of float or text, and an equal-length values array. Use JSON null for missing values. Numeric extraction maps missing values to NaN. Appending converts NaN back to null. A text key and numeric value support sum, mean, count, min, max and median. Groups appear in first-observed order.
- The C API returns a 256-byte reply with a value, a status code and an inline UTF-8 diagnostic. Zero means success. Codes 1 through 8 cover invalid input, closed handle, wrong type, shape, short buffer, resource limit, model failure and internal failure. Query a copy size with a null pointer and zero capacity, then supply that many elements. JSON uses bytes without a trailing NUL. A short buffer stays unchanged. Callers provide valid aligned memory for the duration of each call.
- Handles are opaque, process-local and immutable. A call already holding a reference may finish after another thread releases the token. Never serialize a token. Exchange data using owned buffers or JSON. Exported data survives object release.
- ABI 1 limits arrays to 16 axes and 4,194,304 elements, counting zero extents as one for the size limit. Matrix products allow up to 134,217,728 multiply-adds. JSON input is capped at 16 MiB. The store allows 8,192 tokens and a 256 MiB accounting budget, including charges for clones. Temporary allocations can increase process memory beyond this amount.

## Replay the handoff

Use a fresh extraction. The checks create files including client, c.bin, rust.bin and python.json in the working directory. Install a C11 compiler, Rust with edition 2024 support and Python 3. Run `bash tests/run.sh` on Linux or macOS. On Windows use `tests\run.cmd` in an x64 Visual Studio developer prompt. The Mac script uses the system Python and requires the matching Rust target. For the optional NumPy check run `python3 tests/numpy_check.py`.

C multiplies two matrices and exports a nullable table. Rust broadcasts a vector, sums columns, groups the readings and exports the expanded table. Python checks both outputs, replays three learning jobs and hands grouped data back to C. Each process checks that all tokens have been released. The binary intermediates are little-endian doubles for the listed targets.

Linux builds target glibc. Mac libraries are Developer ID signed. Notarization is unverified and the Intel Mac checks use Rosetta. The Windows x86-64 archive includes an MSVC import library and an unsigned DLL. Follow your platform's normal approval process. The SDK is distributed separately from JMax 0.1.16.
