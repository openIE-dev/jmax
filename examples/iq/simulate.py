"""Write a calibrated replay file, or paced, quantized serial frames to stdout."""
import argparse
import json
import math
import time


def capture(quantize):
    dc_i, dc_q, gi, gq, angle = 4, -3, 0.02, 0.012, 10
    skew = math.radians(angle)
    samples = []
    for n in range(256):
        t = math.tau * n / 256
        i = 0.5 * math.cos(-8*t) + 0.08 * math.cos(27*t)
        q = 0.5 * math.sin(-8*t) + 0.08 * math.sin(27*t)
        samples.extend([dc_i + i/gi, dc_q + (q*math.cos(skew) + i*math.sin(skew))/gq])
    if quantize:
        samples = list(map(round, samples))
    else:
        yield dict(schema="jmax.iq.v1", calibration=[dc_i, dc_q, gi, gq, angle])
    for seq in range(26):
        if seq not in (11, 12):
            yield dict(seq=seq, t_us=1700000000000000 + seq*62500, rate_hz=4096, iq=samples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stream", action="store_true", help="emit paced integer frames without a file header")
    args = parser.parse_args()
    start = time.monotonic()
    for row in capture(args.stream):
        if args.stream:
            time.sleep(max(0, start + row["seq"]/16 - time.monotonic()))
        print(json.dumps(row, separators=(",", ":"), allow_nan=False), flush=True)
