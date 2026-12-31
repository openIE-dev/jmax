#!/bin/bash
set -euo pipefail
root=$PWD
for n in 28 29 30 31;do
  example=neural_0$n
  if [ "$n" = 28 ];then example=neural;fi
  cd "$root/examples/$example"
  mkdir -p bin
  target=aarch64-apple-darwin
  if [ "$(uname)" = Linux ];then target=x86_64-unknown-linux-gnu;fi
  f=jmax-0.1.$n-$target.tar.gz
  curl -fsSL --retry 3 --max-time 90 "https://github.com/openIE-dev/jmax/releases/download/v0.1.$n/$f" -o "$f"
  grep "  $f$" "$root/gpu.sha256" |shasum -a256 -c -
  tar xzf "$f" -C bin
  export PATH="$(dirname "$(find "$PWD/bin" -type f -name jmax|head -1)"):$PATH"
  test "$(jmax --version)" = "jmax 0.1.$n"
  jmax network input-719.json --out cpu.json
  jmax network input-719.json --backend gpu --out gpu.json
  echo "PASS hardware-$n"
  python3 verify_network.py "$(command -v jmax)"
  python3 verify_network.py "$(command -v jmax)" --gpu --save comparison.json
  shasum -a256 cpu.json gpu.json comparison.json
  echo "PASS neural-$n"
done
