"""Private session intake controls. Synthetic examples never confer study credit."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
from observations import SHEETS, CONTROLS, digest, summarize


class Intake(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        base = Path(scratch.name)
        self.sheet, self.first, self.revision = (base / name for name in ("sheet.csv","one","two"))
        self.first.write_bytes(b"first fixture")
        self.revision.write_bytes(b"revised fixture")

    def sheet_for(self, role, **fields):
        with (SHEETS / (role+".csv")).open() as f:
            names = next(csv.reader(f))
        row = dict.fromkeys(names, "")
        row.update(participant_code="private-code", prior_experience="reported", consent_scope="private",
                   os="test", jmax_version="test", kernel_sha256="a"*64, task="task",
                   start_utc="2027-01-01T00:00:00Z",end_utc="2027-01-01T00:00:10Z",
                   active_seconds="8", unassisted_or_assisted="assisted", outcome="blocked",
                   help_received="private-help", failure_point="private-failure",
                   first_submission_hash=digest(self.first),reviewer_notes="private-text")
        row.update(fields)
        with self.sheet.open("w",newline="") as f:
            writer = csv.DictWriter(f, names)
            writer.writeheader()
            writer.writerow(row)

    def test_private_summary(self):
        for role in ("scientist","engineer"):
            self.sheet_for(role, correction_hash=digest(self.revision))
            result = summarize(role,self.sheet,self.first,self.revision)
            self.assertNotIn("private-",json.dumps(result))
            self.assertEqual(result["status"], "interviewer review required")
            self.assertEqual(result["active_seconds"],8)
            self.assertEqual(result["steps_with_failure_notes"],1)

    def test_refuse_controls(self):
        for role, control in zip(("scientist","engineer"),CONTROLS):
            self.sheet_for(role, first_submission_hash=digest(control))
            with self.assertRaisesRegex(ValueError,"Control"):
                summarize(role,self.sheet,control)
            with self.assertRaisesRegex(ValueError,"Blank"):
                summarize(role,SHEETS/(role+".csv"),self.first)

    def test_bad_timing_or_artifact(self):
        for fields in (dict(active_seconds="NaN"),dict(active_seconds="11"),
                       dict(first_submission_hash=digest(self.revision)),
                       dict(correction_hash=digest(self.revision)),dict(consent_scope="")):
            self.sheet_for("engineer",**fields)
            with self.assertRaises(ValueError):
                summarize("engineer",self.sheet,self.first)


if __name__ == "__main__":
    unittest.main()
