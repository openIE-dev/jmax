"""Compare a JMax scope CSV with the exact solution for an unedited example."""
import argparse
import csv
import math
from pathlib import Path

# Each reference uses the scope's display unit. Time is in seconds.
CASES = {
    'solar': (['b4', 'b5'], 240, 60.,
              lambda t: [(360 + 98.4*max(0, t-10))/3600, 98.4 if t >= 10 else 0]),
    'loop': (['b5'], 200, 10., lambda t: [3 - math.exp(-0.8*t)]),
    'custom': (['b4'], 80, 10., lambda t: [(2 + 0.4*t)/3.6]),
}


def check(name, file):
    scopes, steps, duration, reference = CASES[name]
    with file.open(encoding='utf-8', newline='') as src:
        header, *rows = csv.reader(src)
    if header != ['time_s', *scopes] or len(rows) != steps+1:
        raise ValueError('Incorrect scope columns or row count')
    peak = 0.
    for index, row in enumerate(rows):
        expected_t = duration * index / steps
        t, *values = map(float, row)
        if (len(values) != len(scopes) or not all(map(math.isfinite, [t, *values]))
                or abs(t - expected_t) > 1e-11):
            raise ValueError(f'Invalid row at sample {index}')
        error = max(abs(y-ref) for y, ref in zip(values, reference(expected_t)))
        if error > (1e-8 if name == 'loop' else 1e-10):
            raise ValueError(f'Sample {index} differs by {error}')
        peak = max(peak, error)
    print(f'PASS {name} {len(rows)} time points, {len(scopes)} scopes, max error {peak:.9g}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', choices=CASES)
    parser.add_argument('csv', type=Path)
    args = parser.parse_args()
    check(args.model, args.csv)
