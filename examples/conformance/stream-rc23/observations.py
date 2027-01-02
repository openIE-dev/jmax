"""Summarize an existing private observer sheet without exporting names or notes.

The result is for interviewer review only. Nothing here can award study credit.
"""
import argparse
import csv
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHEETS = ROOT / "sessions-v1/observer"
CONTROLS = (SHEETS / "control.jmnb", ROOT / "engineer-v1/reference.jmnb")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() != timedelta(0):
        raise ValueError("Use UTC timestamps including Z or +00:00")
    return t


def summarize(role, sheet, first, revision=None):
    if role not in ("scientist", "engineer"):
        raise ValueError("Unknown role")
    with (SHEETS / (role+".csv")).open(newline="") as f:
        header = next(csv.reader(f))
    with sheet.open(encoding="utf-8-sig", newline="") as f:
        source = csv.DictReader(f)
        if source.fieldnames != header:
            raise ValueError("Use the published observer columns")
        rows = list(source)
    if not rows:
        raise ValueError("Blank session")
    before = digest(first)
    after = digest(revision) if revision else ""
    controls = {digest(p) for p in CONTROLS}
    if before in controls or after in controls or (after and before == after):
        raise ValueError("Control or unchanged revision")
    constant = header[:6]
    prior = None
    captured = assisted = failed = active = elapsed = 0
    for i, row in enumerate(rows, 2):
        error = ValueError(f"Check row {i} for missing or inconsistent fields")
        if row.keys() != set(header) or any(v is None for v in row.values()):
            raise error
        if any(not row[k].strip() or row[k] != rows[0][k] for k in constant):
            raise error
        engine = row["kernel_sha256"]
        if len(engine)!=64 or any(c not in "0123456789abcdef" for c in engine.lower()):
            raise error
        if not all(row[k].strip() for k in ("task","outcome","unassisted_or_assisted")):
            raise error
        if row["first_submission_hash"].lower() != before:
            raise ValueError(f"Original file mismatch on row {i}")
        if row["correction_hash"]:
            if row["correction_hash"].lower() != after:
                raise ValueError(f"Revision mismatch on row {i}")
            captured += 1
        start, end = utc(row["start_utc"]), utc(row["end_utc"])
        seconds = float(row["active_seconds"])
        wall = (end-start).total_seconds()
        if not (0 <= seconds <= wall) or (prior is not None and start < prior):
            raise ValueError(f"Check timeline on row {i}")
        elapsed += wall
        active += seconds
        prior = end
        assisted += bool(row["help_received"].strip())
        failed += bool(row["failure_point"].strip())
    if revision and not captured:
        raise ValueError("Revision supplied without an observer record")
    return dict(role=role, steps=len(rows), active_seconds=active, recorded_seconds=elapsed,
                steps_with_help_notes=assisted, steps_with_failure_notes=failed,
                revision=bool(revision), status="interviewer review required")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role",choices=["scientist","engineer"])
    parser.add_argument("sheet",type=Path)
    parser.add_argument("first",type=Path)
    parser.add_argument("--revision",type=Path)
    print(json.dumps(summarize(**vars(parser.parse_args())), indent=2, allow_nan=False))
