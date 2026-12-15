import copy
import unittest
from gate import assess, SCRIPTS
from workloads import SPEC, HERE, fingerprint, source, edits, order, expected, digest_inputs


def fixture():
    roles=SPEC["roles"]
    machine=dict(cpu=SPEC["cpu"],arch="x86_64",versions={k:k for k in roles},
                 binaries={k:str(i)*64 for i,k in enumerate(roles)},
                 inputs={name:fingerprint(HERE/name) for name in SCRIPTS})
    blocks=[]
    for i in range(SPEC["rounds"]):
        for t in SPEC["workloads"]:
            for k in order(i,t):
                blocks.append(dict(task=t,round=i,role=k,inputs=digest_inputs(k,t,i),peak_kib=10000,
                                   requests=[[j,expected(t,j),10000] for j in edits(i)]))
    return dict(machine=machine,blocks=blocks)


def slow(log,metric,ticks):
    for b in log["blocks"]:
        if b["role"]!="candidate" or b["task"]!="delivery":
            continue
        if metric=="peak_kib":
            b[metric]=ticks
        elif metric=="cold_ns":
            b["requests"][0][2]=ticks
        else:
            width=2 if metric=="tail_ns" else 12
            for request in b["requests"][-width:]:
                request[2]=ticks


class Gate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=fixture()

    def test_thresholds(self):
        for metric,ratio in SPEC["max_ratio"].items():
            with self.subTest(metric=metric):
                raw=copy.deepcopy(self.raw)
                ticks=round(ratio*10000)
                slow(raw,metric,ticks)
                self.assertTrue(assess(raw)["passed"])
                slow(raw,metric,ticks+1)
                report=assess(raw)
                self.assertFalse(report["passed"])
                self.assertEqual(report["regressions"],[["delivery",metric]])

    def test_missing_or_invalid(self):
        for mutate in (lambda a:a.pop(),lambda a:a.reverse(),lambda a:a[0].update(peak_kib=-1),
                       lambda a:a[1].update(inputs=""),lambda a:a[-1]["requests"].pop(),
                       lambda a:a[2]["requests"][1].__setitem__(1,float("nan")),
                       lambda a:a[0]["requests"][2].__setitem__(2,0)):
            raw=copy.deepcopy(self.raw)
            mutate(raw["blocks"])
            with self.assertRaises(ValueError):
                assess(raw)

    def test_same_jmax_queries_without_replays(self):
        for task in SPEC["workloads"]:
            for role in SPEC["roles"]:
                queries=[source(role,task,n) for i in range(SPEC["rounds"]) for n in edits(i)]
                self.assertEqual(len(queries),len(set(queries)))
                if role=="baseline":
                    control=queries
                if role=="candidate":
                    self.assertEqual(control,queries)


if __name__=="__main__":
    unittest.main()
