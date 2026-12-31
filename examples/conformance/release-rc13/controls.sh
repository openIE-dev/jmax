#!/bin/bash
set -eu
exe=$1
old=$2
mkdir results
for script in boundaries entry fragments payload protocol privacy job device_limits meter notebook_limits stream_grants;do
 echo "Running $script"
 python3 -B "$script.py" "$exe" surface.json >"results/$script.json"
done
python3 -B notebooks.py "$old" "$exe" >results/notebooks.json
python3 -B verify_network.py "$exe" --cpu-only-build --save results/neural.json
echo "PASS control suite"
