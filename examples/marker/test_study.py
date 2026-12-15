from copy import deepcopy
from pathlib import Path
import json
import sys
import unittest
from study import HERE, study, verify_sources


class Cases(unittest.TestCase):
    def setUp(self):
        self.ref = json.loads((HERE/'reference.json').read_text())
        self.data = archive.read_bytes()

    def test_changed_archive(self):
        with self.assertRaisesRegex(AssertionError,'archive'):
            verify_sources(self.ref, self.data[:100])

    def test_wrong_mesh(self):
        self.ref['geometry']['meshSha256'] = 'f'*64
        with self.assertRaisesRegex(AssertionError,'housing'):
            verify_sources(self.ref, self.data)

    def test_wrong_drawing(self):
        self.ref['geometry']['dimensionsMm'][1] += 1
        with self.assertRaises(AssertionError):
            verify_sources(self.ref, self.data)

    def test_duplicate_assembly(self):
        self.ref['parts'][3] = deepcopy(self.ref['parts'][2])
        with self.assertRaises(AssertionError):
            study(self.ref)


if __name__ == '__main__':
    archive = Path(sys.argv.pop())
    unittest.main()
