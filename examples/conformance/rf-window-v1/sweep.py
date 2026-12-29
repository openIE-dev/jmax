"""Find sampled return-loss intervals for a passive one-port using JMax Touchstone import."""
import argparse
from pathlib import Path
import json
import math
import subprocess


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def intervals(hz, magnitude, threshold):
    """Interpolate in linear |S11|. A sweep endpoint is a limit, not a crossing."""
    require(len(hz) == len(magnitude) >= 2, "Need two or more observations")
    require(all(math.isfinite(f) and f > 0 for f in hz)
            and all(a < b for a,b in zip(hz,hz[1:])), "Invalid frequency grid")
    require(all(math.isfinite(v) and v >= 0 for v in magnitude), "Invalid reflection")
    result = []
    start = hz[0] if magnitude[0] <= threshold else None
    def close(end, right):
        left = start == hz[0] and magnitude[0] < threshold
        result.append(dict(low_hz=start, high_hz=end, left_limited=left,
                           right_limited=right, observed_span_hz=end-start,
                           bandwidth_hz=None if left or right else end-start))
    for i,(a,b) in enumerate(zip(magnitude,magnitude[1:])):
        if (a <= threshold) == (b <= threshold):
            continue
        crossing = hz[i] + (hz[i+1]-hz[i])*((threshold-a)/(b-a))
        if b <= threshold:
            start = crossing
        else:
            close(crossing,False)
            start = None
    if start is not None:
        close(hz[-1],magnitude[-1] < threshold)
    return result


def analyze(packet, nominal, tolerance, return_loss):
    require(packet["ports"] == 1 and len(packet["s"]) == 1, "Supply a one-port file")
    hz = packet["frequency_hz"]
    z0, = packet["references"]
    require(math.isfinite(z0) and z0 > 0, "Invalid reference impedance")
    require(math.isfinite(nominal+tolerance) and nominal >= tolerance >= 0, "Invalid series resistance range")
    require(0 < return_loss <= 300, "Return loss must be between 0 and 300 dB")
    threshold = 10**(-return_loss/20)
    g = [complex(a,b) for a,b in packet["s"][0]]
    require(len(g) == len(hz) and all(abs(x) <= 1+1e-12 for x in g), "Expected passive reflection data")
    results = []
    ratios = []
    for r in sorted({nominal-tolerance, nominal, nominal+tolerance}):
        # Normalized resistance, evaluated directly in reflection coordinates
        # so the open-circuit point remains defined.
        k = r / z0
        require(math.isfinite(k), "Resistance ratio out of range")
        mag = [abs((2*x+k*(1-x))/(2+k*(1-x))) for x in g]
        bands = intervals(hz,mag,threshold)
        ratios.append(mag)
        best = min(range(len(hz)),key=mag.__getitem__)
        results.append(dict(ohms=r, min_gamma=mag[best], minimum_at_hz=hz[best], bands=bands))
    # Intersect actual interpolated intervals, not an interpolation of the
    # pointwise maximum. The limiting corner may change between samples.
    common = [(b["low_hz"],b["high_hz"]) for b in results[0]["bands"]]
    for corner in results[1:]:
        partial = []
        j = 0
        for lo,hi in common:
            while j < len(corner["bands"]) and corner["bands"][j]["high_hz"] < lo:
                j += 1
            p = j
            while p < len(corner["bands"]) and corner["bands"][p]["low_hz"] <= hi:
                b = corner["bands"][p]
                partial.append((max(lo,b["low_hz"]),min(hi,b["high_hz"])))
                p += 1
        common = partial
    return dict(reference_ohms=z0, return_loss_db=return_loss, samples=len(hz),
                largest_step_hz=max(b-a for a,b in zip(hz,hz[1:])), scenarios=results,
                common_observed_hz=common, frequency_hz=hz, magnitudes=ratios,
                interpretation="Linear interpolation between samples. Common spans cover only the tested resistances. A series resistor dissipates power.")


def sweep(exe, path, nominal, tolerance, return_loss):
    packet = json.loads(subprocess.check_output([exe, "touchstone", path, "--json"],timeout=30))
    return analyze(packet,nominal,tolerance,return_loss)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input",type=Path)
    ap.add_argument("--jmax",required=True)
    ap.add_argument("--ohms",type=float,default=0)
    ap.add_argument("--tolerance-ohms",type=float,default=0)
    ap.add_argument("--return-loss-db",type=float,default=10)
    args = ap.parse_args()
    try:
        result = sweep(args.jmax,args.input,args.ohms,args.tolerance_ohms,args.return_loss_db)
        print(json.dumps(result,indent=2,allow_nan=False))
    except (OSError, ValueError, subprocess.SubprocessError, ArithmeticError) as exc:
        ap.error(str(exc))
