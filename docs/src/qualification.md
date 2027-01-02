# Run the offline study kit

For Linux x86-64, [install the rc.25 notebook preview](./install.md#linux-notebook-preview) or [compare individual response times](./reference/latency.html). The table identifies each of the 31 windows that missed the target in rc.24 and shows where new misses occurred. The study kit below preserves the older engine required by its signed examples. Keep the bundled tools together when reproducing those results.

Try a signal design, replay a controller or check a migration without changing your installed JMax. The kit includes the 0.1.34-rc.5 CPU preview, a Rust translation tool, sample data and a Python runner. Once downloaded and verified, it works without an account or an internet connection.

## Choose your download

[Apple silicon macOS](https://github.com/openIE-dev/jmax/releases/download/qualification-0.1.34-rc.5/jmax-study-kit-0.1.34-rc.5-darwin-arm64.tar) · [Linux x86-64](https://github.com/openIE-dev/jmax/releases/download/qualification-0.1.34-rc.5/jmax-study-kit-0.1.34-rc.5-linux-x86_64.tar) · [All files](https://github.com/openIE-dev/jmax/releases/tag/qualification-0.1.34-rc.5)

Use Python 3.11 or newer. Linux needs glibc 2.39 or newer. The Mac binaries are ad hoc signed and lack notarization. If macOS blocks the preview, keep your security settings and try [Studio](https://charlot-lang.dev/studio/) for browser notebooks.

## Try a project without saving it in the browser

Open [Temporary Studio](https://charlot-lang.dev/temporary/studio/) or [Temporary Notebook](https://charlot-lang.dev/temporary/notebook/). Each tab starts fresh. Download any work you want to keep before reloading or closing the tab. Downloads stay on your device. These pages share the normal site origin, so use a separate browser profile if you need a separate security boundary.

[Replay the Linux workflows offline](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/browser-rc5/README.md) to check installation, rollback, guides, migrations and permissions with the published files.

## Verify and open the kit

Place one downloaded archive in an empty directory and open a terminal there. Run the block below with OpenSSH, curl and shasum available. It checks the signed checksum list with a previously published key before extracting the matching archive.

```sh
(
  set -eu
  repo=https://github.com/openIE-dev/jmax
  files="$repo/releases/download/qualification-0.1.34-rc.5"
  ref=9c1ecf8e98ce53c835d7900ef32e8d6781971a66
  source=https://raw.githubusercontent.com/openIE-dev/jmax
  curl -fsSL "$files/SHA256SUMS" -o SHA256SUMS
  curl -fsSL "$files/SHA256SUMS.sig" -o SHA256SUMS.sig
  curl -fsSL "$source/$ref/conformance/evidence/notebook-rc2/allowed_signers" -o pinned
  ssh-keygen -Y verify -f pinned -I jmax-build -n jmax-build \
    -s SHA256SUMS.sig < SHA256SUMS
  set -- jmax-study-kit-*.tar
  test "$#" -eq 1
  actual=$(shasum -a 256 "$1")
  grep -Fx "$actual" SHA256SUMS
  tar xf "$1"
)
```

Look for a good signature and your archive name. Stop if verification fails.

## Run the checks

```sh
cd jmax-study-kit
python3 -B examples/qualification/run.py --output report.json
```

Each passing study prints a line. The runner writes a new JSON report after all checks succeed. Use a fresh filename for each run. The report contains the 14 example suites, 11 accepted migrations, five expected rejections, RF bands, controller comparisons, MCP checks and two study rehearsals. The migration examples cover a small subset of Julia, MATLAB, R, Octave and Wolfram syntax. The runner uses stored references and needs no other scientific runtimes.

## Find matching bands in your own data

Start with the synthetic example. Replace the input path with a passive one-port Touchstone file when you are ready.

```sh
rf=examples/conformance/rf-window-v1
python3 -B "$rf/sweep.py" "$rf/fixture.s1p" --jmax ./bin/jmax \
  --ohms 15 --tolerance-ohms 0.5 --return-loss-db 10 > sweep.json
```

Read `common_observed_hz` for intervals that meet the target at 14.5, 15 and 15.5 ohms. Omit both resistance flags to inspect the original load. A null bandwidth means the sweep ended before a crossing. Extend the sweep where needed and sample more closely around narrow features. A series resistor can improve matching while wasting power.

[Inspect the recorded results](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/qualification-rc5) · [See remaining acceptance work](./reference/dashboard.html)

## Check study records privately

For the statistical report and marker-design studies, keep original notebooks, consent and observations outside the repository. The [moderator guide](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/sessions-v1) separates the exercises from the scoring controls. Use the [local observer tool](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/stream-rc23#private-study-notes) to check timestamps and file hashes and summarize active time without including participant codes or notes. A moderator still reviews the work and the explanation.
