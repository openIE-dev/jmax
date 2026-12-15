#!/bin/sh
set -eu
uv run --python 3.12 --no-build --no-project --with pyarrow==19.0.1 python reference.py
cargo run --locked -j 3
uv run --python 3.12 --no-build --no-project --with pyarrow==19.0.1 python check_binary.py
