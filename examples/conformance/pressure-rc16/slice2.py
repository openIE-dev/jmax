"""Apply a two millisecond fair-scheduling slice to this Linux launcher only."""
import ctypes
import os


def interactive_slice():
    class Attr(ctypes.Structure):
        _fields_ = [('size',ctypes.c_uint32), ('policy',ctypes.c_uint32),
                    ('flags',ctypes.c_uint64), ('nice',ctypes.c_int32),
                    ('priority',ctypes.c_uint32), ('runtime',ctypes.c_uint64),
                    ('deadline',ctypes.c_uint64), ('period',ctypes.c_uint64),
                    ('umin',ctypes.c_uint32), ('umax',ctypes.c_uint32)]
    libc=ctypes.CDLL(None,use_errno=True)
    def read():
        a=Attr()
        if libc.sched_getattr(0,ctypes.byref(a),ctypes.sizeof(a),0):
            raise OSError(ctypes.get_errno(),'sched_getattr')
        return a
    a=read()
    if a.policy or a.priority or a.flags or a.size != ctypes.sizeof(a):
        raise RuntimeError('Requires ordinary fair scheduling')
    before=(a.policy,a.nice,a.priority,a.umin,a.umax,os.sched_getaffinity(0))
    a.runtime=2000000
    if libc.sched_setattr(0,ctypes.byref(a),0):
        raise OSError(ctypes.get_errno(),'sched_setattr')
    b=read()
    if (b.policy,b.nice,b.priority,b.umin,b.umax,os.sched_getaffinity(0))!=before or b.runtime!=2000000:
        raise RuntimeError('Scheduler did not preserve the requested settings')
