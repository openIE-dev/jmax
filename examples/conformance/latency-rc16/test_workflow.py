"""Synthetic collection controls. No commercial or device acceptance."""
import json
from pathlib import Path
import tempfile
import unittest
from workflow import collect, sha

class TestWorkflow(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root=Path(folder.name)
        self.inputs=[self.root/'model.csv',self.root/'observed.csv']
        self.out=self.root/'report'
        for i,p in enumerate(self.inputs):
            p.write_text('quantity,reference_plane,frequency_hz,rbw_hz,value,standard_uncertainty,source_id,calibration_id\n'
                         f's11_abs,test,1000000,0,{.25+i*.25},0.03,fixture{i},dummy\n'
                         f'power_dbm,test,1000000,100,{-50+i},0.1,fixture{i},dummy\n')

    def test_rf(self):
        record=collect('rf',self.out,self.inputs)
        self.assertEqual(record['status'],'requires independent review')
        self.assertEqual(record['sha256'],sha(self.out/'result.json'))
        self.assertEqual(record['inputs'],list(map(sha,self.inputs)))
        rows=json.loads((self.out/'result.json').read_text())
        self.assertEqual(sorted(row['residual'] for row in rows),[.25,1.0])
        with self.assertRaises(FileExistsError):collect('rf',self.out,self.inputs)

    def test_partial(self):
        for p in self.inputs:p.write_text('\n'.join(p.read_text().splitlines()[:2])+'\n')
        with self.assertRaisesRegex(ValueError,'both calibrated'):collect('rf',self.out,self.inputs)
        self.assertFalse((self.out/'receipt.json').exists())

    def test_wrong_binary(self):
        with self.assertRaisesRegex(ValueError,'SM 110'):collect('cuda',self.out,self.inputs[:1])
        self.assertFalse(self.out.exists())

    def test_unexpected_input(self):
        with self.assertRaisesRegex(ValueError,'number'):collect('wolfram',self.out,self.inputs)
        self.assertFalse(self.out.exists())

if __name__=='__main__':unittest.main()
