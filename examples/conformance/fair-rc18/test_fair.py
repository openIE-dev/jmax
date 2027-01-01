"""Verify launch policy independently from measured performance."""
from pathlib import Path
import ctypes
import os
import sys
from unittest import TestCase, main
from unittest.mock import patch
import fair18


def policy():
    lines=Path('/proc/thread-self/sched').read_text().splitlines()
    return {k.strip():int(v) for line in lines if ':' in line
            for k,v in [line.split(':',1)] if k.strip() in ('prio','policy','se.slice')}


class Launch(TestCase):
    def test_fair_priority_and_mask(self):
        # Use a short-lived process for this test. No changes to other tasks.
        before=policy()
        affinity=os.sched_getaffinity(0)
        self.assertTrue(fair18.interactive_slice())
        self.assertEqual(policy(),before | {'se.slice':100000})
        self.assertEqual(affinity,os.sched_getaffinity(0))
        self.assertFalse(fair18.interactive_slice())

    def test_no_api(self):
        with patch.object(ctypes,'CDLL',return_value=object()):
            self.assertFalse(fair18.interactive_slice())

    def test_no_permission(self):
        class Denied:
            def sched_getattr(self,pid,a,size,flags):
                self.called=True
                return -1
        libc=Denied()
        with patch.object(ctypes,'CDLL',return_value=libc):
            self.assertFalse(fair18.interactive_slice())
            self.assertTrue(libc.called)

    def test_keep_nonstandard_settings(self):
        for field,value in [('policy',3),('flags',1),('priority',1),('runtime',50000),('size',48)]:
            class Keep:
                def sched_getattr(self,pid,a,size,flags):
                    a._obj.size=size
                    a._obj.runtime=2800000
                    setattr(a._obj,field,value)
                    return 0
                def sched_setattr(self,*args):
                    raise AssertionError('Nonstandard scheduler changed')
            with patch.object(ctypes,'CDLL',return_value=Keep()):
                self.assertFalse(fair18.interactive_slice())

    def test_only_json_stream(self):
        with patch.object(fair18,'interactive_slice') as request, patch.object(os,'execve') as launch, patch.object(sys,'flags',isolated=True):
            for args in (['--','session','--json'],['--stream','--','mcp'],['--','eval','42']):
                fair18.run_isolated(args)
                request.assert_not_called()
            fair18.run_isolated(['--stream','--','session','--json'])
            request.assert_called_once_with()
            self.assertEqual(launch.call_count,4)
            for call in launch.call_args_list:
                self.assertEqual(call.args[1][1],'--isolate')
                self.assertEqual(call.args[2],{'PATH':'','LANG':'C'})

if __name__=='__main__':
    main()
