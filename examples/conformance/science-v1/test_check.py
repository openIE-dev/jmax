"""Regression tests for the evidence verifier, including a false agreement."""
from copy import deepcopy
import json
import unittest
from check import here,validate

cases=json.loads((here.parents[2]/"conformance/evidence/inventory-v1/controls.json").read_bytes())
record=json.loads((here/"linux-x86_64.json").read_bytes())

class StudyTests(unittest.TestCase):
    def test_missing_control(self):
        report=deepcopy(record)
        del report["native"]["cross"]
        with self.assertRaises(ValueError):
            validate(cases,report)

    def test_incorrect_energy_in_both_engines(self):
        report=deepcopy(record)
        for mode in ("browser","native"):
            report[mode]["receiver"][0]=12.5
        with self.assertRaises(ValueError):
            validate(cases,report)

    def test_corrupt_result(self):
        for value in (None, True, float("nan"), [4], 1):
            report=deepcopy(record)
            report["native"]["clamp"]=value
            with self.assertRaises(ValueError):
                validate(cases,report)

if __name__=="__main__":
    unittest.main()
