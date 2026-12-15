"""Generate identical typed CSV and SQLite inputs, then checksum projected rows in order."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sqlite3

QUERIES = {
    "selected": "SELECT station, seq, mw FROM readings WHERE mw >= 8.25 AND station <> '003'",
    "nulls": "SELECT seq, station FROM readings WHERE mw IS NULL OR station = '003'",
    "boundary": "SELECT mw, seq FROM readings WHERE (seq < 17 OR seq >= 65535) AND mw < 0",
    "identifier": "SELECT station, mw FROM readings WHERE station = '001' AND mw IS NOT NULL",
    "empty": "SELECT station FROM readings WHERE seq < 0",
}
FIELDS = [("seq","int64"), ("station","utf8"), ("mw","float64"), ("note","utf8")]


def sample(i):
    return (i, f"{i % 23:03}", None if i % 29 == 0 else (i % 97 - 48) / 4)


def summarize(rows):
    digest = hashlib.sha256()
    count = 0
    for row in rows:
        digest.update((json.dumps(row, separators=(",",":"), allow_nan=False)+"\n").encode())
        count += 1
    return dict(count=count, sha256=digest.hexdigest())


def generate(root, n):
    root.mkdir()
    with sqlite3.connect(root/"reference.sqlite") as db:
        db.execute("PRAGMA cache_size = -2048")
        db.execute("CREATE TABLE readings (seq INTEGER PRIMARY KEY, station TEXT, mw REAL, note TEXT)")
        db.executemany("INSERT INTO readings VALUES (?,?,?,?)", ((*sample(i),'ignored, "payload"\n'+"x"*1024) for i in range(n)))
        db.commit()
        results = {name:summarize(db.execute(query+" ORDER BY seq")) for name,query in QUERIES.items()}
    source = root/"readings.csv"
    fields = [dict(name=k,type=t,nullable=k=="mw") for k,t in FIELDS]
    source.with_suffix(".schema.json").write_text(json.dumps(dict(fields=fields)))
    station = [json.dumps(f"{i:03}") for i in range(23)]
    with source.open("w",encoding="utf-8",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(k for k,t in FIELDS)
        note = json.dumps('ignored, "payload"\n'+"x"*1024)
        for i in range(n):
            writer.writerow([i,station[i%23],"null" if i%29==0 else (i%97-48)/4,note])
    report = dict(sqlite=sqlite3.sqlite_version,rows=n,bytes=source.stat().st_size,queries=QUERIES,expected=results)
    (root/"reference.json").write_text(json.dumps(report,indent=2)+"\n")
    print(n,report["bytes"], {k:v["count"] for k,v in results.items()})


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("--rows",type=int,default=524288)
    args = parser.parse_args()
    generate(args.root,args.rows)
