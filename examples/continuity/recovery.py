"""Group observations, then let the notebook compute and draw the estimator."""
import csv
import json
import math
import sys
from collections import Counter


def notebook(rows):
    exits, restores = Counter(), Counter()
    for row in rows:
        if len(row) != 2 or row[1] not in ("0", "1"):
            raise ValueError("Expected duration and a 0 or 1 flag")
        elapsed = float(row[0])
        if not math.isfinite(elapsed) or elapsed < 0:
            raise ValueError("Duration must be finite and nonnegative")
        exits[elapsed] += 1
        restores[elapsed] += int(row[1])
    times = sorted(exits)
    if not times:
        raise ValueError("No observations")
    total = sum(exits.values())
    n = len(times)
    code = f"""fn main():
  let times = {times}
  let exits = {[exits[t] for t in times]}
  let events = {[restores[t] for t in times]}
  let x = [0.0 for j in 0..{2*n+1}]
  let y = [1.0 for j in 0..{2*n+1}]
  let risk = {total}.0
  let remaining = 1.0
  let previous = 0.0
  let area = 0.0
  for i in 0..{n}:
    area = area + remaining*(times[i]-previous)
    previous = times[i]
    x[2*i+1] = previous
    x[2*i+2] = previous
    y[2*i+1] = remaining
    remaining = remaining*((risk-events[i])/risk)
    y[2*i+2] = remaining
    risk = risk-exits[i]
  plot line x, y, title="Service still offline", xlabel="Elapsed seconds", ylabel="Estimated fraction"
  [previous,remaining,area,sum(events),sum(exits)-sum(events)]"""
    md = f"""# How long did recovery take?

{total} incidents followed for up to {times[-1]} seconds. The step plot shows the estimated fraction still offline. A flat stretch can include incidents we stopped observing. Follow-up must end independently of recovery time. Everyone starts at the same elapsed time zero.

Read the five results as the last follow-up time, fraction still offline then, mean seconds offline up to that time, confirmed restorations and unresolved incidents. No time beyond the last observation is included."""
    return dict(schema="jmax.notebook.v1", cells=[
        dict(type="md", source=md), dict(type="code", source=code)
    ])


if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f:
        print(json.dumps(notebook(csv.reader(f)), indent=2))
