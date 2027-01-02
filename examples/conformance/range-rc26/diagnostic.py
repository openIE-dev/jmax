from pathlib import Path
import subprocess as sp,json,sys
exe=Path(sys.argv[1]).resolve()
frames=[{"op":"replace","source":"let x = 42\nx"},{"op":"replace","source":"1+"},{"op":"append","source":"x+1"}]
payload=b''.join((json.dumps(row)+'\n').encode() for row in frames)
def execute(data,*opts):
    return sp.run([exe,'--isolate',*opts,'--','session','--json'],capture_output=True,input=data,timeout=30)
for mode in [[],['--stream']]:
    for i in range(2):
        run=execute(payload,*mode)
        assert run.returncode==0 and not run.stderr,run.stderr[:120]
        first,error,last=map(json.loads,run.stdout.splitlines())
        assert first['result']['numeric']==42 and last['result']['numeric']==43
        assert not error['ok'] and 'incomplete expression at end of input' in error['error']
        denied=execute(b'{"op":"replace","source":"sessionId=JMAX_TEST_SAMPLE_831"}\n',*mode)
        assert denied.returncode!=0 and not denied.stdout and b'sensitive content withheld' in denied.stderr
        assert b'JMAX_TEST_SAMPLE_831' not in denied.stderr
    print('PASS',mode or 'batch','incomplete syntax, retained state, privacy and recovery')
