"""Verify results from the city study against an independent rational calculation."""
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import json
import subprocess
import sys

binary = Path(sys.argv[1]).resolve()
book = Path(__file__).with_name('corridor.jmnb')
print('JMax SHA256', sha256(binary.read_bytes()).hexdigest())
print('Notebook SHA256', sha256(book.read_bytes()).hexdigest())
if not __debug__:
    raise SystemExit('Enable assertions to verify the corridor study.')
# Derive expected values in mW, mWh, milliseconds and cents before converting.
loads = [350,5500,85,240]
base = sum(loads)
stress = F(base*11,10)
watt = F(1,1000)
receivers = [[105-x-10 for x in path] for path in
             ([82,84,86,90,91,94,96,99],[82,84,86,90,91,86,88,90])]
daily_reports = 288*8
airtime_ms = F(80*8*2*1000,9600)*daily_reports
percent = airtime_ms/864000
labor_minutes = 2*45*8*4
capital = 8*(90000+24000+26000+20000) + 90000 + 2*65000
upkeep = 3*(labor_minutes*100+8*7200)
repair = 3*(12000+4500+2*40*100)
retirement = 8*5000
total = capital+upkeep+repair+retirement
expected = {
  3: [watt*base, F(base*8*24,1000000), watt*(76000-base*12),
      watt*(66000-base*12), watt*(76000-stress*12)],
  5: [watt*(24000+stress*12), watt*(180000-stress*24),
      watt*(60000-stress*24), watt*(stress*24)*F(5,4)],
  7: list(map(min,receivers)),
  9: [daily_reports,daily_reports*48,percent,1-percent],
  11: [F(labor_minutes,60),len(range(0,40,5)),len(range(0,10,5))],
  13: [F(v,100) for v in (capital,upkeep,repair,retirement,total,total+7*90000)]
}
for mode in (['--fresh'],[]):
    raw = subprocess.check_output([binary,'notebook',book,'--json',*mode],timeout=45)
    rows = [json.loads(line) for line in raw.splitlines()]
    assert [r['cell'] for r in rows] == list(expected)
    error = 0.0
    for row in rows:
        actual = row['result']['numeric']
        for a,b in zip(actual,expected[row['cell']],strict=True):
            assert abs(a-float(b)) < 1e-9, (row['cell'],a,b)
            error = max(error,abs(a-float(b)))
    assert rows[2]['figures'][0]['data'] == [list(range(1,9)),*receivers]
    print('PASS 24 outputs and 16 site margins', 'fresh' if mode else 'incremental', 'max_abs',error)
print('PASS USD 26503 depot and 32803 local, missed intervals 8 and 2')
