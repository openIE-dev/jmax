# JMax evaluation limits and recovery

The Linux x86-64 and Apple silicon research builds from `9c31fa481`
share an evaluation kernel with Studio. Check the native executable,
WebAssembly and binding hashes in the two `*-limits.json` reports.
The version string remains 0.1.33. The original installers predate this work.

Run `python3 limits.py /path/to/jmax /path/to/kernel.mjs /path/to/jmax_wasm_bg.wasm`
with Python 3.10+ and Node 22+. The binding file is the browser JavaScript
module saved with an `.mjs` extension. Use `python3 check.py /path/to/jmax`
to check the separate MCP transport limits.

The eight common cases exercise negative, fractional and oversized window
lengths, matrix output and operation budgets, result size, delimiter nesting
and long expressions. The CLI runs a new process after each rejection.
The MCP test keeps one server open. The WebAssembly test keeps the same
workspace and checks that the earlier binding still evaluates to 42 and
is reused after every rejection. It also checks source and token limits.
The file probes split a UTF-8 character at the byte boundary.

| Checked path | Limit |
|---|---|
| Program input and parsing | 1,500,000 UTF-8 bytes, 200,000 lexer tokens including layout and end markers |
| Syntax preflight | 32 nested delimiter or indentation levels, 64 counted operators and postfix openings per expression path |
| Hann, Blackman and Hamming | Integer length 1 through 1,000,000. A single sample equals one. |
| Dense product | At most one million output entries. Charged kernels share two million steps per evaluation. |
| Ordinary numerical output | 262,144 leaves. Workspace output includes returned bindings and the result. |
| Strict graph output | 1,500,000 bytes of string and key content, 64 levels, two million plot data leaves including the final figure copy |

This is partial evidence for U02 with zero completion credit. It does
not bound all intermediate allocations, all recursive paths, serialized
response bytes across all commands, all session inputs or all MCP tools.
Continue to isolate untrusted execution. Additional evidence includes
the ten-message transport replay and the 115 fixed numerical examples
plus the receiver study on each new binary and the WebAssembly module.
