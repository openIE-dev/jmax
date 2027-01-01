set -eu
ref=$PWD/ref
(cd examples/conformance/rf-window-v1 && python3 -B compare.py --jmax "$1" --matlab "$ref/rf.csv" > "$ref/jmax-rf.json")
echo PASS rf
(
cd examples/conformance/survival-v1
python3 -B verify.py --native "$ref/native.json" --browser "$ref/browser.json" --R "$ref/r.txt" --Julia "$ref/julia.txt" --Octave "$ref/octave.txt" --MATLAB "$ref/matlab.txt"
)
echo PASS all-numeric
if test -f ref/simulink.csv;then
(cd examples/hybrid && python3 -B check.py sampled sampled.csv sampled-events.csv --simulink "$ref/simulink.csv")
echo PASS feedback
fi
