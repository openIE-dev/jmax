# When does the controller switch?

Open [JMax Studio](https://charlot-lang.dev/studio/) → **Block model** → **Open** and choose a model below. Export the uniform samples with **CSV**. Select **Events** and download **Events CSV** to see what happened between samples. The event file records the block, transition, old and new output and both post-event scopes. Times are in seconds.

## Charge regulator

[Model](hybrid.jmdg) · [Samples](hybrid.csv) · [Switches](hybrid-events.csv)

The load and its correction are simultaneous. Solving `P = 3 − P/2` gives 2 W of load and 1 W of correction (b8). The store (b7) starts at 0.5 J. The charger supplies 5 W until the store reaches 3 J, then cuts out until 1 J. The slopes are +3 and −2 J/s. Expect the first cut at 5/6 s, then another every 5/3 s. The final energy at 8 s is 2 J.

Change **Steps** from 160 to 1. The samples collapse to the endpoints, but the event list should retain all ten transitions including startup. Try changing the Correction gain to −1. The singular loop should identify b2 and b3 and prevent stale exports. Undo to restore the trace. The fixed-step solver can miss a grazing contact or two crossings with the same endpoint sign. Test convergence before relying on a new model.

## Two clock loop

[Model](sampled.jmdg) · [Samples](sampled.csv) · [Events](sampled-events.csv)

The command rises to 3 V at 0.37 s. A hold samples it every 0.30 s starting at 0.04 s, so it first sees the change at 0.64 s. The controller updates every 0.20 s starting at zero. Its first response to that change comes at 0.80 s. The plant starts at 2 V (b7). Between ticks its slope (b8) stays at the last sampled value of `0.8 × (held command − voltage)` in V/s.

## Check the files

Use Python 3 with the standard library. The checker derives both solutions using rational arithmetic and checks every value, event ID and transition with absolute tolerance 1e−10 for numeric fields.

```sh
python3 check.py hybrid hybrid.csv hybrid-events.csv
python3 check.py sampled sampled.csv sampled-events.csv
```

To replay against production from a temporary copy of this directory with Node installed, run the following commands. The script opens both models at two screen widths, checks saved graphs and compares both downloads byte for byte.

```sh
npm install --no-save playwright@1.65.2
npx playwright install chromium
node replay.mjs
```

### Independent Simulink comparison

[simulink_reference.m](simulink_reference.m) is the tested R2026b collector for a licensed MATLAB and Simulink session. It builds a temporary model using [Step](https://www.mathworks.com/help/simulink/slref/step.html), two [Zero-Order Hold](https://www.mathworks.com/help/simulink/slref/zeroorderhold.html) blocks and [To Workspace](https://www.mathworks.com/help/simulink/slref/toworkspace.html) logs. Run `simulink_reference('simulink.csv')` in MATLAB from this directory, then use the following command.

```sh
python3 check.py sampled sampled.csv sampled-events.csv --simulink simulink.csv
```

Retain the original 241-point CSV, version sidecar, collector revision and console output. The checker requires a finite 10 ms grid and compares both scopes at every JMax sample and event time to absolute tolerance 1e−8. [The independent run](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15/studies) matched all 241 grid points and 22 event values within 4.22e−15.
