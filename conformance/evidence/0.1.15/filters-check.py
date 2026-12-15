"""Replay an editable JMax study against independent SciPy signal routines."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import scipy
from scipy import signal as sp

if not __debug__:
    raise SystemExit("Run without -O to keep comparison checks enabled.")

def reference():
    hz = np.arange(65)
    h = sp.firwin(18, 28.8, fs=192, window="hamming")
    b, a = sp.butter(2, 28.8, fs=192)
    fir = dict(win=sp.windows.hamming(18), taps=h)
    iir = dict(num=b, den=a)
    for row, num, den, delay in [(fir, h, [1.], "bdelay"), (iir, b, a, "delay")]:
        _, response = sp.freqz(num, den, worN=hz, fs=192)
        _, gd = sp.group_delay((num, den), w=hz, fs=192)
        assert np.min(abs(response)) > 1e-6  # exclude phase singularities
        row.update(hz=hz, mag=abs(response), phase=np.angle(response))
        row[delay] = gd
    t = np.arange(64) / 64
    x = .25 + np.sin(2*np.pi*6.25*t) + .3*np.cos(2*np.pi*23*t)
    window = sp.windows.hann(64)
    f, density = sp.periodogram(x, fs=64, window=window, detrend=False, scaling="density")
    power = np.dot(window*x, window*x) / np.dot(window, window)
    spectrum = dict(samples=x, hannwin=window, hz=f, density=density)
    y = sp.upfirdn(3*h, x, up=3, down=2)
    rate = dict(samples=x, taps=h, up=sp.upfirdn([1.], x, up=3),
                filtered=sp.upfirdn(3*h, x, up=3), output=y, seconds=np.arange(y.size)/96)
    return [(fir, "hz", "mag", fir["bdelay"][::8]), (iir, "hz", "delay", iir["phase"][::8]),
            (spectrum, "hz", "density", power), (rate, "seconds", "output", y[::10])]

def compare(got, expected, phase=False):
    data = np.asarray(got, dtype=float)
    assert data.shape == np.shape(expected) and np.isfinite(data).all()
    delta = data - expected
    if phase:
        delta = np.angle(np.exp(1j*delta))
    error = float(np.max(abs(delta)))
    assert error < 1e-8, error
    return error

def run(executable, book, mode):
    flags = ["--fresh"] if mode == "fresh" else []
    output = subprocess.check_output([executable, "notebook", book, "--json", *flags], timeout=60)
    rows = [json.loads(line) for line in output.splitlines()]
    assert [r["cell"] for r in rows] == [3,5,7,9]
    for name, row, (targets, x, y, result) in zip(("fir","iir","psd","rate"), rows, reference()):
        values = {v["name"]: v["numeric"] for v in row["variables"]}
        for field, expected in targets.items():
            actual = values[field]
            err = compare(actual, expected, field == "phase")
            print("VECTOR", mode, name, field, len(expected), err,
                  json.dumps(actual, separators=(",",":")), json.dumps(expected.tolist(), separators=(",",":")))
            changed = list(actual)
            changed[-1] += 0.0001
            try:
                compare(changed, expected, field == "phase")
            except AssertionError:
                pass
            else:
                raise AssertionError(f"Accepted changed {name}.{field}")
        fig, = row["figures"]
        xs, ys = fig["data"]
        errors = [compare(xs, targets[x]), compare(ys, targets[y]),
                  compare(row["result"]["numeric"], result, name=="iir")]
        print("OUTPUT", mode, name, *errors)
    print("PASS", mode, "22 vectors, 4 plots, 4 results and 22 alterations rejected")

if __name__ == "__main__":
    binary = Path(sys.argv[1]).resolve()
    book = Path(__file__).with_name("filters.jmnb")
    for label, source in [("JMax",binary), ("Notebook",book), ("Reference",Path(__file__))]:
        print(label, "SHA256", sha256(source.read_bytes()).hexdigest())
    print("SciPy",scipy.__version__,"NumPy",np.__version__)
    for mode in ("fresh","incremental"):
        run(binary, book, mode)
