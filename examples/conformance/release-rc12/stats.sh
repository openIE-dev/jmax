set -eu
jmax --version
jmax run examples/statistics/stats.jm
cd examples/statistics
jmax stats g1.txt
jmax ttest g1.txt g2.txt
jmax anova g1.txt g2.txt g3.txt
cd ../..
study=examples/conformance/performance
raw=conformance/evidence/performance-0.1.33/raw.json
python3 "$study/test_gate.py"
python3 "$study/gate.py" "$raw"
python3 "$study/challenge.py" "$raw"
d=$(mktemp -d)
cd "$d"
jmax eval 'integrate(exp(a*x),x,0,oo)'
jmax eval 'integrate(x^2*exp(-abs(x-3)),x,-oo,oo)'
jmax eval --digits 80 'integrate(abs(t-b)^2*exp(a*abs(t-b)),t,-oo,oo)' > integral.json
jmax replay-integral integral.json --expect 'integrate(abs(t-b)^2*exp(a*abs(t-b)),t,-oo,oo)'
echo "PASS statistics, historical performance gate and integral replay"
