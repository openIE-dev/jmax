# Generate a sampled voltage controller

Start from the [two-clock model](../hybrid/sampled.jmdg) in [Studio](https://charlot-lang.dev/studio/) → **Block model**. Change a clock, response gain or initial condition, run the model and save it. The accompanying generator turns the supported feedback path into a small Rust library without a standard library, allocator or I/O dependency. The caller supplies time, command and measured voltage.

The [reference implementation](reference/sampled/controller.rs) runs unchanged on Linux x86-64 and Linux ARM64. Both executions close the loop around a simulated integrator. These results measure numerical agreement. No physical plant, hard real-time deadlines, board I/O or firmware installation were tested.

## Generate and run

Use a fresh copy of the examples tree with its adjacent [project](../project/) and [hybrid](../hybrid/) folders. The recorded comparison used Node 22 and Rust 1.100.0 with a Linux shell and Python 3.

```sh
cd examples/controller
node ../project/install.mjs
node test.mjs
mkdir generated
node generate.mjs ../hybrid/sampled.jmdg generated/sampled
node generate.mjs coincident.jmdg generated/coincident
sh run.sh
python3 check.py --run generated
```

For a different model, use `node generate.mjs path/to/model.jmdp fresh-directory`. The generator accepts .jmdg, .jmdp and .jmds files. A project uses the current graph and selected parameter set. Choose a new output directory for each run. For a new design, establish a new numeric reference before making a comparison. The supplied checker covers the two unedited examples.

The generator validates the graph with the Rust engine, follows wires from the integrator and checks units and ports. It requires a voltage step through a reference hold, negative voltage feedback, a proportional gain in Hz, a control hold in V/s, one voltage integrator and two scopes for voltage and action. Block order and names can change. Other topologies, additional blocks, unsupported units, incomplete ports and clocks without an integer nanosecond representation are rejected.

- **controller.rs** contains the two schedules, selected gain, hold values and update logic. It does not contain the future input waveform or simulated plant.
- **scenario.rs** supplies the step, initial voltage and output grid to [plant.rs](plant.rs), the test harness.
- **graph.jmdg**, **scopes.csv** and **events.csv** preserve the flattened design and the independent JMax RK4 simulation.
- **trace.csv** records both clock decisions and every command, held reference, voltage and action at the union of report, clock and step times.

To use the generated library, construct `Controller::new()` and call `advance(ns, command_v, voltage_v)` in increasing integer nanoseconds. Call at every `deadline_ns()`. Intermediate calls are allowed. The caller provides the new command at the time of a source step. Simultaneous clocks both sample the pre-update hold state. A nonfinite input, overflow, repeated time or missed tick returns a fault without partially updating state. Callers must handle faults explicitly.

## Acceptance limits and results

For both 2.4 s studies, the output period is 50 ms, the command clock period is 300 ms and the control period is 200 ms. [The analytic checker](check.py) uses exact rational arithmetic and the closed form of the sampled recurrence. With gain K and constant sampled reference r, the voltage after n control ticks is `r + (x₀ − r) × (1 − K/5)^n`. It applies this expression over each constant-reference interval and interpolates linearly using the held action between ticks.

| Input | JMax sample times | JMax events | Times per CPU | Largest model error | Largest CPU error |
|---|---:|---:|---:|---:|---:|
| [Offset clocks](reference/sampled/) | 49 | 22 | 58 | 1.78e−15 | 4.45e−16 |
| [Coincident clocks](reference/coincident/) | 49 | 23 | 49 | 1.12e−15 | 0 |

The reported nonzero maxima are rounded up. Require exact integer timestamps and sample flags, exact event identities and order, absolute errors no larger than 1e−12 s for model time and 1e−11 in the corresponding SI units for signal values. These tolerances allow for double-precision arithmetic over this short run. They provide no allowance for sensor error, plant uncertainty or clock jitter. The two platform traces must also match byte for byte.

At 0.600 s in the [coincident case](coincident.jmdg), the source steps to 4 V and both clocks tick. The controller still sees the previous held command, and uses 4 V on the next update at 0.800 s. Applying the new reference one sample early violates the expected trace.

Run `python3 check.py` alone to verify the archived [x86-64](reference/sampled/sil.csv) and [ARM64](reference/sampled/target.csv) traces with the standard library. The pending independent Simulink comparison is tracked separately as R02.
