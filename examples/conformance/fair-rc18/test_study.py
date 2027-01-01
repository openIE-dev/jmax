"""Synthetic controls only. Never write a participant record."""
from pathlib import Path
import json
import tempfile
import unittest
from study_review import replay,source


class Review(unittest.TestCase):
    def test_controls(self):
        for kind,book,n in [('scientist',source/'observer/control.jmnb',7),
                            ('engineer',source.parent/'engineer-v1/reference.jmnb',11)]:
            result=replay(kind,book)
            self.assertTrue(result['numeric_match'])
            self.assertEqual(result['positions'],n)
            self.assertEqual(result['review'],'independent review required')
            print(json.dumps(result,sort_keys=True))

    def test_wrong_result(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'control.jmnb'
            path.write_text((source/'observer/control.jmnb').read_text().replace('100.0*','-100.0*'))
            self.assertEqual(replay('scientist',path)['mismatch'],[7])
            self.assertEqual(replay('engineer',path)['status'],'unexpected result shape')

    def test_private(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'control.jmnb'
            path.write_text((source/'observer/control.jmnb').read_text().replace('Observer control only','clientSecret=PRIVATE_SENTINEL'))
            result=replay('scientist',path)
            self.assertFalse(result['numeric_match'])
            self.assertNotIn('PRIVATE_SENTINEL',json.dumps(result))

    def test_empty(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'empty.jmnb'
            path.touch()
            with self.assertRaises(ValueError):
                replay('scientist',path)


if __name__=='__main__':
    unittest.main()
