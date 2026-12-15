#!/bin/bash
set -eu
export LD_LIBRARY_PATH="$PWD/lib:${LD_LIBRARY_PATH:-}"
if [ "$(uname)" = Darwin ]; then
  target=${1:-$(uname -m)}
  arch=$target
  if [ "$target" = arm64 ]; then target=aarch64; fi
  export RUSTFLAGS="-C link-arg=-Wl,-rpath,$PWD/lib"
  cc -std=c11 -arch "$arch" -Wall -Wextra -Werror -Iinclude tests/client.c -Llib -ljmax_bridge -Wl,-rpath,"$PWD/lib" -o client
  ./client
  cargo run --offline --manifest-path rust/Cargo.toml --example client --target "$target-apple-darwin"
  /usr/bin/arch "-$arch" /usr/bin/python3 tests/client.py
else
  cc -std=c11 -Wall -Wextra -Werror -Iinclude tests/client.c -Llib -ljmax_bridge -o client
  ./client
  cargo run --offline --manifest-path rust/Cargo.toml --example client
  python3 tests/client.py
fi
./client finish
