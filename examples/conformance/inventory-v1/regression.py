from pathlib import Path
import json,sys,tempfile,subprocess
exe=Path(sys.argv[1]).resolve()
reject=["clamp(3,4,1)","clamp(1,2)","clamp(1,2,3,4)","clamp([1],0,5)",
        "zeros(3)","ones(-1,1)","identity(2.5)","eye(1001)","zeros(1,1000001)",
        "dot([1],[1,2])","trace([[2,3]])","matmul(eye(2),eye(3))"]
ok={"clamp(5,1,3)":3,"clamp(-2,1,3)":1,"clamp(2,1,3)":2,"clamp(9,2,2)":2,
    "clamp(1.25,0.5,2.0)":1.25,"trace(eye(3))":3,"dot([1,2],[2,3])":8,
    "trace(matmul(ones(2,3),ones(3,2)))":6}
for test in reject+list(ok):
    p=subprocess.run([exe,"eval",test],capture_output=True,text=True,timeout=5)
    if test in ok:
        assert p.returncode==0 and float(p.stdout)==ok[test],(test,p)
    else:
        assert p.returncode in (1,2) and not p.stdout and p.stderr.strip() and "panicked" not in p.stderr,(test,p)
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"input.jmnb"
        path.write_text(json.dumps({"schema":"jmax.notebook.v1","cells":[dict(type="code",source=test)]}))
        run=subprocess.run([exe,"notebook",path,"--fresh","--json"],timeout=5,text=True,capture_output=True)
        row=json.loads(run.stdout)
        if test in ok:assert row["ok"] and row["result"]["numeric"]==ok[test],row
        else:assert not row["ok"] and row["error"],row
Path("result/regression.json").write_text(json.dumps(dict(accepted=ok,rejected=reject),indent=2)+"\n")
print("PASS",len(ok),"positive and",len(reject),"negative controls in eval and notebook")
