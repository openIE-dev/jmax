# Restore a project offline

Run a solar calculation, save it as a portable bundle and check that a fresh copy produces the same answer. The [project download](https://github.com/openIE-dev/jmax/releases/tag/projects-0.1.34-rc.5) includes signed examples for **0.1.33** and **0.1.34-rc.5**. We tested both versions on Apple silicon and Linux x86-64.

## Choose the matching folder

Run `jmax --version` first. An error saying the project platform or runtime is incompatible can mean you opened a stable project in a preview runtime. A saved lock also records the executable hash. Keep your original lock with the environment that created it.

| Installed runtime | Folder | Example publisher |
|---|---|---|
| [Stable 0.1.33](https://github.com/openIE-dev/jmax/releases/tag/v0.1.33) | 0.1.33 | Original sample catalogs |
| [Preview 0.1.34-rc.5](https://github.com/openIE-dev/jmax/releases/tag/notebook-0.1.34-rc.5) | 0.1.34-rc.5 | Separate catalogs for this exact preview |

Install [jmax-pkg 0.2.0](https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0) alongside JMax. Linux needs glibc 2.39 or newer. The Apple silicon preview is ad hoc signed without notarization. The demonstration keys belong to these examples only. Review the project code before running it.

## Verify the download

Run these commands from an empty directory with OpenSSH, shasum, curl and unzip available. Stop if a check fails.

```sh
(
  set -eu
  repo=https://github.com/openIE-dev/jmax
  files="$repo/releases/download/projects-0.1.34-rc.5"
  ref=9c1ecf8e98ce53c835d7900ef32e8d6781971a66
  source=https://raw.githubusercontent.com/openIE-dev/jmax
  for file in projects.zip offline.py SHA256SUMS SHA256SUMS.sig
  do
    curl -fsSL "$files/$file" -o "$file"
  done
  curl -fsSL "$source/$ref/conformance/evidence/notebook-rc2/allowed_signers" -o pinned
  ssh-keygen -Y verify -I jmax-build -n jmax-build -f pinned \
    -s SHA256SUMS.sig < SHA256SUMS
  shasum -a 256 -c SHA256SUMS
  unzip -q projects.zip
)
```

Open **jmax-projects/README.md**. Its commands select your project directory automatically. Start from a fresh extraction for each run.

- [Restore the solar study](./packages.md) and check for **304 W** before and after the restore. These are simulated values.
- [Profile the calculation](./composition.md) and check how the result changes when both inputs vary. The expected sensitivity is **1 W** per unit change.

## Optional isolated runner for Linux

Use this to run the supplied preview projects or a single script without exposing your working directory. It needs Python 3.11+, Docker on Linux x86-64, and the verified **Linux** preview and companion executables. Download the pinned image once while connected.

```sh
docker pull python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
```

From the directory containing offline.py and projects.zip, with the preview and companion on your PATH, run the following.

```sh
engine="$(command -v jmax)"
python3 -IB offline.py projects --engine "$engine" \
  --companion "$(command -v jmax-pkg)" --archive projects.zip
printf '6*7\n' | python3 -IB offline.py run --engine "$engine"
```

Expect two project passes and an answer of 42. For a finite batch of newline-delimited MCP requests, use `offline.py mcp` with the same engine flag and pipe the requests to standard input. Only eval is available. File grants and exports are disabled.

Each invocation uses a fresh unprivileged container with networking disabled, a read-only root, 64 MiB of temporary storage, one CPU and 512 MiB of memory. The runner accepts up to 1 MiB of input and 128 MCP requests, with a 1 MiB combined output budget per invocation of the calculator. It stops the container after 35 seconds. Keep credentials out of scripts and use trusted inputs. These limits apply only inside this optional runner.

[View compatibility results and remaining limits](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/continuity-rc5) · [Track acceptance](./dashboard.html)
