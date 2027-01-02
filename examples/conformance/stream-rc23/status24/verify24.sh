set -eu
cd dist
sha256sum -c SHA256SUMS
ssh-keygen -Y verify -f ../allowed_signers -I jmax-build -n jmax-build -s SHA256SUMS.sig < SHA256SUMS
cp ../entry_cases.json ../guard.py .
python3 -B guard.py jmax-*.tar
export HOME="$(mktemp -d)"
trap 'rm -rf "$HOME"' EXIT
python3 -I install.py install jmax-*.tar
python3 -I install.py run -- eval "6*7" | grep -Fx 'I64(42)'
python3 -I install.py rollback ../jmax-0.1.33-*.tar.gz
"$HOME/.local/share/jmax-status-lab/jmax" --version | grep -x "jmax 0.1.33"
test ! -e "$HOME/.local/share/jmax-preview"
python3 -I install.py install jmax-*.tar
python3 -I install.py run -- eval "7*8" | grep -Fx 'I64(56)'

cp ../worker24.py .
ssh-keygen -Y verify -f ../allowed_signers -I jmax-build -n jmax-build -s ../worker24.py.sig <worker24.py
printf '%s\n' '{"op":"replace","source":"6*7"}' | python3 -I worker24.py run --stream -- session --json | python3 -B -c 'import sys,json; r=json.load(sys.stdin); assert r["ok"] and r["result"]["numeric"]==42; print("Worker reply 42")'
