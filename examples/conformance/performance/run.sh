#!/bin/sh
set -eu
# Supply the two extracted native binaries as jmax32 and jmax33 in the working directory.
: "${IMAGE:?Docker image containing Rscript, octave-cli and python3}"
: "${julia_home:?Directory containing bin/julia}"
base=$(cd "$(dirname "$0")" && pwd)
image_id=$(docker image inspect "$IMAGE" --format '{{.Id}}')
docker run --pull never --rm --read-only --network none --user "$(id -u):$(id -g)" \
  --cap-drop ALL --security-opt no-new-privileges --cpuset-cpus 8 --memory 3g --pids-limit 96 \
  --tmpfs /tmp:rw,size=256m -w /bench -v "$base:/bench:ro" \
  -v "$PWD/jmax32:/opt/baseline:ro" -v "$PWD/jmax33:/opt/candidate:ro" \
  -v "$julia_home:/opt/julia:ro" -e "CONTAINER_ID=$image_id" \
  -e HOME=/tmp -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 -e MKL_NUM_THREADS=1 \
  -e JULIA_NUM_THREADS=1 -e RAYON_NUM_THREADS=1 -e LC_ALL=C -e PYTHONDONTWRITEBYTECODE=1 \
  "$image_id" python3 measure.py "$@"
