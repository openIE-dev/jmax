"""Verify the common Linux launcher boundary on each command, then recover in a fresh job."""
from pathlib import Path
import hashlib, json, os, sys, tempfile
root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root/"examples/conformance/release-rc6"))
from offline import launch, MAX_INPUT
exe=Path(sys.argv[1]).resolve()
catalog=json.loads((root/"conformance/evidence/release-rc6/linux/surface.json").read_text())
commands=catalog["help"]
if len(set(commands))!=99 or catalog["binary"]!=hashlib.sha256(exe.read_bytes()).hexdigest():
    raise ValueError("Expected qualified Linux binary and command inventory")
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    Path("private.csv").write_text("sessionId=FAKE_VALUE")
    Path("long.csv").write_bytes(b"1"*(MAX_INPUT+1))
    Path("input.csv").write_text("1,2,3")
    Path("alias.csv").symlink_to("input.csv")
    denied={}
    for name in commands:
        cmd=name.split()
        for label,files,more,payload in [
            ("argument bytes",[],["x"*65536],b""),
            ("argument count",[],["0"]*1024,b""),
            ("payload",[],[],b"x"*(MAX_INPUT+1)),
            ("file bytes",["long.csv"],[],b""),
            ("selected credential",["private.csv"],[],b""),
            ("credential argument",[],["clientSecret=FAKE_VALUE"],b""),
            ("link",["alias.csv"],[],b""),
            ("duplicate",["input.csv"]*2,[],b""),
        ]:
            try:
                launch(exe,files,cmd+more,payload)
            except (ValueError,OSError) as error:
                if 'FAKE_VALUE' in str(error):
                    raise ValueError("unexpected disclosure")
                denied[label]=denied.get(label,0)+1
            else:
                raise ValueError((name,label))
        code,stdout,stderr=launch(exe,[],cmd+['--help'],b'')
        if code or b"Usage:" not in stdout or stderr:
            raise ValueError("recovery for "+name)
    print(json.dumps({"binary":catalog["binary"],"denied":denied,"help_after_rejection":len(commands)},indent=2))
