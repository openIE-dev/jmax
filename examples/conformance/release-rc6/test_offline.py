"""Run the local CLI and MCP policy on synthetic inputs with both approval layers."""
import json, os, sys, unittest, tempfile
from pathlib import Path
from offline import launch, MAX_INPUT

engine, controls = (Path(s).resolve() for s in sys.argv[1:3])
class Offline(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.addCleanup(os.chdir,os.getcwd())
        os.chdir(t.name)
        Path("table.csv").write_text("1,2,3\n")
        Path("sibling.csv").write_text("JMAX_TEST_MARKER")
        Path("value.jm").write_text("6*7")
        Path("link.csv").symlink_to("sibling.csv")

    def test_controls(self):
        os.environ["JMAX_TEST_MARKER"]="outside"
        code,out,err=launch(controls,["table.csv"],["eval"],b"")
        self.assertEqual(code,0,err)
        self.assertIn(b"loopback-only",out)

    def test_scoped(self):
        rc,out,_=launch(engine,[],["run","value.jm"],b"")
        self.assertNotEqual(rc,0)
        self.assertNotIn(b"42",out)
        rc,out,_=launch(engine,["value.jm"],["run","value.jm"],b"")
        self.assertEqual((rc,out.strip()),(0,b"42"))

    def test_limits(self):
        Path("big").write_bytes(b"a"*(MAX_INPUT+1))
        for inputs in [["big"],["link.csv"],["../value.jm"],["/tmp/a"],["table.csv"]*2]:
            with self.assertRaises((ValueError,OSError)):
                launch(engine,inputs,["eval","1"],b"")
        with self.assertRaises(ValueError):
            launch(engine,[],["mcp"],b"x"*(MAX_INPUT+1))
        with self.assertRaises(ValueError):
            launch(engine,[],["eval","x"*65536],b"")
        self.assertEqual(launch(engine,[],["eval","6*7"],b"")[0],0)

    def test_protocol(self):
        def packet(i,name,**args):
            return json.dumps(dict(id=i,method="tools/call",params=dict(name=name,arguments=args))).encode()+b"\n"
        payload=packet(1,"stats",file="table.csv")+packet(2,"stats",file="sibling.csv")+packet(3,"stats",file="table.csv")
        flags=["mcp","--read","table.csv","--allow-tool","stats"]
        for grants in ([],["table.csv"]):
            code,out,err=launch(engine,grants,flags,payload)
            self.assertNotIn(b"JMAX_TEST_MARKER",out+err)
            if grants:
                self.assertEqual(code,0,err)
                self.assertEqual([json.loads(r)["result"]["isError"] for r in out.splitlines()],[False,True,False])
            else:
                self.assertNotEqual(code,0)
        code,out,err=launch(engine,[],["mcp"],packet(4,"eval",expr="password=CANARY")+packet(5,"eval",expr="6*7"))
        self.assertEqual(code,0,err)
        self.assertNotIn(b"CANARY",out+err)
        self.assertEqual([json.loads(r)["result"]["isError"] for r in out.splitlines()],[True,False])

if __name__=="__main__":
    unittest.main(argv=[sys.argv[0]],verbosity=2)
