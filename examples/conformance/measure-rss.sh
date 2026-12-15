#!/usr/bin/env bash
set -eu
binary="$PWD/jmax"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
for n in 1000 1000000;do
 echo "sum(x for x in 1..=$n)" > g.jm
 printf "let s = 0\nfor i in 1..=$n:\n  s += i\ns\n" > i.jm
 echo "[i for i in 1..=$n if i % 100000 == 0]" > c.jm
 for mode in g i c; do
   /usr/bin/time -o peak -f '%M' "$binary" run "$mode.jm" > result
   echo "$mode $n $(cat peak) $(cat result)"
 done
done
