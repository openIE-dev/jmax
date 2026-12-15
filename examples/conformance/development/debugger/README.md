# Trace a radio power budget in JMax Studio

[Open the example](https://charlot-lang.dev/studio/?example=debug) and choose **Debug**. The example is also in [reserve.jm](reserve.jm). This is a synthetic load with 36 joules available for a 30-second window. At 0.8 W the radio leaves 12 J. At 1.3 W the window costs 39 J and exceeds the budget by 3 J.

1. Select line **4** and set its condition to `watts > 1.0` under **Breakpoints**. Add the watch `watts * seconds`.
2. Choose **Continue**. Step 13 of 17 is the second call. The watch reads 39. Select `reserve` in **Call stack** to inspect the 36 J input, then `script` for the first result. Return to `consume`.
3. Use **Into** to see `used`, **Out** to reach the caller, and **Over** to inspect `remaining`. **Back** and **Restart** move within the same recording. **Continue** reaches `[12,-3]`.
4. Restart and step to line 13. Choose **Edit line** and replace the selection with `let duration = 0.0`. Debug again and continue. The assertion at line 3 fails. Inspect the callers, then restart and step to line 13. Restore `let duration = 30.0` and record again. Verify the conditional stop and both results.

F8 continues, F10 steps over, F11 steps into and Shift+F11 steps out when the browser forwards those keys. Values precede each recorded statement. Conditions and watches use the selected data, finite arithmetic, comparisons, `and`, `or`, `not`, fields and zero-based indexing. Both boolean operands are evaluated. Function calls, assignment and arbitrary JavaScript are unavailable. Invalid conditions stop with a diagnostic. Breakpoints follow line numbers during the session. Check them after inserting lines.

## What gets recorded

Studio runs the selected script twice in an isolated browser worker. Rust compares a fresh evaluation with the instrumented result or error and rejects differences. The controls navigate a completed trace. They cannot suspend a running device, change a local or undo external effects. Use deterministic, self-contained scripts. Only executed lines in the trace are available for new breakpoints. A failed run retains existing breakpoints on later lines for the next recording.

The debugger accepts one file up to 64 KiB, with up to 128 visible names per checkpoint. It stops recording after 2,048 checkpoints or about 2 MB of snapshots. The worker times out after 15 seconds. Large data is summarized. Only the captured prefix of an array, up to 32 elements, is indexable. Record previews include up to 24 fields. Large integers outside JavaScript's safe range are displayed as text. The result can be available even when the trace is partial. The last recorded line may precede the failing expression.

## Reproduce the browser check

Use Node with Chromium and Playwright 1.65.2 in a scratch directory containing `run.mjs` and `debug.mjs`.

```sh
npm install --no-save playwright@1.65.2
npx playwright install chromium
node run.mjs
```

Set `BASE_URL` to test another deployment. The [test](debug.mjs) opens clean contexts at widths of 390 and 1,350 pixels, checks the frames, moves across calls, rejects invalid expressions and edits the duration twice. Compare `debug-390.json` and `debug-1350.json` to the [published results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/studio-debugger-0.1.0). Screenshots are saved alongside the JSON.
