import json
import tempfile
import shutil
import unittest
from pathlib import Path
from track import BASE, score, tally, render


class Coverage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)/'conformance'
        shutil.copytree(BASE, self.base)
        self.results = self.base/'results.json'

    def change(self, **changes):
        self.results.write_text(json.dumps({**json.loads(self.results.read_text()), **changes}))

    def test_totals(self):
        _, _, rows = score(self.base)
        self.assertEqual(len(rows),120)
        self.assertEqual(len({r['id'] for r in rows}),120)
        self.assertEqual(render(self.base),render(self.base))

    def test_reopen(self):
        old = tally(score(self.base)[2])[0]
        self.change(F01={"state":"regressed","reason":"mismatch"})
        self.assertEqual(tally(score(self.base)[2])[0],old-1)

    def test_no_claim_without_evidence(self):
        self.change(X04={"version":"0.1.7","evidence":{}})
        with self.assertRaises(ValueError):score(self.base)

    def test_wrong_release(self):
        self.change(X02={"version":"0.0.0","evidence":{"native.txt":["PASS"]}})
        with self.assertRaises(ValueError):score(self.base)

    def test_early_close(self):
        self.change(X05=json.loads(self.results.read_text())["A01"])
        with self.assertRaises(ValueError):score(self.base)

    def test_changed_evidence(self):
        (self.base/'evidence/0.1.7/native.txt').write_text("")
        with self.assertRaises(ValueError):score(self.base)

    def test_scope_change(self):
        (self.base/'scope-v1.json').write_text("[]")
        with self.assertRaises(ValueError):score(self.base)

if __name__ == "__main__":
    unittest.main()
