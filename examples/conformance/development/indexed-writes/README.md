> **Historical reproduction for 0.1.18 and 0.1.19.** JMax 0.1.20 supports indexed assignment, including the original function below. Use the [current study](../../../arrays/) to verify the corrected outputs. The verifier in this directory deliberately requires 0.1.19.

# Assignment checks in 0.1.19

In this directory, run `python3 verify_writes.py "$(command -v jmax)"`. Each invalid assignment inside a function must report an error and produce no value. The checks exercise an element, a compound update, a slice and a field. Ordinary scalar assignment must still return 9 in a script and in both notebook modes. A successful check confirms error reporting. At 0.1.19, indexed mutation, views and aliasing remained open.

## Indexed assignment in 0.1.18

Avoid indexed writes inside functions. The compiler can silently discard the update. Rerun affected calculations using an explicit replacement value. The original result is unreliable.

With the Linux x86-64 release, run `jmax run function.jm`. The function asks for the first element after assigning 9. It returns 1 and exits successfully. See [the captured output](write-function.log). At the top level and in loops the other three programs fail explicitly.

The [Julia reference](reference.jl) illustrates the expected behavior of copies, shared views, repeated indices, overlapping reads and writes, and a write to a later element during iteration. Run `julia --startup-file=no reference.jl` with Julia 1.11.9. The [record](mutation.log) also contains the corresponding JMax rejection diagnostics. The JMax examples use zero-based indices. These cases identify gaps for B05 and earn no credit.

## What an update should do

The [paired runs](paired.log) measure two different choices. Repeat them with `julia --startup-file=no reference.jl` and `octave-cli -qf --no-history reference.m`. Both scripts use one-based indices.

| Case | Julia 1.11.9 | GNU Octave 11.1.0 |
|---|---|---|
| Assign a vector to a second name, then edit it | The original changes. An explicit copy stays independent. | The original stays independent. |
| Edit a section | The explicit view changes its parent. | A separate slice holds its own values. |
| Write 10 and then 20 to the same destination | 20 | 20 |
| Shift an overlapping section one place right | `[20,20,9,7]` | `[20,20,9,7]` |
| Change the next element from 2 to 8 during iteration | The loop sees `[1,8,3]`. | The loop sees `[1,2,3]`. The stored vector ends as `[1,8,3]`. |

For B05, test value copies and explicitly shared views separately. The loop test must compare the sequence visited as well as the final contents. The two references disagree on the visited sequence, so a JMax implementation must document its default and expose the other behavior explicitly.
