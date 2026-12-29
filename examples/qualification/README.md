# JMax offline study kit

Run a science and engineering check with the JMax 0.1.34-rc.5 CPU preview, the Rust migration companion and Python 3.11 or newer. Use the archive matching your platform. No installation, account or package downloads are needed after unpacking. The kit does not change your default JMax installation. The Apple silicon binaries are ad hoc signed without notarization.

From the unpacked directory run

```sh
python3 -B examples/qualification/run.py --output report.json
```

Choose a new report filename for each run. A failure leaves no success report. The runner verifies the two expected executable hashes and starts each of the 14 study suites in a temporary directory. It adjusts only the old expected release labels in these disposable copies. It keeps the original scientific assertions and published numerical references. The terminal shows progress. Inspect report.json for results and the executable and study hashes.

The remaining checks cover five migration dialects, a synthetic RF sweep, a two-clock controller, two participant study rehearsals, and MCP permissions and request limits. The migration tool supports a limited numerical subset. No MATLAB, Julia, Wolfram, R or Octave runtime is launched by the kit. The controller comparison uses a saved GNU Octave trace. The two study rehearsals do not count as independent users.

## Analyze your own one-port file

```sh
python3 -B examples/conformance/rf-window-v1/sweep.py device.s1p --jmax ./bin/jmax --ohms 15 --tolerance-ohms 0.5 --return-loss-db 10 > sweep.json
```

Change the resistance values to match your design. Omit them to analyze the original load. The native Touchstone importer supplies complex reflection samples and the reference impedance. The report lists every sampled passband, with crossings interpolated in linear magnitude. A null bandwidth means the sweep stopped before a crossing. The reported common span covers only the tested settings. Sparse samples can hide resonances. A series resistor may reduce the reflection while wasting energy.

To compare a predicted trace with an independent calibrated trace, use the CSV template and instructions in examples/conformance/rf-window-v1. Keep private data outside the example directories. No data is uploaded by the kit.

## Translate a worked example

```sh
./bin/jmax-migrate julia examples/conformance/development/migration/cases/julia/deadline
```

Read the generated target before running a translated study. The examples/conformance/development/migration directory includes the supported syntax, rejection cases and Rust source. The examples/conformance/sessions-v1 directory includes the participant tasks and blank observer forms. Keep the answer and observer files separate from a participant's workspace.
