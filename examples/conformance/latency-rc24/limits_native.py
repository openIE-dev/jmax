"""Apply the published resource and permissions controls on native rc.24."""
import json
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def exercise(exe):
    if sha(exe) != 'bf69a30369b0a3e48941a75b6e12f4fe9d526c1b5bc34ce6b1c3f3b8580be534':
        raise ValueError("Expected the Linux ARM64 rc.24 build")
    prior = Path(__file__).resolve().parent.parent / "isolation-v1"
    grants = prior / "grants.py"
    report = json.loads(subprocess.check_output(
        [sys.executable, "-B", grants, exe], timeout=120))
    if report["native"] != sha(exe):
        raise ValueError("Unexpected permission test build")
    errors = [
        ("negative", "hann(-1)", "window length"),
        ("fractional", "blackman(1.25)", "window length"),
        ("length", "hamming(1000001)", "window length"),
        ("product", "matmul(ones(1001,1),ones(1,1001))", "million"),
        ("compute", "matmul(ones(150,150),ones(150,150))", "Iteration budget"),
        ("result", "hann(262145)", "result size"),
        ("nesting", "("*33+"1"+")"*33, "nesting"),
        ("operators", "1+"*65+"1", "depth"),
    ]
    if not __debug__:
        raise RuntimeError("Enable checks")
    with tempfile.TemporaryDirectory() as home:
        def execute(args, data=None):
            return subprocess.run([exe,*args], cwd=home, capture_output=True,
                                  input=data,timeout=35,env={"HOME":home,"LANG":"C","PATH":"/usr/bin"})
        frames = []
        mcp = []
        for name, source, why in errors:
            failure = execute(["eval",source])
            assert failure.returncode>0 and not failure.stdout and why.encode() in failure.stderr, (name,failure.stderr[:200])
            ok = execute(["eval","sum(hann(1))"])
            assert ok.returncode==0 and float(ok.stdout)==1, name
            for label, text in [(name,source),(name+"-after","sum(hann(1))")]:
                mcp.append(dict(jsonrpc="2.0",id=label,method="tools/call",
                                params=dict(name="eval",arguments=dict(expr=text))))
                frames.append(dict(op="replace",source=text))
        for command, requests in [(["mcp"],mcp),(["session","--json"],frames)]:
            result = execute(command, b"".join(json.dumps(row).encode()+b"\n" for row in requests))
            assert result.returncode==0 and not result.stderr, (command,result.stderr[:200])
            rows = list(map(json.loads,result.stdout.splitlines()))
            assert len(rows)==2*len(errors)
            for i,(name,_,why) in enumerate(errors):
                refusal,good=rows[2*i:2*i+2]
                if command==["mcp"]:
                    assert refusal["id"]==name and refusal["result"]["isError"] and why in str(refusal), (name,str(refusal)[:240])
                    assert good["id"]==name+"-after" and not good["result"]["isError"]
                    assert float(good["result"]["content"][0]["text"])==1
                else:
                    assert refusal["ok"] is False and why in str(refusal), (name,str(refusal)[:240])
                    assert good["ok"] is True and good["result"]["numeric"]==1
        paper=Path(home)/"large.jm"
        paper.write_bytes(b"#"+b"x"*1499998+"é".encode())
        size=paper.stat().st_size
        for mode in ("fmt","run"):
            failure=execute([mode,paper])
            assert failure.returncode>0 and not failure.stdout and b"Source byte limit" in failure.stderr, mode
        packet=b'{"op":"replace","source":"6*7"}\n'
        over=b'{"op":"append","source":"'+b'1'*1500000+b'"}\n'
        result=execute(["session","--json"],packet+over+b'{"op":"source"}\n'+packet)
        assert result.returncode==0 and not result.stderr
        first,denied,previous,after=map(json.loads,result.stdout.splitlines())
        assert denied["ok"] is False and "Session exceeds" in str(denied) and previous["source"]=="6*7"
        assert first["result"]["numeric"]==after["result"]["numeric"]==42
    return dict(grants=report,grant_test=sha(grants),cases=[k for k,_,_ in errors],
                recovered=dict(cli=len(errors),mcp=len(errors),session=len(errors)),
                source_bytes=size,session_preserved=True)


if __name__=="__main__":
    print(json.dumps(exercise(Path(sys.argv[1]).resolve()),indent=2,sort_keys=True))
