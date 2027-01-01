"""Keep two real study notebooks open in isolated, same-named project files."""
from pathlib import Path
import json, hashlib, math, os, subprocess as sp, sys, tempfile, select
from contextlib import ExitStack

root=Path.cwd()
examples=root/'examples/conformance'
sys.path.insert(0,str(examples/'engineer-v1'))
from review import check
sys.path.insert(0,str(examples/'science-v1'))
from check import references

notebooks={'receiver':examples/'science-v1/receiver.jmnb','marker':examples/'engineer-v1/reference.jmnb'}
name='study.jmnb'
launcher=[sys.executable,'-I',str(root/'install.py'),'run']
assert __debug__
def send(proc,data):
    proc.stdin.write((json.dumps(data)+'\n').encode())
    proc.stdin.flush()
    if not select.select([proc.stdout],[],[],40)[0]:
        raise TimeoutError('No assistant reply')
    response=proc.stdout.readline()
    assert b'SYNTHETIC_PRIVATE_VALUE' not in response
    packet=json.loads(response)
    assert packet['id']==data['id']
    return packet['result']

def request(seq,file):
    return dict(id=seq,method='tools/call',params=dict(name='notebook',
        arguments=dict(file=file,fresh=True,json=True)))

def open_project(stack,work):
    proc=stack.enter_context(sp.Popen([*launcher,'--input',name,'--stream','--','mcp',
        '--allow-tool','notebook','--read',name],stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE,
        cwd=work,env=dict(HOME=os.environ['HOME'],PATH='',LANG='C')))
    return proc

def validate(key,values):
    if key=='receiver':
        assert len(values)==5
        for ref in references():
            assert all(math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-10) for x,y in zip(ref,values))
    else:
        check(values)

def run():
    reports={}
    with tempfile.TemporaryDirectory() as temp,ExitStack() as stack:
        dirs={key:Path(temp)/key for key in notebooks}
        procs={}
        for key,origin in notebooks.items():
            folder=dirs[key]
            folder.mkdir(mode=0o700)
            (folder/name).write_bytes(origin.read_bytes())
            (folder/'other.jmnb').write_text('SYNTHETIC_PRIVATE_VALUE')
            procs[key]=open_project(stack,folder)
            reports[key]=dict(input=hashlib.sha256(origin.read_bytes()).hexdigest(),denied=0,replays=0)
        for iteration in range(12):
            for key,proc in procs.items():
                info=reports[key]
                seq=3*iteration
                denied=send(proc,request(seq+1,'other.jmnb'))
                assert denied['isError'] and 'approved --read' in denied['content'][0]['text']
                info['denied']+=1
                result=send(proc,request(seq+2,name))
                assert not result['isError']
                body=result['content'][0]['text']
                digest=hashlib.sha256(body.encode()).hexdigest()
                assert digest==info.setdefault('response',digest)
                numeric=json.loads(body)['result']['numeric']
                validate(key,numeric)
                assert numeric==info.setdefault('values',numeric)
                info['replays']+=1
                assert send(proc,dict(id=seq+3,method='ping'))=={}
                if iteration==0:
                    # File grants snapshot only the selected input at process startup.
                    other='receiver' if key=='marker' else 'marker'
                    (dirs[key]/name).write_bytes(notebooks[other].read_bytes())
        for key,proc in procs.items():
            proc.stdin.close()
            assert proc.wait(timeout=30)==0 and not proc.stdout.read() and not proc.stderr.read()
            current=sp.check_output([*launcher,'--input',name,'--','notebook',name,'--fresh','--json'],
                    cwd=dirs[key],timeout=30)
            other='receiver' if key=='marker' else 'marker'
            validate(other,json.loads(current)['result']['numeric'])
            reports[key]['reopened']=other
    return reports

if __name__=='__main__':
    report=run()
    Path('projects.json').write_text(json.dumps(report,indent=2)+'\n')
    print('PASS two live projects, 24 denials and recoveries, two explicit reopens')
