import unittest
from pool import shortlist,queues


class Pool(unittest.TestCase):
    def test_unknown_data(self):
        self.assertEqual(queues('version 42\ncpu0 0 0 0 0 0 0 10 7 1'),{})
        self.assertEqual(queues('version 17\ncpu0'),{})
        self.assertEqual(queues('version 17\ncpu3 0 0 0 0 0 0 10 7 1'),{3:7})

    def test_rolling_wait(self):
        cpus={0,1,2,3}
        samples=[(0,{i:0 for i in cpus}),(10,{0:1,1:9,2:14,3:2}),(20,{0:2,1:18,2:14,3:3})]
        self.assertEqual(shortlist(cpus,samples),{0,2,3})
        self.assertEqual(shortlist(cpus,samples[:-1]),cpus)
        self.assertEqual(shortlist(cpus,samples[::-1]),cpus)
        self.assertEqual(shortlist(cpus|{4},samples),cpus|{4})
        self.assertEqual(shortlist({1,2},samples),{1,2})


if __name__=='__main__':unittest.main()
