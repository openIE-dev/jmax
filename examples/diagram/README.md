# Simulate a typed signal diagram

In [Studio](https://charlot-lang.dev/studio/), choose **Block model** in Explorer. On narrow screens tap **Files** first. Select **Open** in the model window and choose a downloaded `.jmdg` file. Press **Fit** to see the full graph. Run the unedited model and download **CSV**. Each output column uses the block ID on its scope and the unit shown there.

| File | Experiment | Expected result | Compare the CSV |
|---|---|---|---|
| [solar.jmdg](./solar.jmdg) | 120 W panel switches on at 10 s with 82% converter efficiency | Battery starts at 0.1 Wh and ends at 1.46667 Wh after 60 s. Power steps from zero to 98.4 W. | `python3 check.py solar scopes.csv` |
| [loop.jmdg](./loop.jmdg) | Negative feedback brings 2 V toward a 3 V setpoint | The voltage is 3 − exp(−0.8 t) at time t in seconds. | `python3 check.py loop scopes.csv` |
| [custom.jmdg](./custom.jmdg) | A 500 mW source charges a store through a gain of 0.8 | 2 J grows to 6 J after 10 s. The meter displays 1.66667 mWh. | `python3 check.py custom scopes.csv` |

## Rebuild the charge monitor

1. Choose **New → Blank model**. Set the stop time to 10 seconds and the step count to 80.
2. Add Source, Gain, Integrator and Scope in that order. Set their units to mW, W, J and mWh. Use 500 for the source, 0.8 for the gain and 2 for the integrator's initial state. Leave the multiplier unit at 1.
3. Connect each right-hand output to the next left-hand input by selecting both ports. Alternatively choose an upstream block in the input menu. A second selection for an occupied input replaces its wire. Choose Disconnected to remove it.
4. Run the graph. Change the scope unit to V and run again to locate the unit mismatch. Restore mWh. Drag the scope below the integrator or edit its X and Y position. Arrow keys move a focused block by ten pixels. Shift reduces that to one pixel.
5. Save the model, start a blank diagram and reopen the saved file. Compare the layout, downloaded CSV and the independent Python check above.

The browser saves the active diagram locally. Save downloads a separate diagram file, including drafts with missing inputs. The main Studio project download covers scripts. The model format, integration rules and limits are in the [handbook](https://openie-dev.github.io/jmax/reference/parity.html#simulate-a-block-model).

## Replay through the public editor

The three CSV files here are reference outputs from the Rust WebAssembly module. To repeat the public browser comparison in a temporary copy of this folder, install Playwright and run the commands below. The script opens the public editor at 390 and 1350 pixels, imports the three models, saves each one again, checks equality of the parsed files and compares every CSV byte. It writes six CSVs with width suffixes. The Python checker uses the analytic solution independently of the reference CSVs.

```sh
npm install --no-save playwright@1.65.2
npx playwright install chromium
node replay.mjs
for name in solar loop custom
do
  python3 check.py "$name" "$name-390.csv"
  python3 check.py "$name" "$name-1350.csv"
done
```
