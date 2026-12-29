"""Run the shell examples from the CLI reference in a disposable home without a shell."""
from pathlib import Path
import hashlib, json, os, re, shlex, shutil, subprocess, sys, tempfile

exe = Path(sys.argv[1]).resolve()
guide = Path('docs/src/reference/cli.md').read_text()
blocks = re.findall(r"^\x60{3}sh\n(.*?)^\x60{3}$", guide, re.M | re.S)
cases = []
skip = []
with tempfile.TemporaryDirectory() as d:
    home = Path(d)
    (home/'experiment').mkdir()
    (home/'experiment/measurements.csv').write_text('1,2,3\n')
    for f in ('study.jm','calibration.jm'):
        (home/f).write_text('let x=2+3\nx*2\n')
    (home/'filter.s2p').write_text('# GHz S RI R 50\n1 0.1 0 0.8 0 0.8 0 0.1 0\n2 0.2 0 0.7 0 0.7 0 0.2 0\n')
    shutil.copyfile(Path(__file__).with_name('window.jmnb'),home/'study.jmnb')
    for f in ('datasets/receiver.json','seasonal/window.json','models/deployment.json',
              'inference/paired.json','exchange/readings.json','streaming/power.csv',
              'streaming/power.schema.json','neural/input-719.json'):
        shutil.copy(Path('examples')/f,home)
    for block in blocks:
        for cmd in block.strip().splitlines():
            args = shlex.split(cmd)
            if not args: continue
            if args.pop(0) != 'jmax': raise ValueError(cmd)
            if '--backend' in args and 'gpu' in args:
                skip.append(cmd)
                continue
            dest = None
            if '>' in args:
                if args[-2] != '>' or '/' in args[-1]: raise ValueError(cmd)
                dest = home / args[-1]
                args = args[:-2]
            stdin = b'{"jsonrpc":"2.0","id":1,"method":"tools/list"}\n' if args[0]=='mcp' else b''
            p = subprocess.run([exe,*args], input=stdin, cwd=d, capture_output=True,
                               env={'HOME':d, 'PATH':'', 'TMPDIR':d, 'LANG':'C'},timeout=45)
            if p.returncode or b'error:' in p.stderr.lower():
                raise ValueError((cmd,p.returncode,p.stderr[:300]))
            if dest:
                dest.write_bytes(p.stdout)
                if not p.stdout: raise ValueError(cmd)
            if args[0]=='mcp':
                assert [t['name'] for t in json.loads(p.stdout)['result']['tools']]==[args[2]]
            if args[0]=='notebook':
                rows = list(map(json.loads,p.stdout.splitlines()))
                assert rows and all(row['ok'] for row in rows)
            cases.append(dict(command=cmd,exit=p.returncode))
    assert json.loads((home/'readings.json').read_text()) == json.loads((home/'recovered.json').read_text())
    assert len((home/'selected.csv').read_text().splitlines())==3
    for f in ('cpu.json','changes.json','predictions.json','results.json','sample.json','integral.json'):
        assert json.loads((home/f).read_text())
    assert b'<svg' in (home/'power.svg').read_bytes() and b'<html' in (home/'report.html').read_bytes()
    print(json.dumps(dict(native=hashlib.sha256(exe.read_bytes()).hexdigest(),
                          guide=hashlib.sha256(guide.encode()).hexdigest(),blocks=len(blocks),
                          skipped=skip,cases=cases),indent=2))
