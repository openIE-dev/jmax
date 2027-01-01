import tempfile
from pathlib import Path
from unittest import TestCase, main, mock
import workflows as w

class Tests(TestCase):
    def test_unverified(self):
        self.assertEqual([r['status'] for r in w.inspect(w.root,{}).values()],['pending']*4)
    def test_review_does_not_grant_credit(self):
        with mock.patch.object(w,'review',return_value={'workflow':'rf','checked':'test'}):
            self.assertEqual(w.inspect(w.root,{'rf':['out','a','b']})['rf']['status'],'awaiting independent review')
            with self.assertRaises(ValueError):
                w.inspect(w.root,{'windows':['out']})
    def test_changed_or_duplicated(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo=Path(tmp)
            for name in [*w.docs.values(),'conformance/evidence/session-rc15/catalog.csv']:
                p=repo/name
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes((w.root/name).read_bytes())
            p=repo/w.docs['rf']
            original=p.read_text()
            for doc in ['',original+'\n'+original]:
                p.write_text(doc)
                self.assertEqual(w.inventory(repo)['rf']['status'],'document changed')
                with self.assertRaises(ValueError):
                    w.inspect(repo,{'rf':['out','a','b']})

if __name__=='__main__': main()
