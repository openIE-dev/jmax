# Install JMax

[Try rc.25 for Linux x86-64](#linux-notebook-preview) for isolated notebook sessions. Stable 0.1.33 remains available.

[Restore a signed project](./reference/projects.md) using the examples matched to stable 0.1.33 or preview 0.1.34-rc.5.

[Run the offline study kit](./qualification.md) to try 14 worked suites and analyze your own one-port RF data before installing JMax.

## Install once and recover offline

The [signed recovery download](https://github.com/openIE-dev/jmax/releases/tag/recovery-0.1.34-rc.5) includes the CPU preview and the previous stable executable. Choose Linux x86-64 or Apple silicon. Follow the signature check on the download page before extracting. Python 3.11 or newer is required. The Apple binaries have ad hoc signatures and lack notarization.

From the extracted folder, run `python3 -B activate.py status` to check the selected binary or `python3 -B activate.py rollback` to restore 0.1.33 without a network connection. This changes only the preview slot. [Compare the tested platforms and interfaces](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/delivery-rc5/README.md).

## Linux range sums

[Download the signed rc.21 preview for Linux x86-64](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.21) for everything in rc.20 plus a specialized calculation for literal cubes in eligible floating-point sums. A constant exponent of three uses two multiplications. This can change the last few bits. Variable exponents keep their original evaluation.

Verify the signed release first. For the optional same-CPU client, keep [client21.py](./downloads/client21.py) and [its signature](./downloads/client21.py.sig) in the same private directory as the verified rc.21 installer. The client checks that exact installer before starting.

    python3 -I install.py install jmax-0.1.34-rc.21-x86_64-unknown-linux-gnu.tar
    ssh-keygen -Y verify -I jmax-build -n jmax-build -f allowed_signers -s client21.py.sig < client21.py
    printf 'sum((i*0.5)^3 for i in 1..=3)\n' | python3 -I client21.py

Expect 4.5 in the JSON reply. Stop on any error. Keep the matching installer and client together. Each release has its own directory. See [the CPU comparisons](./reference/latency.html) for both tested scheduling options.

## Linux matrix work limits

[Download the signed 0.1.34-rc.20 preview for Linux x86-64](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.20) to run dense calculations with an explicit work budget. Follow the release verification steps first. This build uses its own folder and leaves your stable installation in place.

    python3 -I install.py install jmax-0.1.34-rc.20-x86_64-unknown-linux-gnu.tar
    python3 -I install.py run --work 123738 -- eval 'trace(matmul(ones(49,50),ones(50,49)))'

The example returns 2450. With one fewer unit the runner rejects the calculation and returns no answer. The matrix product costs 120,050 units. The rest covers constructing the matrices and evaluating the expression. Existing scripts with a tight budget may need a larger allowance.

A work limit does not predict elapsed time or total memory. Use trusted projects. The [scheduling comparison](./reference/latency.html) shows both experiments and their default controls. This installer keeps normal CPU scheduling.

### Try one expression per line

For a dedicated Linux session, save [client20.py](./downloads/client20.py) and [its signature](./downloads/client20.py.sig) beside the verified rc.20 installer in a private folder. Check allowed_signers against the trusted copy linked in the release notes first. Stop if signature verification fails.

    ssh-keygen -Y verify -I jmax-build -n jmax-build -f allowed_signers -s client20.py.sig < client20.py
    printf '6*7\n5+7\n' | python3 -I client20.py

Expect two JSON replies with numerical results 42 and 12. The client tries to keep the calling thread and its isolated worker on one allowed CPU, then restores the thread’s CPU set. If counters or placement are unavailable it uses normal scheduling. It accepts expressions only, with no file or tool grants. The optional `--work` budget covers the whole session.

Check the exit status before using results. If a diagnostic is withheld, the session can end without a reply. Correct the input and start a new session. Earlier replies may already have been printed.

## Linux streaming preview

[Download 0.1.34-rc.19 for Linux x86-64](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.19) for work-limited JSON sessions. An earlier preview could print a valid-looking answer and then run out of work while checking for the end of input. This build reserves that cost before accepting a request. If work runs out, earlier completed frames can remain visible in a stream. Check the process exit status as well as the replies.

Verify the signed checksums using the instructions on the release page before running the installer. The new preview installs in its own folder. To keep your existing installation, use these commands from the verified download directory.

    python3 -I install.py install jmax-0.1.34-rc.19-x86_64-unknown-linux-gnu.tar
    python3 -I install.py run --stream -- session --json

Enter `{"op":"replace","source":"6*7"}` and press Enter. Expect 42. Press Ctrl+D on an empty line to finish.

[Explore the rc.18 timing comparison](./reference/latency.html) to see how two levels of CPU competition affected each window. These timings apply to the separate experiment below.

## Linux square preview

[Download 0.1.34-rc.18 for Linux x86-64](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.18) for the new range evaluator. Verify the installer using the release instructions. This preview has its own folder and leaves earlier installations in place.

Start with [ready18.py](./downloads/ready18.py) and [its signature](./downloads/ready18.py.sig) in the verified release directory. Linux can move the session between CPUs as the machine gets busy.

    ssh-keygen -Y verify -I jmax-build -n jmax-build -f allowed_signers -s ready18.py.sig < ready18.py
    python3 -I ready18.py --stream -- session --json

Enter `{"op":"replace","source":"sum((k*1.25-640.625)^2 for k in 1..=1024)"}` and press Enter. Expect 139810000. Press Ctrl+D on an empty line to exit.

For the experimental Linux session scheduler, substitute [fair18.py](./downloads/fair18.py) and [its signature](./downloads/fair18.py.sig) in both commands. For interactive JSON sessions it requests a 100 microsecond scheduling interval on supported Linux hosts. It keeps your CPU set and priority. Linux may still delay replies when the machine is busy. [Compare every measured window](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/fair-rc18) before choosing a launcher.

For optional CPU selection during verification, substitute [start18.py](./downloads/start18.py) and [its signature](./downloads/start18.py.sig) in both commands. It samples CPU use, checks the executable on a less busy core when possible and restores your original CPU set before the session starts. [Review the results under contention](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/startup-rc18). No launcher guarantees latency on an overloaded machine.

To reproduce the earlier fixed CPU study, use [placed18.py](./downloads/placed18.py) and [its signature](./downloads/placed18.py.sig). [Compare the earlier runs](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/square-rc18). Use trusted projects while broader isolation testing continues.

For the full scientific examples through MCP, select the notebook tool. Grant only the individual notebook for this run. The calculator tool handles a smaller set of expressions.

## Linux session preview

Use [0.1.34-rc.17 for Linux x86-64](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.17) when exploring a calculation and returning to earlier settings. Follow the release page to verify and install the preview. It has a separate installation folder. Stable and previous previews stay in place.

Download [placed17.py](./downloads/placed17.py) and [its signature](./downloads/placed17.py.sig) beside the trusted allowed_signers file. Verify before starting the session.

    ssh-keygen -Y verify -I jmax-build -n jmax-build -f allowed_signers -s placed17.py.sig < placed17.py
    python3 -I placed17.py --stream -- session --json

Enter `{"op":"replace","source":"sum(k*0.125 for k in 1..=2048)"}` on a line. The result is 262272. Try 0.25 and then return to 0.125. The session remembers up to 64 successful numeric range sums. The same work limits apply each time. Use `{"op":"fresh"}` to recompute, `{"op":"reset"}` to clear the session, or Ctrl+D to finish.

The launcher samples CPU load twice at session startup and uses a single available core when possible. This adds startup time. To leave scheduling to Linux, substitute [ready17.py](./downloads/ready17.py) and [its signature](./downloads/ready17.py.sig) in both commands.

[Compare repeated edits and new calculations](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc17). Results are specific to these Linux hosts and workloads. Use trusted projects while isolation coverage is under review.

## Linux range preview

For repeated numeric sweeps on Linux x86-64, [download 0.1.34-rc.16](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.16). It uses a separate folder and leaves the stable and rc.15 installations alone. Follow the signature and installation instructions on the release page. Use its own installer to run calculations. The earlier shared launcher is pinned to rc.15.

For repeated calculations, download [ready.py](./downloads/ready.py) and [its signature](./downloads/ready.py.sig) into the verified rc.16 release folder. Use the same trusted allowed_signers file you used for installation.

    ssh-keygen -Y verify -I jmax-build -n jmax-build -f allowed_signers -s ready.py.sig < ready.py
    python3 -I ready.py -- eval '6*7'

Expect `I64(42)`. For a persistent session run `python3 -I ready.py --stream -- session --json`. Enter `{"op":"replace","source":"6*7"}` on one line. Press Ctrl+D on a new line to finish. This launcher checks the installed executable and uses isolated execution. It leaves CPU scheduling to Linux.

[Review the sustained results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/pressure-rc16). Four of 216 comparisons exceeded the latency budget. For Apple silicon or a shared version across platforms, use the release below.

## Native preview 0.1.34-rc.15

[Check the acceptance tracker](./reference/completion.md) before choosing a version. For short jobs, start directly with the verified installer. For longer interactive jobs, see [shared Linux sessions](#shared-linux-sessions).

[Download the preview](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.15) · [Review the release checks](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/release-rc15)

Use this preview to run notebooks locally on **Apple silicon macOS** or **Linux x86-64 with glibc 2.39 or newer**. These CPU builds reject missing cells, invalid numbers and out-of-range sparse indices. The shared numerical readers accept regular files of up to 32 MiB with at most one million values or sparse triples. GPU execution requires a separate build. For energy measurements, the preview prefers Apple’s process CPU counter. Stable builds use IOReport. Check the source label before comparing results. The macOS build is ad hoc signed and has no notarization. If your Mac declines to open it, keep your security settings and use [Studio](https://charlot-lang.dev/studio/). For other platforms use the stable packages below.

For isolated Linux jobs, the engine now sets a 2 GiB virtual address limit per process by default. Use `--address-bytes` to set a limit from 67,108,864 to 2,147,483,648 bytes. For example, try `jmax --isolate --address-bytes 536870912 -- eval "6*7"`. Virtual memory includes mapped files. The operating system can refuse a mapping before the Rust heap limit is reached. An explicit Lean toolchain grant disables the default address limit because Lean maps its library. You can still set a limit explicitly. On macOS the runner rejects this Linux option.

On both systems, isolated jobs inherit at most 256 open file descriptors and cannot produce core dumps. A stricter host limit still applies. Batch jobs share one output allowance across standard output and standard error. If a batch exceeds it, the runner discards its captured output. Streaming jobs can already have delivered earlier records.

Since rc.14, native sums over long ranges evaluate up to 16 independent samples together. They retain the original summation order, work accounting and iteration limits. Short ranges and unsupported expressions continue to use the existing evaluator. The timing report includes measurements from shared Linux hosts. A busy CPU can still delay a session.

For a five-second reading of **whole-Mac energy**, run `jmax energy --device-seconds 5` using the installed preview. JMax samples system input power four times per second and integrates over elapsed time. The result includes other running apps. Use `jmax energy --max-n 16` for the separate solver study. Check whether the row says measured or estimated. No whole-device value is substituted for a missing CPU reading.

For CPU energy across all processes, run `jmax energy --cpu-seconds 5`. The tested M3 Ultra on macOS 27 uses the AppleCLPC aggregate across both dies. Check the source in the result. The command refuses unsupported or stalled readings. The solver study uses a different counter for the current process. Set `JMAX_ENERGY_DIAGNOSTICS=1` to include the actual measurement duration, repetitions and energy deltas on standard error.

The isolated runner accepts `--heap-bytes` for live Rust allocations in each engine process. For example, `jmax --isolate --heap-bytes 16777216 -- eval "6*7"` sets a 16 MiB allowance. This excludes mapped files, external libraries and other processes. Direct commands retain your filesystem permissions. Use `--input-bytes N` before the separator to limit the combined size of granted files and standard input. For interactive sessions, the balance decreases with each record. The maximum is 8 MiB per job. Individual file and record limits still apply.

Download your platform's tar file, `install.py`, `SHA256SUMS` and `SHA256SUMS.sig` into a new directory. Use Python 3.11 or newer and OpenSSH. Obtain [allowed_signers](https://raw.githubusercontent.com/openIE-dev/jmax/9c1ecf8e98ce53c835d7900ef32e8d6781971a66/conformance/evidence/notebook-rc2/allowed_signers) from the prior trusted build. Check the key fingerprint independently. The release key fingerprint is `SHA256:VVQtmx9LQI9KW3UPXX6sLYg1t25b2b3B4dB7i86AAyE`.

Run each command only if the previous one succeeded. The two calculated hashes must exactly match their entries in the signed list. This directory should contain exactly one preview archive.

```sh
ssh-keygen -Y verify -I jmax-build -n jmax-build -f allowed_signers -s SHA256SUMS.sig < SHA256SUMS
for file in install.py jmax-0.1.34-rc.15-*.tar; do
  grep -Fx "$(shasum -a 256 "$file")" SHA256SUMS || exit 1
done
```

If signature verification and both checksum checks succeed, install in a separate preview directory. Your PATH and existing installation stay unchanged.

```sh
python3 install.py install jmax-0.1.34-rc.15-*.tar
~/.local/share/jmax-preview/jmax --version
```

For offline rollback, save the matching [0.1.33 tar.gz](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33) in advance. The script verifies the archive and switches the preview command atomically. Reinstall the preview to switch back. Review 0.1.33 calculations involving [clamp](./reference/parity.md) before relying on them.

```sh
python3 install.py rollback jmax-0.1.33-*.tar.gz
```

### Run a calculation in a private workspace

Use the native preview to calculate offline with access to only the files you select. First try a calculation with no files. Then give the program one small example file.

```sh
engine="$HOME/.local/share/jmax-preview/jmax"
"$engine" --isolate -- eval '6*7'
printf '252+123\n' > example.jm
"$engine" --isolate --input example.jm -- run example.jm
```

Expect `I64(42)` followed by `375`. Run the example in a new folder. The file stays on your computer. JMax works on a temporary copy and removes working files when the job ends. Save standard output if you need to keep results.

- On Linux x86-64, isolation needs Bubblewrap at `/usr/bin/bwrap`, working user namespaces and the Ubuntu library layout. On Apple silicon, it needs `/usr/bin/sandbox-exec`. If the sandbox cannot start, the job stops.
- Repeat `--input` for up to 16 regular files in the current directory, including any required schema files. Each can contain up to 1,500,000 bytes and the group can total 8 MiB. Links are refused. Keep credentials out of files and commands.
- Batch mode reads REPL, session or MCP input through the end of standard input. MCP also needs explicit tool and file grants. For proof commands only, `--lean-root DIR` grants access to a trusted Lean installation.
- After launch a batch job has 45 seconds and 8 MiB of combined output. Direct native runs retain your normal access to files and networks. They have a 1 GiB Rust allocation budget, up to four Rayon workers, 300 CPU seconds, 256 open descriptors and a 128 MiB per-file limit. The operating system can stop a process at a hard limit. The allocation budget excludes memory managed outside the Rust allocator.

### Choose a smaller calculation budget

Use a private job to put a ceiling on a calculation. This example allows 10,000 units of work, 64 nested calls and 1,024 bytes of output.

```sh
~/.local/share/jmax-preview/jmax --isolate --work 10000 --depth 64 --output-bytes 1024 -- eval '6*7'
```

Expect `I64(42)`. Change `--work 10000` to `--work 100` to see a refusal. The next invocation gets a fresh budget.

A unit of work counts a metered function entry or loop step. Some numeric operations reserve several units up front. All worker threads in a native job draw from one pool of 64 billion units by default. Each thread may nest 256 metered calls. Sessions keep the remaining balance between requests. Each MCP tool receives up to half the remaining work so the server can keep responding. The tool returns unused units on normal exit. A lost receipt costs the full reservation. These units do not measure elapsed time or cover every dependency, hardware operation or generated instruction. Direct native clients can lower the work and depth ceilings with `JMAX_WORK_LIMIT` and `JMAX_DEPTH_LIMIT`. Use the broker flags for isolated jobs.

On Apple silicon, the preview uses the kernel’s process CPU energy counter when available. Run `jmax energy --max-n 16` and look for `macos-process` and `(measured)`. This covers the current process. It excludes GPU consumption and whole-machine power. Two M3 Ultra hosts reported frozen device-wide CPU counters. The preview rejects GPU-only readings for CPU solves.

### Run a protected job

Keep the verified installer with your preview. From a directory with the data you intend to share, use `python3 -I /path/to/install.py run -- eval '6*7'`. For a file named study.jm, use `python3 -I /path/to/install.py run --input study.jm -- run study.jm`. An MCP client can use `python3 -I /path/to/install.py run --stream -- mcp` and name each permitted tool explicitly.

The launcher checks the active binary against the signed installer’s pin and starts an isolated process. It accepts the native work, depth, input, output and heap limits, plus the Linux address limit, before the separator. It grants no Lean directory. It refuses an older or changed engine, including after rollback. Direct invocations of the binary still need `--isolate` for this protection. Use trusted local files and a private installation directory.

### Keep an isolated session open

For repeated Linux calculations, the [bounded Python client](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/browser-rc13/resident.py) starts the preview in isolated streaming mode. Open one session per user and project, call `replace` with the complete calculation, then close the session. The client caps each request at 64 KiB, each reply at 1 MiB and each session at 64 requests. It retires the process on a timeout or broken response. A running session shares one job budget. See the [timing measurements and limitations](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/browser-rc13/README.md).

### Shared Linux sessions

After installing rc.15, save [interactive.py](./downloads/interactive.py) and [its signature](./downloads/interactive.py.sig) in your verified release folder. Verify the download with the trusted signer from above using `ssh-keygen -Y verify -I jmax-build -n jmax-build -f allowed_signers -s interactive.py.sig < interactive.py`. Stop if verification fails.

Run `python3 -I interactive.py --stream -- session --json`. Enter `{"op":"replace","source":"6*7"}` on one line. The numeric result should be 42. Press Ctrl+D at a fresh prompt to finish.

Linux can move the session between allowed CPUs when other work arrives. Add `--pin` before `--stream` to select one CPU at startup. Both options verify the installed executable and run with isolation. [Two shared hosts](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/session-rc15) showed faster median startup with the default than with the previous pinned launcher. Seven of 72 latency comparisons exceeded the budget.

### Optional Linux CPU selection

After checking the rc.15 installer and installing the preview, save [placement.py](./downloads/placement.py) and its [signature](./downloads/placement.py.sig) beside that verified `install.py`. Use the trusted `allowed_signers` from the preview instructions above. Run `ssh-keygen -Y verify -I jmax-build -n jmax-build -f allowed_signers -s placement.py.sig < placement.py`. Stop if verification fails.

Try `python3 -I placement.py --describe` to see a sample selection. Start a fresh isolated calculation with `python3 -I placement.py -- eval "6*7"`. Each launch samples twice for 15 ms, considers sibling threads and chooses from the CPUs allowed by Linux. If no suitable CPU is found the scheduler decides. A later load change can still delay work.

On two shared Linux hosts, median time to the first result fell from 1.06–1.19 seconds with the previous selector to 89–178 ms with this version. Direct startup took 46–114 ms. [See the measurements and earlier timing misses](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/replay-rc15).

For a plain text REPL, use `jmax --isolate --stream --`. Its standard error stream stays private. Choose the JSON session for structured diagnostics.

For a calculation with several steps, start one session and enter these three lines in order. The second answer uses the value from the first line. The third clears the workspace.

```sh
~/.local/share/jmax-preview/jmax --isolate --stream -- session --json
```

```json
{"op":"append","source":"let marker = 41"}
{"op":"append","source":"marker + 1"}
{"op":"reset"}
```

You should see a result of 42 before you reset. Press Control-D to finish. Each session starts with an empty workspace. If you want to keep your code, save it separately before leaving.

For an MCP client that only needs statistics on a selected local file, use the following argument order. Start in the folder containing the file. The first grant copies it to the workspace and the second allows the tool to read that copy.

```sh
~/.local/share/jmax-preview/jmax --isolate --stream --input sensor.csv -- mcp --allow-tool stats --read sensor.csv
```

Streaming accepts the text REPL, JSON sessions and MCP. It returns replies as you work. Each connection lasts up to 15 minutes and accepts up to 4,096 input lines. Allow up to 1,500,000 bytes per line including the newline, 8 MiB of input and 8 MiB of output in total. A limit violation or a sensitive marker detected by the broker ends the connection. The filter recognizes common patterns and can miss sensitive data. Use only the information you mean to share. Child diagnostics stay private.

## Stable 0.1.33

[Download JMax for your platform](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33).
The archive contains the native command line program. No Rust toolchain is required.
For an interactive editor, open [Studio](https://charlot-lang.dev/studio/)
or the [Notebook](https://charlot-lang.dev/notebook/) in a browser.

[Review the platform checks and rollback results](https://github.com/openIE-dev/jmax/tree/v0.1.33/examples/conformance/0.1.33).

## Native installers

Choose one installation method per computer to avoid shadowing the executable on your path. Verify the matching SHA-256 checksum on the [release page](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33) before installation.

- **macOS** — The [universal package](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax-0.1.33-universal-macos.pkg) installs both architectures at `/usr/local/bin/jmax`. It carries a Developer ID signature. Apple notarization is unconfirmed, so macOS may block installation.
- **Windows** — The [x64 MSI](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax-0.1.33-x86_64-pc-windows-msvc.msi) installs to `C:\Program Files\JMax`. Run `& "$env:ProgramFiles\JMax\jmax.exe" --version` in PowerShell. The MSI is unsigned. The ZIP below is the portable option.
- **Debian and Ubuntu** — Choose [amd64](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax_0.1.33_amd64.deb) or [arm64](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax_0.1.33_arm64.deb). The installer includes both license texts in the standard copyright file. We tested clean installation, upgrades, study replay and removal on Ubuntu 24.04 and Debian 13 on native x86-64 and ARM64 hosts using isolated containers. Debian 12 has glibc 2.36 and cannot run this build.

For Linux packages, verify the matching [amd64 checksum](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax_0.1.33_amd64.deb.sha256) or [arm64 checksum](https://github.com/openIE-dev/jmax/releases/download/v0.1.33/jmax_0.1.33_arm64.deb.sha256) before installation. Keep the package and checksum in the same folder. The release also includes SHA256SUMS for all nine payloads.

```sh
arch=$(dpkg --print-architecture)
file="jmax_0.1.33_${arch}.deb"
sha256sum -c "$file.sha256" && sudo apt install "./$file"
```

The command `jmax --version` reports 0.1.33. Check the packaging revision with `dpkg-query -W jmax`. Remove the package with `sudo apt remove jmax`.

## macOS and Linux

With Homebrew, install the release with `brew install openie-dev/jmax/jmax`.
For an existing installation run `brew update` and `brew upgrade jmax`.

For a standalone installation, choose the target that matches your computer.

| Platform | Target |
|---|---|
| macOS on Apple silicon | `aarch64-apple-darwin` |
| macOS on Intel | `x86_64-apple-darwin` |
| Linux on x86-64 | `x86_64-unknown-linux-gnu` |
| Linux on ARM64 | `aarch64-unknown-linux-gnu` |

This example installs the Apple silicon build for your user account.
Set `target` to another value from the table as needed.

```sh
(
  set -eu
  version=0.1.33
  target=aarch64-apple-darwin
  name="jmax-$version-$target"
  base="https://github.com/openIE-dev/jmax/releases/download/v$version"
  work=$(mktemp -d)
  cd "$work"
  curl -fLO "$base/$name.tar.gz"
  curl -fLO "$base/$name.tar.gz.sha256"
  if command -v sha256sum >/dev/null; then
    sha256sum -c "$name.tar.gz.sha256"
  else
    shasum -a 256 -c "$name.tar.gz.sha256"
  fi
  tar -xzf "$name.tar.gz"
  mkdir -p "$HOME/.local/bin"
  install -m 755 "$name/jmax" "$HOME/.local/bin/jmax"
  "$HOME/.local/bin/jmax" --version
)
```

Add `$HOME/.local/bin` to your shell's `PATH` if needed.

## Windows on x86-64

Run these commands in PowerShell to download and verify the archive.
The extracted folder contains `jmax.exe`.

```plaintext
$ErrorActionPreference = 'Stop'
$name = 'jmax-0.1.33-x86_64-pc-windows-msvc'
$base = 'https://github.com/openIE-dev/jmax/releases/download/v0.1.33'
Invoke-WebRequest "$base/$name.zip" -OutFile "$name.zip"
Invoke-WebRequest "$base/$name.zip.sha256" -OutFile "$name.zip.sha256"
$expected = (Get-Content "$name.zip.sha256" -Raw).Split(' ')[0]
if ((Get-FileHash "$name.zip" -Algorithm SHA256).Hash -ne $expected) {
  throw 'The downloaded archive failed verification.'
}
Expand-Archive "$name.zip" -DestinationPath .
& ".\$name\jmax.exe" --version
```

Add the extracted directory to your user `Path` to use `jmax` from any folder.

## Package companion

[Download the native SDK](./reference/interop.md) for C, Rust and Python. It includes its own library.

[Install jmax-pkg](./reference/packages.md) separately to resolve signed source libraries, restore projects offline and [profile typed calculations](./reference/composition.md).

## First run

`jmax --version` should print `jmax 0.1.33`. Run `jmax --help` to see the
available commands. [Replay a notebook](./reference/cli.md#studio-and-notebooks)
or [check an energy receipt](./reference/simulation.md#measuring-energy).

## Running a cavity simulation on a shared machine

Run `jmax stokes --n 48 --reynolds 200 --out cavity-re200.svg` for the [finite-Reynolds example](./reference/simulation.md). The rc.13 sparse matrix multiply defaults to one worker. To compare parallel performance, prefix the command with `RAYON_NUM_THREADS=4`. Both settings produced identical figures in our checks. The work limit now includes sparse dot products, so a very tight budget from a previous version may stop the calculation earlier.

## Windows portable preview 0.1.34-rc.22

[Open the Windows x64 preview release](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.22). This build is for trusted local calculations. It has a project-signed checksum and no Windows Authenticode signature. Leave your security settings in place. If Windows blocks the preview, use [Studio](https://charlot-lang.dev/studio/).

Download the ZIP, SHA256SUMS and SHA256SUMS.sig together. Verify the checksum file with the JMax release key you already trust. In PowerShell, compare `Get-FileHash -Algorithm SHA256 .\jmax-0.1.34-rc.22-x86_64-pc-windows-msvc.zip` with the signed value. Stop if the signature or digest fails.

Extract the archive into its own folder. In that folder, run `.\jmax.exe eval "6*7"` and expect `I64(42)`. This portable build leaves your installed version in place. To remove it, close the program and delete the extracted folder.

Windows rejects `--isolate`. The work, depth and heap controls limit the direct process but do not sandbox untrusted programs. [Review native measurements and the Linux latency comparison](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/worker-rc21).

## Linux notebook preview

[Download rc.25 for Linux x86-64](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.25) to try faster notebook edits. The engine now passes a structured result directly to the session and reuses prior entries when you edit a calculation. The preview installs in its own directory under `~/.local/share/jmax-typed-lab`. Your stable executable stays in place. It requires Linux namespace support and Bubblewrap.

Verify the signed checksum file with an already trusted JMax release key, then verify both downloads against the checksums. Run the following commands from the download directory.

    ssh-keygen -Y verify -f allowed_signers -I jmax-build -n jmax-build -s SHA256SUMS.sig < SHA256SUMS
    sha256sum -c SHA256SUMS
    python3 -I install.py install jmax-0.1.34-rc.25-x86_64-unknown-linux-gnu.tar
    python3 -I install.py run -- eval '6*7'

The answer should be `I64(42)`. If an incomplete expression such as `1+` ends the session with a privacy warning, correct the expression and start a new session. For a long-running notebook session, you can try [the optional worker launcher](./downloads/worker25.py) after verifying [its signature](./downloads/worker25.py.sig). It requests short scheduling slices only for the worker and keeps the calling application on its existing schedule. Linux may decline the request. See [how rc.25 performed under CPU contention](./reference/latency.html). Each result compares the same task, host, cycle and window with the pinned control.

    ssh-keygen -Y verify -f allowed_signers -I jmax-build -n jmax-build -s worker25.py.sig < worker25.py
    printf '%s\n' '{"op":"replace","source":"6*7"}' | python3 -I worker25.py run --stream -- session --json

To switch this preview back to the stable executable, use `python3 -I install.py rollback jmax-0.1.33-x86_64-unknown-linux-gnu.tar.gz` with the verified stable archive. To resume the preview, repeat the install step.
