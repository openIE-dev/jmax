"""Exercise the export checker with synthetic packets, without a kernel."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from check_wolfram import compare

REF = json.loads(Path(__file__).with_name("reference.json").read_text())


class TestExport(unittest.TestCase):
    def test_comparison(self):
        data = dict(version="fixture", system="fixture", conditional="fixture",
                    piecewise="fixture", cases=[dict(r, exact=r.get("exact")) for r in REF["cases"]])
        compare(REF, data)
        for key, bad in [("coefficient","2"), ("center","0"), ("exponent",2),
                         ("exact","2"), ("status","divergent")]:
            changed = deepcopy(data)
            changed["cases"][0][key] = bad
            with self.assertRaises(ValueError):
                compare(REF, changed)
        for edit in [lambda d: d.pop("version"), lambda d: d["cases"].pop(),
                     lambda d: d["cases"][-1].update(exact="0")]:
            changed = deepcopy(data)
            edit(changed)
            with self.assertRaises(ValueError):
                compare(REF, changed)


if __name__ == "__main__":
    unittest.main()
