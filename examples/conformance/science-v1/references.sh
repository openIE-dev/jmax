set -eu
docker run --pull never --rm --network none --read-only --tmpfs /tmp:rw,exec,size=512m --cpus=2 --memory=3g --user "$(id -u):$(id -g)" -e HOME=/tmp -e OPENBLAS_NUM_THREADS=1 -v "$PWD:/case:ro" -v "$JULIA_ROOT:/opt/julia:ro" -w /case "$IMAGE" sh -ec 'export PATH=/opt/julia/bin:$PATH; octave-cli -qf --no-history receiver.m; Rscript --vanilla receiver.R; julia --startup-file=no receiver.jl'
