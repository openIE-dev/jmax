# Run JMax notebooks in parallel

This Rust companion runs trusted JMax notebooks on a bounded worker pool. Each job invokes a fresh JMax CLI, records a scalar checkpoint, and contributes to the final sum and mean in seed order. It uses the SHA-256 fingerprints of the CLI binary and template plus the seed range to identify a batch. The coordinator accepts a different worker count after a restart.

Use JMax 0.1.33 for Linux x86-64 on an approved build host. From this folder, with `JMAX` set to the executable path, run

```sh
cargo build --release --locked
runner="$(printenv CARGO_TARGET_DIR || echo target)/release/jmax-batch"
"$runner" "$JMAX" radio.jmnb 128 128 6 ./run
python3 verify.py "$runner" "$JMAX"
```

The arguments are the executable, template, first unsigned 32-bit seed, job count (1–100,000), worker count (1–32) and state directory. Use one coordinator per directory. Start with an empty directory. In a trusted template, `{{seed}}` expands to the integer job seed and `{{sample}}` to the top 24 bits of one SplitMix64 draw from that seed. The last executed cell must return a finite scalar. Only the template and CLI are fingerprinted. Keep any external data and dependencies fixed. This tool does not sandbox code or authenticate checkpoints from untrusted sources.

The example computes the radio joules required for four synthetic bursts. Each burst costs 0.0625 J to start and uses 1.5 W for a duration from 0.25 up to 0.5 seconds. The 128 jobs sum to 321.3945944607258 J. This example measures reproducibility. It supplies no physical radio measurements.

## Stop and recover

Create `run/CANCEL` while a batch runs. Workers finish their current jobs and stop taking work. A cancellation exits with an error and no aggregate. Remove that file and repeat the command. Partial, mismatched and corrupt records are recomputed. If the binary, template, seed or job count changes, choose a different directory. Interrupted runs may leave temporary files. Only completed JSON checkpoints are eligible for reuse. A long-running cell must finish before cooperative cancellation takes effect.

For the two-machine check, build the runner and use byte-identical CLI and notebook files on both machines. Start this on the first machine with an unused directory.

```sh
python3 transfer.py start "$runner" "$JMAX" ./migration
```

Copy the stopped `migration` folder including its cancellation marker to the second machine and run

```sh
python3 transfer.py resume "$runner" "$JMAX" ./migration
```

Compare `outputs`, `sum` and `mean` with the full run. The digest covers the ordered big-endian binary64 vector. The companion uses Neumaier compensated summation. The included verification compares each vector with an independent Python computation and checks the total against `math.fsum`. The published run used two Linux x86-64 hosts. Other architectures, distributed scheduling, untrusted jobs, mutable external inputs and GPU behavior need separate testing.
