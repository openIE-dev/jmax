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


def main():
    """Read an expression per line and return the corresponding JSON session reply."""
    import argparse
    import hashlib
    import json
    import subprocess
    import sys

    parser=argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument('--work',type=int,help='positive work budget for the entire session')
    args=parser.parse_args()
    if not sys.flags.isolated:
        parser.error('Use python3 -I client20.py')
    if args.work is not None and not 1<=args.work<=64_000_000_000:
        parser.error('Work must be between 1 and 64000000000')
    path=Path(__file__).resolve().with_name('install.py')
    if (not path.is_file() or path.is_symlink() or path.stat().st_size>65536
            or hashlib.sha256(path.read_bytes()).hexdigest()!=
            '82fd48967761e85da818aae005ea25cf4e7675ec8e5bf1e7b8724952e766fbdc'):
        parser.error('Place this client beside the verified rc.20 install.py')
    options=[] if args.work is None else ['--work',str(args.work)]
    cmd=[sys.executable,'-I',str(path),'run','--stream',*options,'--','session','--json']
    env=dict(HOME=str(Path.home()),LANG='C',PATH='/usr/bin')
    with local_session(), subprocess.Popen(cmd,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        rejected=False
        try:
            while True:
                raw=sys.stdin.buffer.readline(1_500_001)
                if not raw:
                    break
                if len(raw)>1_500_000:
                    raise ValueError
                source=raw.decode('utf-8').rstrip('\r\n')
                frame=(json.dumps(dict(op='replace',source=source),ensure_ascii=False,
                                  separators=(',',':'))+'\n').encode()
                if len(frame)>1_500_000:
                    raise ValueError
                proc.stdin.write(frame)
                proc.stdin.flush()
                reply=proc.stdout.readline(8*1024*1024+1)
                if not reply:
                    proc.stdin.close()
                    return proc.wait(timeout=10) or 2
                if len(reply)>8*1024*1024 or not reply.endswith(b'\n'):
                    raise ValueError
                doc=json.loads(reply)
                if not isinstance(doc,dict) or type(doc.get('ok')) is not bool:
                    raise ValueError
                if not doc['ok'] or doc.get('result',{}).get('truncated'):
                    rejected=True
                sys.stdout.buffer.write(reply)
                sys.stdout.buffer.flush()
            proc.stdin.close()
            code=proc.wait(timeout=10)
            return code or (2 if rejected or proc.stdout.read(1) else 0)
        except (OSError,ValueError,subprocess.TimeoutExpired):
            print('Session input, response or transport failed.',file=sys.stderr)
            return 2
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()


if __name__=='__main__':
    raise SystemExit(main())
