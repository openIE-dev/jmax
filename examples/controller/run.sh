#!/bin/sh
# Build and run the controller independently from the simulation harness.
set -eu
echo "machine $(uname -sm)"
rustc -vV
for case in sampled coincident; do
  d="generated/$case"
  rustc --edition 2024 -Dwarnings --test "$d/controller.rs" -o "$d/unit"
  "$d/unit" --test-threads=1
  rustc --edition 2024 -Dwarnings -O --crate-type=rlib --crate-name controller "$d/controller.rs" -o "$d/libcontroller.rlib"
  SCENARIO="$PWD/$d/scenario.rs" rustc --edition 2024 -Dwarnings -O plant.rs --extern controller="$d/libcontroller.rlib" -o "$d/plant"
  "$d/plant" >"$d/trace.csv"
  sha256sum "$d/controller.rs" "$d/scenario.rs" "$d/plant" "$d/trace.csv"
done
