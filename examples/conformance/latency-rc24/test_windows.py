"""Regression tests use synthetic timings only, separated from the signed packets."""
import unittest

from compare_windows import base, previous, summarize
from continuity import close


def controls():
    return [dict(location=list(k),before=v['ratio'],ratio=1.30,plain=1.31,votes=6)
            for k,v in previous(base).items()]


class IdentityChecks(unittest.TestCase):
    def test_exact_threshold(self):
        summary=summarize(controls())
        for p,weight in [('tier0',15),('tier2',2)]:
            self.assertEqual(summary[p], dict(passed=648,default=0,cleared=weight,
                repeated=0,new=0,pending=0,prior_pending=0,qualified=True))

    def test_moving_a_miss_never_qualifies(self):
        rows=controls()
        for name in ['tier0','tier2']:
            for older in (True,False):
                sample=next(r for r in rows if r['location'][0]==name and (r['before']>1.30)==older)
                sample.update(ratio=1.31,votes=5)
            level=summarize(rows)[name]
            self.assertFalse(level['qualified'])
            self.assertEqual((level['repeated'],level['new'],level['passed']),(1,1,646))

    def test_missing_measurement(self):
        rows=controls()
        for r in rows:
            if r['location'][2]=='linux2':
                for field in ('ratio','votes','plain'):
                    r.pop(field)
        for level in summarize(rows).values():
            self.assertFalse(level['qualified'])
            self.assertEqual(level['pending'],324)
            self.assertEqual(level['passed'],324)

    def test_repeated_or_substituted(self):
        rows=controls()
        rows[1]['location']=rows[0]['location']
        with self.assertRaises(ValueError):
            summarize(rows)
        rows=controls()
        rows[0]['location'][-1]=77
        with self.assertRaises(ValueError):
            summarize(rows)

    def test_disagreeing_majority(self):
        rows=controls()
        rows[0]['votes']=5
        with self.assertRaises(ValueError):
            summarize(rows)

    def test_nonfinite_and_boolean(self):
        self.assertFalse(close(False,0))
        self.assertFalse(close([1,float("inf")],[1,float("inf")]))
        self.assertFalse(close([1],[1,2]))


if __name__=='__main__':
    unittest.main()
