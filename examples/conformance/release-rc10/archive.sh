set -eu
docker run --pull never --rm --read-only --network none --user 65534:65534 \
 --cap-drop ALL --security-opt no-new-privileges --memory 3g --cpus=2 --pids-limit 128 \
 --tmpfs /tmp:rw,exec,nosuid,size=768m -w /study -v "$PWD:/study:ro" \
 -e HOME=/tmp -e RAYON_NUM_THREADS=1 -e PYTHONDONTWRITEBYTECODE=1 \
 python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 \
 python3 -B archive.py >archive.json
grep -c '"exit": 0' archive.json
