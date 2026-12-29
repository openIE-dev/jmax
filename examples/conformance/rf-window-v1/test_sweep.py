import unittest
from sweep import analyze, intervals


class Sweep(unittest.TestCase):
    def test_irregular_split_and_truncated(self):
        a,b,c = intervals([1,3,6,10,12,20,30], [0,1,0,0,1,1,0],0.5)
        self.assertTrue(a["left_limited"])
        self.assertIsNone(a["bandwidth_hz"])
        self.assertEqual((b["low_hz"],b["high_hz"],b["bandwidth_hz"]),(4.5,11,6.5))
        self.assertTrue(c["right_limited"])
        self.assertIsNone(c["bandwidth_hz"])

    def test_exact_touch_and_plateau(self):
        self.assertEqual(intervals([1,2,3],[1,0.5,1],0.5)[0]["bandwidth_hz"],0)
        self.assertEqual(intervals([1,2,3,4],[1,0.5,0.5,1],0.5)[0]["bandwidth_hz"],1)
        self.assertEqual(intervals([1,2],[1,1],0.5),[])
        self.assertIsNone(intervals([1,2],[0,0],0.5)[0]["bandwidth_hz"])

    def test_open_short_and_matched(self):
        p = dict(ports=1,references=[75],frequency_hz=[1,2,3],s=[[[1,0],[-1,0],[0,0]]])
        data = analyze(p,75,0,10)
        self.assertEqual(data["magnitudes"][0],[1.,0.,1/3])
        self.assertEqual(len(data["common_observed_hz"]),1)

    def test_bad_inputs(self):
        p = dict(ports=1,references=[50],frequency_hz=[1,2],s=[[[0,0],[0,0]]])
        for settings in [(-1,1,10),(0,1,10),(0,0,0),(0,0,float("nan"))]:
            with self.assertRaises(ValueError): analyze(p,*settings)
        for bad in [dict(ports=2),dict(references=[0]),dict(frequency_hz=[1,1]),
                    dict(s=[[[2,0],[0,0]]]),dict(frequency_hz=[1,float("inf")])]:
            with self.assertRaises(ValueError): analyze(p|bad,0,0,10)
