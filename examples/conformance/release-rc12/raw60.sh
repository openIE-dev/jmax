set -eu
exe="$RB_ROOT/targets/tree60/release/jmax"
for i in {1..12};do SUBSTRATE_ENERGY_DEBUG=1 "$exe" energy --cpu-seconds 2 2>diagnostics;grep -E "CPU Energy|GPU Energy" diagnostics;done
