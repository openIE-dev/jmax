# Signal, power and delivery reproduction

This is the preparation for the W03 engineering trial. The reference ran on two platforms. No independent engineer has completed the trial. W03 earns zero credit until a person rebuilds the design from scratch, compares it with the reference and explains the result.

## Observer instructions

1. Give an engineer only [TASK.md](TASK.md), JMax and access to the documentation. Start with a blank notebook. Keep the worked solution and checker separate until the first submission is saved.
2. Record the JMax executable hash, version, operating system, start and finish, outside help and failure points. Preserve the first notebook separately from any corrections. Use a participant code and obtain permission before sharing any record.
3. Review the submitted source before executing it. Run the command below with a trusted notebook. Replace reference.jmnb with the path of the saved submission. Save the command output or the failure and elapsed time.
4. Review the calculations. Check that the waveform is sampled and transformed, that load power is computed in two ways, and that failures still consume energy. Hardcoded answers fail review even if the numbers match. Record the engineer's explanation and how they resolved discrepancies. Repeat from a fresh session.

    python3 -B review.py /path/to/jmax reference.jmnb

The checker requires Python 3.10 or later. It uses a direct complex sum for the two frequency bins and the time-average identity for orthogonal tones. It enumerates all possible outcomes of the open window with rational weights. Every blocked window consumes all allowed attempts. It checks eleven values with absolute tolerance 1e-10 and relative tolerance 1e-9. Those tolerances apply to computation only.

## Reference findings

The peaks are 0.4 and 0.2 V. Their combined average power into the test load is 2 mW. This is a separate measurement boundary from the terminal supply.

| Attempt limit | Delivery | Expected attempts | Supply J per offer | Supply J per delivery |
|---|---:|---:|---:|---:|
| One | 76% | 1 | 0.1400 | 0.184211 |
| Three | 94.24% | 1.328 | 0.1728 | 0.183362 |

The three-attempt design clears 93% in the model. It spends more per offered report and slightly less per delivery. Retries cannot overcome the assumed 5% persistent blockage. Lost acknowledgements could cause redundant attempts after successful receipt, so a real study needs distinct receipt and confirmation records. No hardware or operator results are implied.
