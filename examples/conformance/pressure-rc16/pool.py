"""Linux launch-time CPU queue sampling. No elevated priority or ongoing monitor."""
import os
from pathlib import Path
import time


def queues(text):
    lines = text.splitlines()
    if not lines or lines[0] not in ('version 15', 'version 16', 'version 17'):
        return {}
    result = {}
    for line in lines[1:]:
        if not line.startswith('cpu'):
            continue
        fields = line.split()
        if len(fields) != 10 or not fields[0][3:].isdigit():
            return {}
        core = int(fields[0][3:])
        if core in result or not fields[8].isdigit():
            return {}
        result[core] = int(fields[8])
    return result


def shortlist(allowed, snapshots):
    # Remove only persistently congested CPUs. A third of the mask is the
    # maximum to set aside. Leave room for migrations when other tasks move.
    if len(allowed) < 3 or len(snapshots) < 3:
        return allowed
    scores = {}
    for cpu in allowed:
        rates = []
        for (start, before), (end, after) in zip(snapshots, snapshots[1:]):
            if end <= start or cpu not in before or cpu not in after or after[cpu] < before[cpu]:
                return allowed
            rates.append((after[cpu] - before[cpu]) / (end - start))
        scores[cpu] = min(rates)
    cutoff = min(scores.values()) + 0.5
    high = [i for i in sorted(allowed, key=scores.get, reverse=True) if scores[i] > cutoff]
    return allowed.difference(high[:len(allowed)//3])


def avoid_queues():
    try:
        scope = os.sched_getaffinity(0)
        if len(scope) < 3:
            return
        samples = []
        for i in range(3):
            if i:
                time.sleep(.009)
            q = queues(Path('/proc/schedstat').read_text())
            if not q:
                return
            samples.append((time.monotonic_ns(), q))
        chosen = shortlist(scope, samples)
        if chosen != scope and os.sched_getaffinity(0) == scope:
            os.sched_setaffinity(0, chosen)
    except (OSError, ValueError, OverflowError, AttributeError):
        return
