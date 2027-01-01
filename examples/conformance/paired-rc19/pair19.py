"""Optional short, reversible Linux time slice for a dedicated JSON client thread."""
from contextlib import contextmanager
import ctypes
import os
import sys
import threading


class Attr(ctypes.Structure):
    _fields_ = [('size',ctypes.c_uint32), ('policy',ctypes.c_uint32),
                ('flags',ctypes.c_uint64), ('nice',ctypes.c_int32),
                ('priority',ctypes.c_uint32), ('runtime',ctypes.c_uint64),
                ('deadline',ctypes.c_uint64), ('period',ctypes.c_uint64),
                ('umin',ctypes.c_uint32), ('umax',ctypes.c_uint32)]


def read(lib):
    state=Attr()
    if lib.sched_getattr(0,ctypes.byref(state),ctypes.sizeof(state),0):
        raise OSError(ctypes.get_errno(),'sched_getattr')
    return state


def preserved(state):
    return (state.policy,state.priority,state.nice,state.flags,state.umin,state.umax,
            state.period,state.deadline,os.sched_getaffinity(0))


@contextmanager
def interactive():
    """Keep the session in this thread. Start the verified runner inside the scope."""
    if sys.platform!='linux':
        yield False
        return
    lib=ctypes.CDLL(None,use_errno=True)
    try:
        saved=read(lib)
    except (AttributeError,OSError):
        yield False
        return
    if (saved.policy or saved.priority or saved.flags or saved.size!=ctypes.sizeof(saved)
            or saved.runtime<=100_000 or not hasattr(lib,'sched_setattr')):
        yield False
        return
    owner=threading.get_native_id()
    baseline=preserved(saved)
    requested=Attr.from_buffer_copy(saved)
    requested.runtime=100_000
    if lib.sched_setattr(0,ctypes.byref(requested),0):
        yield False
        return
    try:
        current=read(lib)
        if preserved(current)!=baseline:
            raise RuntimeError('Unexpected scheduling change')
        yield current.runtime==requested.runtime
    finally:
        if threading.get_native_id()!=owner:
            raise RuntimeError('Leave the scope on its original thread')
        now=read(lib)
        if now.policy!=saved.policy or now.flags!=saved.flags:
            raise RuntimeError('Scheduling policy changed during session')
        # Restore only our setting. Preserve any concurrent change to nice or clamps.
        now.runtime=saved.runtime
        if lib.sched_setattr(0,ctypes.byref(now),0) or read(lib).runtime!=saved.runtime:
            raise RuntimeError('Failed to restore the client time slice')
