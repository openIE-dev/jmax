set -eu
umask 077
for tier in 2 0; do
 mkdir -p "tier$tier"
 for study in original confirm fresh; do
   uptime
   python3 -B continuous.py "$study" "$tier"
   python3 -B score.py "$study"?.json
   mv "$study"*.json "tier$tier/"
 done
done
uptime
