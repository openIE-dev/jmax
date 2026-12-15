"""Compare JMax 0.1.26 with R 4.5.2. Uses only Python 3.11+."""
import argparse
import csv
import math
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent

def check(condition, why):
    if not condition:
        raise ValueError(why)


def scripts():
    text = (ROOT/'stations.jm').read_text()
    for name in ('readings','stations'):
        check(json.dumps((ROOT/(name+'.csv')).read_text().strip()) in text, 'CSV input changed')
    return {'stations':text}

INVALID = [scripts()['stations'].split('let joined')[0]+line for line in (
    r'as_date(read_csv("day\n2023-02-29"),"day")',
    r'as_date(read_csv("day\n2024-04-31"),"day")',
    'day_offsets(raw,"day","2024-02-28","days")',
    'factor(raw,"band","mid","mid","low")',
    'factor(raw,"band","mid")',
    'grouped_window(typed,"station","day","mw",0,"mean","out")',
    'grouped_window(typed,"station","day","mw",1.5,"mean","out")',
    'grouped_window(typed,"station","day","mw",2,"mean","mw")',
    'pivot(typed,"station","band","mw","unknown")',
    'pivot(factor(raw,"band","station","mid","low"),"station","band","mw","sum")',
    r'join_on(typed,read_csv("day,flag\n2024-02-29,1"),"day","left")',
    r'join_on(typed,factor(read_csv("band,code\nmid,1"),"band","low","mid","high"),"band","left")'
)]

def reference():
    lines = (ROOT/'reference.txt').read_text().splitlines()
    check(len(lines)==34 and lines[0].startswith('R version 4.5.2 '),'R version or length')
    levels = lines[1].split()[1:]
    check(levels==['mid','low','high'],'level order')
    def table(lines):
        return list(csv.DictReader(lines))
    joined = table(lines[3:12])
    elapsed = [dict(row,days=days) for row,days in zip(joined,lines[2].split()[1:],strict=True)]
    samples = {row['sample']:row for row in elapsed}
    windows = [dict(samples[r['sample']],**r) for r in table(lines[12:21])]
    summary = table(['station'+lines[21],*lines[22:25]])
    marked = [dict(joined[int(r['sample'])-1],**r) for r in table(lines[25:])]
    for r in marked:
        del r['label']
    return dict(joined=joined,elapsed=elapsed,windows=windows,summary=summary,marked=marked)

def validate_tables(tables,files=None):
    expected = reference()
    check(set(tables)==set(expected),'table inventory')
    if files is not None:
        check(set(files)==set(expected),'CSV inventory')
    for key,rows in expected.items():
        frame = tables[key]
        check(frame['type']=='frame' and frame['rows']==len(rows) and frame['name']==key,key)
        cols = frame['columns']
        names = [c['name'] for c in cols]
        check(len(set(names))==len(names) and set(names)==set(rows[0]),key+' columns')
        if key=='summary':
            check(names==['station','mid','low','high'],'pivot order')
        if files is not None:
            data = list(csv.reader(files[key].splitlines()))
            check(data[0]==names and len(data)==len(rows)+1 and all(len(r)==len(cols) for r in data),key+' CSV')
        for j,col in enumerate(cols):
            name = names[j]
            kind = {'station':'text','label':'text','day':'date','band':'factor'}.get(name,'float')
            vals = col['values']
            check(col['kind']==kind and len(vals)==len(rows) and col['missing']==vals.count(None),key+' '+name)
            if kind=='factor':
                check(col['ordered'] is True and col['levels']==['mid','low','high'],'levels')
            for i,(row,got) in enumerate(zip(rows,vals)):
                val = row[name]
                if val=='NA':
                    ok = got is None
                elif kind=='float':
                    ok = type(got) in (int,float) and math.isclose(got,float(val),rel_tol=1e-12,abs_tol=1e-12)
                else:
                    ok = got==val
                check(ok,f'{key} {name} sample {i}: {got} differs from R {val}')
                if files is not None:
                    item = data[i+1][j]
                    check((float(item)==got if kind=='float' and got is not None else item==('' if got is None else got)),key+' CSV value')

def validate(rows):
    check(set(rows)=={'stations'},'study inventory')
    report = rows['stations']
    tables = {v['name']:v for v in report['variables'] if v['name'] in reference()}
    validate_tables(tables)
    check(report['result']['columns']==tables['summary']['columns'],'result pivot')

def replay(exe):
    command = str(exe.resolve())
    check(subprocess.check_output([command,'--version'],text=True).strip()=='jmax 0.1.26','expected 0.1.26')
    rows = {}
    with TemporaryDirectory() as tmp:
        file = Path(tmp)/'check.jmnb'
        for case,src in scripts().items():
            file.write_text(json.dumps({'schema':'jmax.notebook.v1','cells':[{'type':'code','source':src}]}))
            for flags in ([],['--fresh']):
                row = json.loads(subprocess.check_output([command,'notebook',str(file),'--json',*flags],text=True))
                got = {k:row[k] for k in ('result','variables')}
                check(rows.setdefault(case,got) == got,case+' fresh disagreement')
        validate(rows)
        file = file.with_suffix('.jm')
        for src in INVALID:
            file.write_text(src)
            run = subprocess.run([command,'run',str(file)],capture_output=True,text=True)
            check(run.returncode>0 and 'error:' in run.stderr.lower() and not run.stdout.strip() and 'panicked' not in run.stderr,src)
    return rows

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('exe',type=Path)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    reports=replay(args.exe)
    if args.save:
        args.save.write_text(json.dumps(reports,allow_nan=False,separators=(',',':'))+'\n')
    print('PASS station telemetry against R, 12 invalid inputs',hashlib.sha256(args.exe.read_bytes()).hexdigest())
