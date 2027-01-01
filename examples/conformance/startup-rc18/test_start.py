"""CPU choices must be temporary and verification mandatory on every path."""
import os
import unittest
from unittest.mock import Mock,patch
import start18 as start

class Start(unittest.TestCase):
    def test_physical_restore_and_failed_verification(self):
        before=os.sched_getaffinity(0)
        self.assertGreater(len(before),1)
        cpu=max(before)
        observed=[]
        def verify():
            observed.append(os.sched_getaffinity(0))
        with patch.object(start,'choose',return_value=(cpu,[])):
            self.assertEqual(start.start_on_preferred_cpu(verify),cpu)
            self.assertEqual(observed,[{cpu}])
            self.assertEqual(os.sched_getaffinity(0),before)
            with self.assertRaisesRegex(ValueError,'checksum'):
                start.start_on_preferred_cpu(Mock(side_effect=ValueError('checksum')))
            self.assertEqual(os.sched_getaffinity(0),before)

    def test_singleton(self):
        with patch.object(start.os,'sched_getaffinity',return_value={3}),patch.object(start.os,'sched_setaffinity') as affinity:
            verify=Mock()
            self.assertIsNone(start.start_on_preferred_cpu(verify))
            verify.assert_called_once_with()
            affinity.assert_not_called()

    def test_missing_counters(self):
        with patch.object(start,'read',side_effect=OSError),patch.object(start.os,'sched_setaffinity') as affinity:
            verify=Mock()
            self.assertIsNone(start.start_on_preferred_cpu(verify))
            verify.assert_called_once_with()
            affinity.assert_not_called()

    def test_changed_policy(self):
        with patch.object(start,'choose',return_value=(1,[])),patch.object(start.os,'sched_getaffinity',side_effect=[{1,3},{3}]),patch.object(start.os,'sched_setaffinity') as affinity:
            verify=Mock()
            self.assertIsNone(start.start_on_preferred_cpu(verify))
            affinity.assert_not_called()
            verify.assert_called_once_with()

    def test_denied(self):
        with patch.object(start,'choose',return_value=(1,[])),patch.object(start.os,'sched_getaffinity',return_value={1,3}),patch.object(start.os,'sched_setaffinity',side_effect=PermissionError):
            verify=Mock()
            self.assertIsNone(start.start_on_preferred_cpu(verify))
            verify.assert_called_once_with()

    def test_incomplete_restore_stops_before_exec(self):
        with patch.object(start,'choose',return_value=(1,[])),patch.object(start.os,'sched_getaffinity',side_effect=[{1,3},{1,3},{1},{1}]),patch.object(start.os,'sched_setaffinity'):
            with self.assertRaisesRegex(SystemExit,'restore'):
                start.start_on_preferred_cpu(lambda:None)

    def test_no_selection_on_saturation(self):
        self.assertIsNone(start.rank({0,1},[{0:1,1:1}]*2,{0:{0},1:{1}}))

    def test_verified_exec(self):
        # Use real load samples and the actual checksum path. Intercept only exec.
        before=os.sched_getaffinity(0)
        original=start.hashlib.sha256
        masks=[]
        def observe(buf):
            masks.append(os.sched_getaffinity(0))
            return original(buf)
        with patch.object(start.hashlib,'sha256',observe),patch.object(start.os,'execve') as execute,patch.object(start.sys,'flags',isolated=True):
            for i in range(12):
                start.run_isolated(['--stream','--','session','--json'])
                self.assertEqual(os.sched_getaffinity(0),before)
                self.assertEqual(execute.call_args.args[2],{'PATH':'','LANG':'C'})
            self.assertEqual(execute.call_count,12)
        self.assertEqual(len(masks),12)
        self.assertTrue(all(m==before or len(m)==1 and m<=before for m in masks))
        print('Selected for verification',sum(len(m)==1 for m in masks),'of 12, restored 12 of 12')

if __name__=='__main__':
    unittest.main()
