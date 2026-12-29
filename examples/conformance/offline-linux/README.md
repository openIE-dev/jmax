# Run a JMax job with selected local inputs

This experimental Linux x86-64 launcher runs the trusted preview CLI with Bubblewrap. It requires an enabled user namespace, /usr/bin/bwrap, Python 3.10+ and Debian-style paths for the dynamic loader and three runtime libraries. The tests used Bubblewrap 0.11.1. Use a trusted JMax executable path. The engine is supplied separately.

```sh
python3 offline.py --engine "$JMAX" eval '6*7'
python3 offline.py --engine "$JMAX" --input value.jm run value.jm
python3 offline.py --engine "$JMAX" --input report.jmnb notebook report.jmnb --fresh --json
python3 offline.py --engine "$JMAX" --input table.csv mcp --read table.csv --allow-tool stats < requests.jsonl
```

Only regular files named in the current directory are accepted. Inputs use portable basenames without directory components. The host directory stays outside the job. A job gets read-only copies, a private temporary directory and a network namespace without external interfaces. It cannot see the host home or inherit the caller's environment. For MCP, the launcher and the tool policy must both allow an input. Each batch reads through end-of-file before executing. This mode supports read-only analysis. It does not save generated output files back to the project.

| Resource | Limit |
|---|---:|
| Files | 16, each at most 1,500,000 bytes, 8 MiB combined |
| Command arguments | 65,536 bytes including terminators |
| MCP input | 1,500,000 bytes |
| CPU and address space per process | 20 seconds and 1 GiB |
| Wall time | 30 seconds |
| Temporary filesystem | 32 MiB |
| Returned standard output and errors combined | Less than 8 MiB |

The launcher fails if the sandbox cannot start. Limits on individual processes do not bound all descendants together. The caller should review output before sharing it. This launcher does not change the default CLI, browser or macOS execution model.

## Reproduce the checks

```sh
cc -Wall -Werror controls.c -o controls
python3 -B test_offline.py "$JMAX" ./controls
```

The probe checks namespace interfaces, CPU, address space, output limits, project visibility and a synthetic environment marker. The other tests exercise authorized and denied CLI reads, request limits, MCP selection, secret withholding and continued operation. See the [two runs](../../../conformance/evidence/recovery-rc2/offline.log).
