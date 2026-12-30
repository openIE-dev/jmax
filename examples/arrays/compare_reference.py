"""Check every value and shape, recording interpreter versions separately."""
from pathlib import Path
import re, sys

def compare(expected, actual):
    baseline, result = (Path(p).read_text().splitlines() for p in (expected, actual))
    if len(baseline) != len(result) or not baseline:
        raise ValueError("Reference length mismatch")
    versions = 0
    for line, (stored, observed) in enumerate(zip(baseline, result), 1):
        header = re.fullmatch(r"(Julia|GNU Octave) [0-9]+\.[0-9]+\.[0-9]+", stored)
        if header:
            if not re.fullmatch(re.escape(header[1]) + r" [0-9]+\.[0-9]+\.[0-9]+", observed):
                raise ValueError(f"Interpreter header mismatch at line {line}")
            print(f"Recorded with {stored}, replayed with {observed}")
            versions += 1
        elif stored != observed:
            raise ValueError(f"Reference data mismatch at line {line}")
    if not versions or versions == len(result):
        raise ValueError("Expected both interpreter and data records")
    print(f"PASS {len(result) - versions} data records")

if __name__ == "__main__":
    compare(*sys.argv[1:])
