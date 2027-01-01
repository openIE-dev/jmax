import unittest
from unittest.mock import patch
import placement as p

class Selection(unittest.TestCase):
    def test_counter_boundaries(self):
        for b in [(1,1),(0,0),(2,0),(2,3)]:
            self.assertIsNone(p.fraction((1,1),b))
        self.assertEqual(p.fraction((3,1),(7,2)),.75)
    def test_sibling(self):
        samples = [{0:0,1:1,2:.2,3:0}]*2
        self.assertEqual(p.rank({0,2},samples,{0:{0,1},2:{2,3}}),2)
    def test_hotplug(self):
        self.assertEqual(p.rank({0,1},[{0:0,1:.5},{1:.5}],{0:{0},1:{1}}),1)
    def test_missing(self):
        self.assertIsNone(p.rank({7},[{},{}],{7:{7}}))
    def test_saturated(self):
        self.assertIsNone(p.rank({1,2},[{1:1,2:1}]*2,{1:{1},2:{2}}))
    def test_single(self):
        with patch.object(p.os,'sched_getaffinity',return_value={4}),patch.object(p,'read',side_effect=AssertionError):
            self.assertEqual(p.choose(),(None,[]))
    def test_denied(self):
        with patch.object(p.os,'sched_getaffinity',return_value={0,4}),patch.object(p,'read',side_effect=OSError):
            self.assertEqual(p.choose(),(None,[]))
    def test_mask_reduction(self):
        with patch.object(p.os,'sched_getaffinity',side_effect=[{0,1},{1}]),patch.object(p.time,'sleep'), \
             patch.object(p,'read',side_effect=[{0:(0,0),1:(0,0)},{0:(2,2),1:(2,1)},{0:(4,4),1:(4,2)}]):
            self.assertEqual(p.choose()[0],1)

if __name__=='__main__':
    unittest.main()
