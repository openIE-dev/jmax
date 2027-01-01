"""Exercise the scheduler scope on a dedicated thread, including denied requests."""
import ctypes
import os
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
import pair19 as pair


def state():
    a = pair.read(ctypes.CDLL(None))
    return (a.runtime, pair.preserved(a))


class Scheduler(unittest.TestCase):
    def test_unavailable(self):
        with patch.object(pair.sys, 'platform', 'darwin'):
            with pair.interactive() as active:
                self.assertFalse(active)
        with patch.object(pair.ctypes, 'CDLL', return_value=object()):
            with pair.interactive() as active:
                self.assertFalse(active)

    def test_refused(self):
        class Denied:
            def sched_setattr(self, *args):
                return -1
        saved=pair.Attr(size=ctypes.sizeof(pair.Attr),runtime=2800000)
        with patch.object(pair.ctypes,'CDLL',return_value=Denied()), patch.object(pair,'read',return_value=saved):
            with pair.interactive() as active:
                self.assertFalse(active)
            self.assertEqual(saved.runtime,2800000)

    @unittest.skipUnless(sys.platform=='linux','Linux thread scheduler')
    def test_nested_and_exception(self):
        # Older Linux libc builds lack the attribute wrappers, even on recent
        # kernels. Exercise the real fallback before trying to read the slice.
        if not hasattr(ctypes.CDLL(None), "sched_getattr"):
            before = (os.sched_getscheduler(0), os.sched_getaffinity(0), os.getpriority(os.PRIO_PROCESS, 0))
            with self.assertRaisesRegex(ValueError, "client failure"):
                with pair.interactive() as active:
                    self.assertFalse(active)
                    with pair.interactive() as nested:
                        self.assertFalse(nested)
                    raise ValueError("client failure")
            self.assertEqual(before, (os.sched_getscheduler(0), os.sched_getaffinity(0), os.getpriority(os.PRIO_PROCESS, 0)))
            return
        baseline=state()
        def work():
            original=state()
            with self.assertRaisesRegex(ValueError,'client failure'):
                with pair.interactive() as active:
                    if not active:
                        self.skipTest('kernel does not support per-thread slices')
                    self.assertEqual(state(),(100000,original[1]))
                    with pair.interactive() as nested:
                        self.assertFalse(nested)
                    self.assertEqual(state(),(100000,original[1]))
                    raise ValueError('client failure')
            self.assertEqual(state(),original)
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(work).result()
        self.assertEqual(state(),baseline)


if __name__=='__main__':
    unittest.main()
