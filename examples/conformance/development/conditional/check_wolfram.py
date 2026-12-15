"""Compare a separate native Wolfram Language export with the exact reference."""
from fractions import Fraction
import json
from pathlib import Path
import sys


def compare(expected, output):
    if not all(isinstance(output.get(k), str) and output[k].strip()
               for k in ("version", "system", "piecewise", "conditional")):
        raise ValueError("missing kernel metadata or symbolic expressions")
    if len(output["cases"]) != 30 or len(expected["cases"]) != 30:
        raise ValueError("incomplete study")
    for i, (ref, row) in enumerate(zip(expected["cases"], output["cases"])):
        for name in ("status", "exponent", "coefficient", "center"):
            if row[name] != ref[name]:
                raise ValueError(f"case {i} differs at {name}")
        if ref["status"] == "finite":
            if Fraction(row["exact"]) != Fraction(ref["exact"]):
                raise ValueError(f"wrong exact value in case {i}")
        elif row["exact"] is not None:
            raise ValueError(f"unexpected finite answer in case {i}")


if __name__ == "__main__":
    result = json.loads(Path(sys.argv[1]).read_text())
    compare(json.loads(Path(__file__).with_name("reference.json").read_text()), result)
    print("Matched 30 exported pulse cases", result["version"], result["system"])
