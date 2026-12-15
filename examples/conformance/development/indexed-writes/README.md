# Assignment checks in 0.1.19

In this directory, run `python3 verify_writes.py "$(command -v jmax)"`. Each invalid assignment inside a function must report an error and produce no value. The checks exercise an element, a compound update, a slice and a field. Ordinary scalar assignment must still return 9 in a script and in both notebook modes. A successful check confirms error reporting. Indexed mutation, views and aliasing remain open.

## Indexed assignment in 0.1.18

Avoid indexed writes inside functions. The compiler can silently discard the update. Rerun affected calculations using an explicit replacement value. The original result is unreliable.

With the Linux x86-64 release, run `jmax run function.jm`. The function asks for the first element after assigning 9. It returns 1 and exits successfully. See [the captured output](write-function.log). At the top level and in loops the other three programs fail explicitly.

The [Julia reference](reference.jl) illustrates the expected behavior of copies, shared views, repeated indices, overlapping reads and writes, and a write to a later element during iteration. Run `julia --startup-file=no reference.jl` with Julia 1.11.9. The [record](mutation.log) also contains the corresponding JMax rejection diagnostics. The JMax examples use zero-based indices. These cases identify gaps for B05 and earn no credit.
