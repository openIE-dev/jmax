"""Co-locate a dedicated synchronous client and child on one allowed Linux CPU."""
from contextlib import contextmanager
import os
from pathlib import Path
import threading
import time


def sample():
    data={}
    for line in Path('/proc/schedstat').read_text().splitlines():
        fields=line.split()
        if len(fields)>=10 and fields[0].startswith('cpu') and fields[0][3:].isdigit():
            # Linux aggregate running and runnable queue times, nanoseconds.
            data[int(fields[0][3:])]=tuple(map(int,fields[7:9]))
    return data


def select_cpu(cpus, before, after):
    rank={}
    for i in cpus & before.keys() & after.keys():
        busy,queued=[b-a for a,b in zip(before[i],after[i])]
        if min(busy,queued)>=0:
            rank[i]=(busy+queued,busy,i)
    if not rank or all(cost[0]==0 for cost in rank.values()):
        return None
    return min(rank,key=rank.get)


@contextmanager
def local_session():
    """Use only with a private thread. End the isolated worker before leaving."""
    if not hasattr(os,'sched_getaffinity') or not hasattr(os,'sched_setaffinity'):
        yield None
        return
    owner=threading.get_native_id()
    allowed=os.sched_getaffinity(0)
    selected=None
    if len(allowed)>1:
        try:
            before=sample()
            time.sleep(.005)
            chosen=select_cpu(allowed,before,sample())
            if chosen is not None and allowed==os.sched_getaffinity(0):
                os.sched_setaffinity(0,{chosen})
                selected=chosen
        except (OSError,ValueError):
            pass
    try:
        yield selected
    finally:
        if selected is not None:
            if owner!=threading.get_native_id():
                raise RuntimeError('Session must end on its client thread')
            os.sched_setaffinity(0,allowed)
            if os.sched_getaffinity(0)!=allowed:
                raise RuntimeError('CPU allocation changed during the session')
