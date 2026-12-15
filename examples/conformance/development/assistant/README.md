# Ask a question about measurements

Open [JMax Studio](https://charlot-lang.dev/studio/), choose **Study assistant** in the Explorer, then **Energy** and **Generate and run**. On mobile, open the project pane first. For your own data, paste the following CSV or open it as `field.csv`.

```csv
solar[mW],duration[s]
2300,5
4750,1
500,2
```

Ask “Compute total energy from solar in J cite field.csv” using the matching dataset name. The result is 17.25 J. Each row holds mean power and the duration it represents. The calculation treats intervals as nonoverlapping. Change the second reading to 5750 mW and run again to obtain 18.25 J. Select **Edit in Studio** to change the code or **Notebook** to download editable cells.

Use **Save receipt** to retain the entire session input, script, notebook, result, cell and dataset hashes, kernel fingerprint and run ID. **Replay receipt** regenerates the plan from numeric inputs in a new worker and compares the complete record, allowing a new run ID. Stored code never executes on import. A checksum is not a signature. Anyone with the software can produce a consistent record for different inputs. Confirm the measurement source independently. Treat the receipt as sensitive when the inputs are private.

## Supported requests

| Question | Needed data | Interpretation |
|---|---|---|
| Compute energy from solar every 30 min in Wh | solar[mW] | One duration per power reading |
| Signal margin above -100 dBm | signal[dBm] | Use an ASCII minus sign in the question. Report minimum, mean and maximum relative to the threshold |
| Delivery rate and energy per delivery | sent[count], delivered[count], energy[mJ] | Pool counts and include energy spent on failures |
| Give me the mean, median and range of voltage in V | voltage[mV] | Unweighted descriptive statistics with conversion |

The deterministic Rust planner supports a limited English vocabulary. It refuses incompatible conversions, unsupported citations and ambiguous column selection. It does not prove a hypothesis, verify a data supplier, read external documents or answer arbitrary scientific questions. The ordinary Studio editor is separate from the constrained assistant.

The worker accepts only a question, dataset label and numeric columns. Its inputs cannot supply executable code, URLs, imports or file handles. The loader and SHA-256 checked WebAssembly engine are fixed local-site assets. Generated scripts use a closed set of expressions. Limits include 128 KiB, 16 columns, 2–512 rows, 60,000 source bytes, six results, 50,000 cumulative evaluated graph nodes and a ten-second wall clock. The parent can terminate the worker. Inputs and measurements are local. Fetching the application and engine still requires the site to be accessible. Browser tests include denied paths, network requests, oversized input, cancellation, timed termination and a successful fresh run.

## Reproduce the frozen revision

In a copy of this folder on a build host with Node 22+, Python 3.11+ and JMax 0.1.33 on PATH, run these commands. The public runtime is pinned independently of future Studio changes. Browser checks use the current site and can drift after new deployments.

```sh
curl -fsSL https://charlot-lang.dev/wasm/jmax_wasm.0632903f7302.js -o kernel.mjs
curl -fsSL https://charlot-lang.dev/wasm/jmax_wasm_bg.29e20bbecd91.wasm -o jmax_wasm_bg.wasm
echo '29e20bbecd91f6ef281df7acd3d65047b389770bab451bc1dcf53540c290ae50  jmax_wasm_bg.wasm' | shasum -a 256 -c -
node check.mjs
python3 verify.py jmax
python3 holdout.py jmax > scored.json
npm install --no-save playwright@1.65.2
npx playwright install chromium
node run.mjs
python3 verify.py jmax study-390.json study-1350.json
```

## Held-out evaluation v1

After freezing Rust revision `53815f96390e7e88734fcf29bad6bce8ca4de086`, we created 12 new question forms with four fresh datasets each, plus eight invalid controls. Each group has 7, 12, 29 and 41 observations. The seed comes from the first 16 hexadecimal characters of the frozen commit. The planner receives questions and columns alone. Python calculates references independently. Each accepted script and every generated notebook must reproduce the reference in the requested units within 1e−10 relative or 1e−12 absolute tolerance. The notebook runs in the released native CLI. Both surfaces use JMax evaluation code. The Python oracle is independent.

| Result | Cases |
|---|---:|
| Correct answers to valid questions | 28/48 (58.3%) |
| Valid questions declined | 20/48 |
| Incorrect numeric answers returned | 0/48 |
| Correct refusals of invalid controls | 8/8 |

Variable and uniform energy, signal threshold, pooled delivery cost, frequency extrema, signed current statistics and Unicode distance columns passed. The conversational energy requests stopped at “much”. The planner lacked RMS, sample deviation, regression and packet-loss interpretations. Each of those five groups accounts for four declined tasks. Declines count against answer coverage. The controls exercise invalid units and unprovided sources and receive no credit in that denominator.

This measures one frozen planner with investigator-authored prompts, not an externally blinded general science benchmark. Dataset variations share question forms. Future versions should retain these as regression cases and collect new held-out prompts. The tracker credits the reproducible evaluation workflow. It does not award a perfect answer score.
