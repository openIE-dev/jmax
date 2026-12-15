# Native JMax MCP transport replay

The research CLI built from `2ce6dafa2960ea8dfefb5140c866b0aab3c4ff9a`
adds limits to the standard-input server. Identify the binary by its SHA-256
in [Linux x86-64](linux-x86_64.json) or [Apple silicon](macos-arm64.json).
It still reports version 0.1.33. The original installers predate these limits.

| Boundary | Behavior |
|---|---|
| 1 MiB request, excluding LF | Larger records are drained to the next LF. The server returns error −32001 with a null ID. |
| Malformed JSON or UTF-8 | Error −32700 with a null ID. The next request can still run. |
| 2 MiB each for child stdout and stderr | Stop the direct tool process and report a tool error. Discard partial results. |
| 120 seconds per direct tool process | Stop and reap the child on timeout. |
| 8 MiB encoded response, excluding LF | Return error −32002 with the request ID. |
| Notification without an ID | Produce no response and launch no tool. |

Use Python 3.10+ and a trusted research binary. The test uses a temporary
working directory. It sends ten records on one connection, including an
exact-limit ping, an oversized line with a valid JSON suffix, malformed
UTF-8 and an invalid calculation. It checks seven replies, a subsequent
polynomial result of 117, all 92 tool names by unique count and a final
ping without a trailing newline.

```sh
python3 -B check.py /path/to/jmax
```

The Rust test suite exercises the encoded response limit, independent
stdout and stderr overflows, and a child fixture with a short test
deadline. Those process-level checks are separate from this transcript.
The new binaries also replay [the numerical study](../science-v1/) on
[Linux](linux-x86_64-science.json) and [macOS](macos-arm64-science.json).

These limits apply to the transport and its immediate child. They do not
bound descendants, heap allocations or recursion inside every tool.
The server inherits the launching user's filesystem permissions. Use
a dedicated working environment for trusted requests. U02 and U03
remain open.
