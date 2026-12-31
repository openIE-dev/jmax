"""Replay trusted CPU guides directly and check the first successful example per name inside the native sandbox."""
from pathlib import Path
import contextlib, hashlib, json, os, runpy, sys, subprocess, tempfile
root=Path.cwd()
exe=Path(sys.argv[1]).resolve()
lean=Path(sys.argv[2]).resolve()
report=Path(sys.argv[3]).resolve()
report.mkdir()
if not __debug__ or subprocess.check_output([exe,'--version']).strip()!=b'jmax 0.1.34-rc.13':
    raise ValueError('Use rc.13 with assertions enabled')
run=subprocess.run
results={}
def supervised(argv,*pos,**kw):
    result=run(argv,*pos,**kw)
    if not isinstance(argv,list) or str(argv[0])!=str(exe) or result.returncode:
        return result
    args=[str(x) for x in argv[1:]]
    name=args[0] if args else 'repl'
    if name in results or name.startswith('-'):
        return result
    cwd=Path(kw.get('cwd',os.getcwd()))
    # Only explicit file operands are granted. Outputs are disposable. Control
    # plane paths and visualization packages are not mounted in a private job.
    if name=='mcp':
        args=['mcp','--allow-tool','stats']
    if name=='heat' and '700' in args:
        return result  # use the smaller example for the private job
    if name=='splom':
        args=args[:args.index('--pkg')]
    operands=[]
    for idx,token in enumerate(args):
        if idx and args[idx-1] in ('--plot','--out','--output','--contour','--out-dir','--save'):continue
        if name in ('dataset','transcode','query') and idx>1:continue
        f=cwd/token
        if len(token)<120 and f.name==token and f.is_file() and token not in operands:
            operands.append(token)
    inp=kw.get('input',b'') or b''
    if isinstance(inp,str):inp=inp.encode()
    if name=='mcp':inp=b'{"id":1,"method":"tools/list"}\n'
    if name in ("query","transcode") and args[1].endswith(".csv"):
        schema=Path(args[1]).with_suffix(".schema.json").name
        if (cwd/schema).is_file(): operands.append(schema)
    params=[exe,'--isolate']
    if name=='verify':params+=['--lean-root',str(lean.parent.parent)]
    for op in dict.fromkeys(operands): params+=['--input',op]
    p=run([*params,'--',*args],cwd=cwd,input=inp,capture_output=True,timeout=60)
    body=p.stdout+p.stderr
    if name=='verify' and b'Lean "verified"' not in body: raise ValueError('Lean result missing')
    if name=='mcp' and [t['name'] for t in json.loads(p.stdout)['result']['tools']]!=['stats']:raise ValueError('tool scope changed')
    if p.returncode or not body.strip() or b'error:' in body.lower() or b'failed:' in body.lower():
        print('CHECK',name,str(args)[:145],p.returncode,body[:130],file=sys.stderr,flush=True)
    else:
        refused={}
        for flag,marker in [("--heap-bytes",b"heap budget"),("--work",b"work budget"),("--depth",b"depth budget"),("--output-bytes",b"output budget")]:
            q=run([*params,flag,"1","--",*args],cwd=cwd,input=inp,capture_output=True,timeout=60)
            if q.returncode!=2 or q.stdout or marker not in q.stderr:
                raise ValueError((name,flag,q.returncode,q.stderr[:120]))
            refused[flag]=q.stderr.decode().strip()
        small=run([exe,*args],cwd=cwd,input=inp,capture_output=True,timeout=30,
                  env=dict(os.environ,JMAX_HEAP_BYTES='1'))
        assert small.returncode==80 and not small.stdout and b'heap budget exceeded' in small.stderr,name
        results[name]=dict(direct_heap=small.returncode,inputs=operands,exit=p.returncode,output_bytes=len(body),refused=refused)
    return result

def script(path,args,log):
    sys.argv=[str(path),*map(str,args)]
    sys.path.insert(0,str(path.parent))
    try:
        with open(report/log,'w') as stream,contextlib.redirect_stdout(stream):
            runpy.run_path(str(path),run_name='__main__')
    finally:
        os.chdir(root)
        sys.path.pop(0)
subprocess.run=supervised
script(root/'examples/conformance/manual-v1/replay.py',[exe,lean,report/'manual'],'manual.log')
script(root/'conformance/evidence/notebook-rc5/cli_guide.py',[exe],'guide.json')
script(root/'cases.py',[exe],'fixtures.json')
subprocess.run=run
expected=set(json.loads((root/'surface.json').read_text())['help'])|{'repl'}
print("Isolated",len(results),"missing",sorted(expected-results.keys()),flush=True)
(report/'native.json').write_text(json.dumps(dict(binary=hashlib.sha256(exe.read_bytes()).hexdigest(),results=results),sort_keys=True,indent=2))
if results.keys()!=expected:
    raise RuntimeError('review isolated runs')
