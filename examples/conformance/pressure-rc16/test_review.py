from pathlib import Path
import tempfile, json, unittest, sys
from review import review, digest, decode, BASE, DEV
sys.path.insert(0,str(BASE/'latency-rc16'))
from workflow import collect


class Receipts(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp=Path(d.name)
        self.out=self.tmp/'reports'

    def test_rf_change_after_collection(self):
        paths=[self.tmp/'pred.csv',self.tmp/'obs.csv']
        for n,p in enumerate(paths):
            p.write_text((BASE/'rf-window-v1/template.csv').read_text().strip()+'\n'+
                f's11_abs,A,10000000,0,0.{n},0.01,test{n},cal\n'+
                f'power_dbm,B,20000000,100,{-10+n},0.2,test{n},cal\n')
        collect('rf',self.out,paths)
        self.assertEqual(review(self.out,paths)['workflow'],'rf')
        with self.assertRaisesRegex(ValueError,'input checksum'):review(self.out,paths[::-1])
        data=self.out/'result.json'
        wrong=json.loads(data.read_text())
        wrong[0]['residual']=999
        data.write_text(json.dumps(wrong))
        with self.assertRaisesRegex(ValueError,'result checksum'):review(self.out,paths)
        p=self.out/'receipt.json'
        r=json.loads(p.read_text())
        p.write_text(json.dumps(dict(r,sha256=digest(data))))
        with self.assertRaisesRegex(ValueError,'residuals'):review(self.out,paths)

    def test_reject_duplicate(self):
        with self.assertRaisesRegex(ValueError,'duplicate'):decode('{"id":1,"id":2}')

    def test_wrong_platform(self):
        self.out.mkdir()
        p=self.out/'result.json'
        p.write_text('{}')
        for kind in ('windows','cuda'):
            inputs=[] if kind=='windows' else [p]
            (self.out/'receipt.json').write_text(json.dumps(dict(workflow=kind,file=p.name,
                system='Darwin',architecture='arm64',status='requires independent review',
                inputs=[digest(x) for x in inputs],sha256=digest(p),utc='2027-01-01T00:00:00+00:00')))
            with self.assertRaises(ValueError):review(self.out,inputs)


if __name__=='__main__':unittest.main()
