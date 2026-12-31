#!/bin/bash
set -euo pipefail
cd examples/conformance/offline-linux
printf '6*7\n' >value.jm
printf '1,2,3\n' >table.csv
echo '{"schema":"jmax.notebook.v1","cells":[{"type":"code","source":"6*7"}]}' >report.jmnb
echo '{"id":1,"method":"tools/call","params":{"name":"stats","arguments":{"file":"table.csv"}}}' >requests.jsonl
python3 offline.py --engine "$1" eval '6*7' |grep 42
python3 offline.py --engine "$1" --input value.jm run value.jm |grep 42
python3 offline.py --engine "$1" --input report.jmnb notebook report.jmnb --fresh --json |grep 42
python3 offline.py --engine "$1" --input table.csv mcp --read table.csv --allow-tool stats < requests.jsonl | python3 -c 'import sys,json;assert json.load(sys.stdin)["result"]["isError"] is False'
echo PASS namespace
