set -eu
docker run --rm --network none --read-only --cap-drop ALL --security-opt=no-new-privileges --memory=2g --cpus=2 --pids-limit=128 --user 65534:65534 --tmpfs /tmp:rw,exec,nosuid,size=512m -v "$PWD:/study:ro" -w /study python:3.12-slim python3 -B cli_guide.py ./jmax > isolated.json
cmp isolated.json guide.json
echo "CLI guide matches isolated execution"
