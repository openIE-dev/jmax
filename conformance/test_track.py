import json
import csv
import io
import tempfile
import shutil
import unittest
from pathlib import Path
from track import BASE, score, tally, render


class Coverage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)/'conformance'
        shutil.copytree(BASE, self.base)
        for name in ("window-v1", "survival-v1", "browser-rc5", "delivery-rc5", "workflows-rc5", "release-rc6", "release-rc7", "release-rc8", "release-rc9", "release-rc10", "release-rc11", "release-rc12", "release-rc13", "browser-rc13", "release-rc14", "release-rc15", "replay-rc15", "session-rc15", "latency-rc16", "pressure-rc16", "session-rc17", "square-rc18", "startup-rc18", "fair-rc18", "paired-rc19", "worker-rc21", "stream-rc23", "isolation-v1", "latency-rc24", "typed-rc25"):
            study = Path("examples/conformance") / name
            shutil.copytree(BASE.parent/study, self.base.parent/study)
        self.results = self.base/'results.json'
        self.version = json.loads((self.base/'baseline.json').read_text())["version"]

    def test_reject_changed_paired_packets(self):
        import paired_replay
        from track import digest, load
        paired_replay.check(self.base,load,digest)
        for item in ("linux/tier2/fresh2.json.gz","local20/linux2/tier0/confirm1.json.gz",
                     "local21/linux2/tier2/fresh0.json.gz","history.csv","cuda/receipt.json",
                     "cuda/result.json","dense.json","reviewed.json","totals.json"):
            p=self.base/"evidence/paired-rc19"/item
            old=p.read_bytes()
            p.write_bytes(old+b"x")
            with self.assertRaisesRegex(ValueError,"Paired session"):
                paired_replay.check(self.base,load,digest)
            p.write_bytes(old)

    def test_worker_records(self):
        import worker_replay
        from track import digest, load
        worker_replay.check(self.base,load,digest)
        for item in ("linux/tier0/fresh2.json.gz","linux2/tier2/original0.score.json",
                     "windows/result.json.gz","windows/receipt.json","reviewed.json",
                     "arm64/native.json","comparisons.json","totals.json"):
            p=self.base/"evidence/worker-rc21"/item
            original=p.read_bytes()
            p.write_bytes(original+b"x")
            with self.assertRaisesRegex(ValueError,"Worker study"):
                worker_replay.check(self.base,load,digest)
            p.write_bytes(original)

    def test_status_records(self):
        import status_replay
        from track import digest, load
        status_replay.check(self.base,load,digest)
        for item in ("windows.json","environment.json","windows/native-report.json","windows/windows-limits.json",
                     "reference-grid.json","worker-results.json","arm64/native-report.json",
                     "arm64/limits.json","arm64/integrals.json","arm64/rf.json","arm64/marker.json","arm64/science.json"):
            path=self.base/"evidence/latency-rc24"/item
            original=path.read_bytes()
            try:
                path.write_bytes(original+b"x")
                with self.assertRaisesRegex(ValueError,"Status study"):
                    status_replay.check(self.base,load,digest)
            finally:
                path.write_bytes(original)

    def test_typed_records(self):
        import requests_replay
        from track import digest, load
        requests_replay.check(self.base,load,digest)
        for item in ("mac-arm64/native-report.json","mac-arm64/integrals.json","mac-arm64/limits.json",
                     "mac-arm64/history.json","mac-arm64/grants.json","mac-arm64/json-limits.json",
                     "linux/history.json","linux/isolated.json","linux/json-limits.json","linux/grants.json",
                     "linux2/native-report.json","arm64/direct.json","windows.json","environment.json","windows/native-report.json","windows/windows-limits.json",
                     "reference-grid.json","worker-results.json","arm64/native-report.json",
                     "arm64/limits.json","arm64/integrals.json","arm64/rf.json","arm64/marker.json","arm64/science.json"):
            path=self.base/"evidence/typed-rc25"/item
            original=path.read_bytes()
            try:
                path.write_bytes(original+b"x")
                with self.assertRaisesRegex(ValueError,"Typed study"):
                    requests_replay.check(self.base,load,digest)
            finally:
                path.write_bytes(original)

    def test_scan_records(self):
        import scan_replay
        from track import digest, load
        scan_replay.check(self.base,load,digest)
        for item in ("linux/tier0/fresh2.json.gz","linux2/tier2/original0.score.json",
                     "linux/json-limits.json","linux2/lifecycle.json","distribution.json",
                     "arm64/native.json","comparisons.json","totals.json","changes.json",
                     "status24/isolated.json","status24/json-limits.json","status24/refusals.json"):
            p=self.base/"evidence/stream-rc23"/item
            original=p.read_bytes()
            p.write_bytes(original+b"x")
            with self.assertRaisesRegex(ValueError,"Stream study"):
                scan_replay.check(self.base,load,digest)
            p.write_bytes(original)

    def test_reject_changed_fair_packets(self):
        import fair_replay
        from track import digest, load
        fair_replay.check(self.base,load,digest)
        for item in ("linux/tier2/fresh2.json.gz","reference/r.tsv","slots.json","totals.json"):
            p=self.base/"evidence/fair-rc18"/item
            old=p.read_bytes()
            p.write_bytes(old+b"x")
            with self.assertRaisesRegex(ValueError,"Fair session"):
                fair_replay.check(self.base,load,digest)
            p.write_bytes(old)

    def test_reject_changed_startup_packets(self):
        import startup_replay
        from track import digest, load
        startup_replay.check(self.base,load,digest)
        for item in ("linux/fresh2.json.gz","linux2/assistant-budgets.json","worker-results.json"):
            p=self.base/"evidence/startup-rc18"/item
            old=p.read_bytes()
            p.write_bytes(old+b"x")
            with self.assertRaisesRegex(ValueError,"Startup session"):
                startup_replay.check(self.base,load,digest)
            p.write_bytes(old)

    def test_reject_changed_square_packets(self):
        import square_replay
        from track import digest, load
        square_replay.check(self.base,load,digest)
        for item in ("linux/free/fresh2.json.gz","linux2/assistant-notebooks.json","linux2/squares.json"):
            p=self.base/"evidence/square-rc18"/item
            old=p.read_bytes()
            p.write_bytes(old+b"x")
            with self.assertRaisesRegex(ValueError,"Square session"):
                square_replay.check(self.base,load,digest)
            p.write_bytes(old)

    def test_reject_changed_range_packets(self):
        import session17_replay
        from track import digest, load
        session17_replay.check(self.base,load,digest)
        for item in ("linux/original2.json.gz","linux2/bounds.json","linux2/history.json"):
            p=self.base/"evidence/session-rc17"/item
            old=p.read_bytes()
            p.write_bytes(old+b"x")
            with self.assertRaisesRegex(ValueError,"Range session"):
                session17_replay.check(self.base,load,digest)
            p.write_bytes(old)
    def test_reject_changed_sustained_packets(self):
        import pressure_replay
        from track import digest, load
        pressure_replay.check(self.base,load,digest)
        for item in ("linux/cycle2.json.gz","linux2/bounds.json","linux2/rebuild.log"):
            p=self.base/"evidence/pressure-rc16"/item
            old=p.read_bytes()
            p.write_bytes(old+b"x")
            with self.assertRaisesRegex(ValueError,"Pressure replay"):
                pressure_replay.check(self.base,load,digest)
            p.write_bytes(old)

    def test_reject_changed_range_telemetry_or_driver(self):
        import range_replay
        from track import digest, load
        range_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/latency-rc16/linux2/range.json",
                  self.base/"evidence/latency-rc16/linux/control.score.json",
                  self.base.parent/"examples/conformance/latency-rc16/score.py"):
            data=f.read_bytes()
            f.write_bytes(data+b"x")
            with self.assertRaisesRegex(ValueError,"Range replay"):
                range_replay.check(self.base, load, digest)
            f.write_bytes(data)

    def test_reject_changed_session_receipt_or_driver(self):
        import session_replay
        from track import digest, load
        session_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/session-rc15/studies/simulink.csv",
                  self.base/"evidence/session-rc15/studies/rf.csv",
                  self.base.parent/"examples/conformance/session-rc15/rf.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Session replay"):
                session_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_field_receipt_or_driver(self):
        import field_replay
        from track import digest, load
        field_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/replay-rc15/linux/launch.json",
                  self.base.parent/"examples/conformance/replay-rc15/placement.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Field replay"):
                field_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_guard_receipt_or_driver(self):
        import guard_replay
        from track import digest, load
        guard_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/release-rc15/linux/equivalence.json",
                  self.base.parent/"examples/conformance/release-rc15/guard.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Guard replay"):
                guard_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_tile_receipt_or_driver(self):
        import tile_replay
        from track import digest, load
        tile_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/release-rc14/linux/equivalence.json",
                  self.base.parent/"examples/conformance/release-rc14/guard.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Tile replay"):
                tile_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_sweep_receipt_or_driver(self):
        import sweep_replay
        from track import digest, load
        sweep_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/browser-rc13/linux/guides.json",
                  self.base.parent/"examples/conformance/browser-rc13/resident.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Sweep replay"):
                sweep_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_solver_receipt_or_driver(self):
        import solver_replay
        from track import digest, load
        solver_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/release-rc13/mac/payload.json",
                  self.base.parent/"examples/conformance/release-rc13/payload.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Solver replay"):
                solver_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_cpu_receipt_or_driver(self):
        import cpu_replay
        from track import digest, load
        cpu_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/release-rc12/mac/payload.json",
                  self.base.parent/"examples/conformance/release-rc12/payload.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "CPU replay"):
                cpu_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_typed_receipt_or_driver(self):
        import typed_replay
        from track import digest, load
        typed_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/release-rc11/mac/privacy.json",
                  self.base.parent/"examples/conformance/release-rc11/privacy.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Typed replay"):
                typed_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_job_receipt_or_driver(self):
        import job_replay
        from track import digest, load
        job_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/release-rc10/mac/job.json",
                  self.base.parent/"examples/conformance/release-rc10/job.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Job replay"):
                job_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_meter_receipt_or_driver(self):
        import meter_replay
        from track import digest, load
        meter_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/release-rc9/mac/meter.json",
                  self.base.parent/"examples/conformance/release-rc9/meter.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Meter replay"):
                meter_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_stream_receipt_or_driver(self):
        import stream_replay
        from track import digest, load
        stream_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/release-rc8/mac2/stream.json",
                  self.base.parent/"examples/conformance/release-rc8/protocol.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Stream replay"):
                stream_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_native_receipt_or_driver(self):
        import native_replay
        from track import digest, load
        native_replay.check(self.base, load, digest)
        for f in (self.base/"evidence/release-rc7/mac2/native.json",
                  self.base.parent/"examples/conformance/release-rc7/exercise.py"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Native replay"):
                native_replay.check(self.base, load, digest)
            f.write_bytes(original)

    def test_reject_changed_browser_receipt_or_driver(self):
        import browser_replay
        from track import digest
        browser_replay.check(self.base, digest)
        for f in (self.base/"evidence/browser-rc5/browser.log",
                  self.base.parent/"examples/conformance/browser-rc5/replay.sh"):
            original = f.read_bytes()
            f.write_bytes(original + b"x")
            with self.assertRaisesRegex(ValueError, "Browser replay"):
                browser_replay.check(self.base, digest)
            f.write_bytes(original)

    def change(self, **changes):
        self.results.write_text(json.dumps({**json.loads(self.results.read_text()), **changes}))

    def test_profiler_rejects_inconsistent_runs(self):
        from profile_reference import check_runs
        import copy
        meta = json.loads((self.base/'baseline.json').read_text())
        tag = meta['profile_web'][:12]
        data = json.loads((self.base/'evidence'/self.version/f'profile-{tag}.json').read_text())
        check_runs(data['runs'], data['kernel'])
        for change in ('sum','reading','estimate','result','source','viewport','cache'):
            with self.subTest(change=change), self.assertRaises(ValueError):
                runs = copy.deepcopy(data['runs'])
                pair = runs['live-390']
                cell = pair['studio']['cells'][0]
                if change == 'sum':
                    cell['fresh']['other']['bytes'] += 1
                elif change == 'reading':
                    pair['meter']['cells'][0]['fresh']['energy']['joules'] = 1
                elif change == 'estimate':
                    pair['notebook']['cells'][1]['fresh']['energy']['watts'] = 21
                elif change == 'result':
                    cell['repeat']['resultHash'] = '0'*64
                elif change == 'source':
                    cell['sourceHash'] = '0'*64
                elif change == 'viewport':
                    del runs['web-1350']
                else:
                    cell['repeat']['reused'] = 0
                check_runs(runs, data['kernel'])

    def test_project_replay_rejects_modified_permission_matrix(self):
        import project_replay
        from track import load, digest
        path = self.base / "evidence" / project_replay.ID / "linux/permissions.json"
        matrix = load(path)
        matrix["denied_pairs"] -= 1
        path.write_text(json.dumps(matrix))
        with self.assertRaisesRegex(ValueError, "linux/permissions.json"):
            project_replay.check(self.base, load, digest)

    def test_kit_rejects_modified_study_results(self):
        import qualification_evidence as kit
        from track import load, digest
        path = self.base / "evidence" / kit.ID / "mac/results.json"
        data = load(path)
        data["rehearsals"]["participants"] = 1
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "mac/results.json"):
            kit.check(self.base, load, digest)

    def test_multirate_reference_import(self):
        # These are synthetic parser fixtures. They cannot certify an external run.
        import contextlib
        from hybrid_reference import compare_simulink, sampled
        samples, events = sampled()
        def encode(values):
            return ','.join(str(float(v)) if not isinstance(v, str) else v for v in values)+'\n'
        trace = 'time_s,b7,b8\n'+''.join(map(encode, samples))
        transitions = 'time_s,block,event,before,after,b7,b8\n'+''.join(map(encode, events))
        lines = ['time_s,voltage_V,action_V_per_s\n']
        for i in range(241):
            t, voltage, action = map(float, samples[i//5])
            lines.append(encode([i/100, voltage+(i/100-t)*action, action]))
        path = self.base/'synthetic.csv'
        path.write_text(''.join(lines))
        with contextlib.redirect_stdout(io.StringIO()):
            compare_simulink(path, trace, transitions)
        for idx, replacement in [(0, 'time,voltage,control\n'), (241, ''), (24, '0.24,0,0\n'), (2, '0.01,5,1\n'),
                                 (38, '0.37,100,0\n'), (65, '0.64,0,nan\n'), (81, '0.8,2,1\n')]:
            changed = lines.copy()
            changed[idx] = replacement
            path.write_text(''.join(changed))
            with self.subTest(row=idx), self.assertRaises(ValueError):
                compare_simulink(path, trace, transitions)

    def test_generated_controller(self):
        from track import validate_controller
        meta = json.loads((self.base/'baseline.json').read_text())
        tag = meta['web'][:12]
        name, log = f'controller-{tag}.json', f'controller-{tag}.log'
        files = {f:(self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in (name, log, f'site-{tag}.log')}
        validate_controller(files, meta)
        for problem in ('time','event','missing','action','generator','target','sil','rebuild','architecture','binary'):
            receipt = json.loads('\n'.join(files[name]))
            values = receipt['cases']['coincident']
            logs = list(files[log])
            if problem=='time':
                values['target.csv']=values['target.csv'].replace('600000000,','600000001,',1)
            elif problem=='event':
                values['events.csv']=values['events.csv'].replace('b5,sample','b2,sample',1)
            elif problem=='missing':
                del receipt['cases']['sampled']
            elif problem=='action':
                for field in ('target.csv','sil.csv'):
                    lines=values[field].splitlines()
                    cols=lines[3].split(',')
                    cols[4]='nan'
                    lines[3]=','.join(cols)
                    values[field]='\n'.join(lines)+'\n'
            elif problem=='generator':
                values['controller.rs']+='// changed'
            else:
                prefix={'target':'target host:', 'sil':'sil machine', 'rebuild':'production Local PASS',
                        'architecture':'target machine', 'binary':'target '}[problem]
                logs=[s for s in logs if not (s.startswith(prefix) and (problem!='binary' or s.endswith('/plant')))]
            with self.subTest(problem=problem), self.assertRaises(ValueError):
                validate_controller({**files,name:[json.dumps(receipt)],log:logs},meta)

    def test_composition_replay(self):
        from composition_reference import validate_composition
        meta = json.loads((self.base/'baseline.json').read_text())
        name, log = 'composition-0.2.0.json', 'composition-0.2.0.log'
        records = {f:(self.base/'evidence'/self.version/f).read_text().splitlines()
                   for f in (name, log, 'packages-0.1.0.json')}
        validate_composition(records, meta)
        for case in ('graph','stable','alloc','compile','bytes','time','first','warm','model','archive',
                     'julia','julia_type','input','lock','library','revision','platform','No matching method',
                     'Ambiguous method','REJECT source','SIGNATURE dual','Model name'):
            with self.subTest(case=case):
                evidence = dict(records)
                doc = json.loads('\n'.join(records[name]))
                run = doc['runs']['linux-x86_64']
                profile = run['profiles']['dd_slope']
                if case == 'graph':
                    profile['functions'][-1]['calls'] = ['grid__net$2']
                elif case == 'stable':
                    profile['stable'] = False
                elif case == 'alloc':
                    profile['warm'][4]['allocations'] += 1
                elif case == 'compile':
                    profile['compile']['ns'] = 0
                elif case == 'bytes':
                    profile['warm'][0]['bytes'] = -1
                elif case == 'time':
                    profile['warm'][1]['ns'] += 1
                elif case == 'first':
                    profile['first']['allocations'] = 0
                elif case == 'warm':
                    profile['warm'].pop()
                elif case == 'model':
                    profile['scalar'] = 295.0
                elif case == 'archive':
                    doc['assets']['windows-x86_64']['binary'] = 'a'*64
                elif case == 'julia':
                    doc['julia']['fd_slope'] = doc['julia']['dd_slope']
                elif case == 'julia_type':
                    doc['julia']['df_value'] = doc['julia']['df_value'].replace('Float64','Dual')
                elif case == 'input':
                    doc['programs']['df_value'] += ' '
                elif case == 'lock':
                    run['lock'] = doc['runs']['macos-aarch64']['lock']
                elif case == 'library':
                    doc['inputs']['sources/dual/lib.jm'] += ' '
                elif case == 'revision':
                    doc['release'] = '0'*40
                elif case == 'platform':
                    del doc['runs']['linux-aarch64']
                else:
                    evidence[log] = [s for s in records[log] if case not in s]
                evidence[name] = [json.dumps(doc)]
                with self.assertRaises(ValueError):
                    validate_composition(evidence, meta)

    def test_bridge_replay(self):
        from track import validate_bridge
        meta = json.loads((self.base/'baseline.json').read_text())
        name, log = 'bridge-0.1.0.json', 'bridge-0.1.0.log'
        original = {f:(self.base/'evidence'/self.version/f).read_text().splitlines()
                    for f in (name, log, 'learn-'+meta['web'][:12]+'.json')}
        validate_bridge(original, meta)
        for case in ('product','sums','table','machine','model','platform','binary','solar','release',
                     'thread transfer','4096 cycles','PASS Python to C','ASan','NumPy','shared_ownership'):
            with self.subTest(case=case):
                evidence = dict(original)
                doc = json.loads('\n'.join(original[name]))
                run = doc['runs']['linux-aarch64']
                if case in ('product','sums'):
                    run[case][0] += 1
                elif case == 'table':
                    run['table'][0]['values'][2] = None
                elif case == 'machine':
                    run['machine'] = 'arm64'
                elif case == 'model':
                    run['predictions']['ridge'][2] += 0.01
                elif case == 'platform':
                    del doc['runs']['macos-x86_64']
                elif case == 'binary':
                    doc['assets']['windows-x86_64']['binary'] = 'f'*64
                elif case in ('solar','release'):
                    doc[case] += ' '
                else:
                    evidence[log] = [s for s in original[log] if case not in s]
                evidence[name] = [json.dumps(doc)]
                with self.assertRaises(ValueError):
                    validate_bridge(evidence, meta)

    def test_package_replay(self):
        from track import validate_packages
        meta = json.loads((self.base/'baseline.json').read_text())
        name, log = 'packages-0.1.0.json', 'packages-0.1.0.log'
        original = {f:(self.base/'evidence'/self.version/f).read_text().splitlines() for f in (name, log)}
        validate_packages(original, meta)
        for case in ('key','signature','build','platform','host','lock','dependency','source',
                     'offline','conflict','revoked','rollback','target','asset','revision'):
            with self.subTest(case=case):
                evidence = dict(original)
                doc = json.loads('\n'.join(original[name]))
                linux = doc['runs']['linux-aarch64']
                if case == 'key':
                    doc['policy']['publishers']['panel'] = []
                if case == 'signature':
                    doc['registry']['panel@1.0.0.jmx'] += ' '
                if case == 'asset':
                    doc['assets']['macos-aarch64']['archive'] = 'a'*64
                if case == 'revision':
                    doc['rust'] = 'a'*40
                if case == 'platform':
                    del doc['runs']['windows-x86_64']
                if case == 'host':
                    linux['lock'] = doc['runs']['linux-x86_64']['lock']
                if case == 'lock':
                    linux['lock'] += ' '
                if case in ('dependency','source'):
                    b = json.loads(linux['bundle'])
                    if case == 'source':
                        b['root']['source'] += ' '
                    else:
                        b['artifacts']['panel']['payload']['manifest']['dependencies']['power'] = '^2'
                    linux['bundle'] = json.dumps(b)
                for key, token in [('offline','linux-aarch64 OFFLINE'),('conflict','REJECT lock dependency conflict'),
                                   ('revoked','REJECT rollback revoked package'),('rollback','WATTS 288'),
                                   ('target','REJECT debian:bookworm'),('build','ARCHIVE jmax-pkg')]:
                    if key == case:
                        evidence[log] = [s for s in original[log] if token not in s]
                evidence[name] = [json.dumps(doc)]
                with self.assertRaises(ValueError):
                    validate_packages(evidence, meta)

    def test_learning_replay(self):
        from track import validate_learning
        meta = json.loads((self.base/'baseline.json').read_text())
        tag = meta['web'][:12]
        name, log = f'learn-{tag}.json', f'learn-{tag}.log'
        original = {f:(self.base/'evidence'/self.version/f).read_text().splitlines()
                    for f in (name, log, f'site-{tag}.log')}
        validate_learning(original, meta)
        for case in ('seed', 'rows', 'leak', 'metrics', 'class', 'cluster', 'coefficient', 'prediction',
                     'features', 'shape', 'width', 'revision', 'engine', 'stale', 'native', 'file', 'refit'):
            with self.subTest(case=case):
                files = dict(original)
                item = json.loads('\n'.join(files[name]))
                native = item['native']
                fold = native['ridge']['out']['folds'][0]
                if case == 'seed':
                    fold['fitted']['seed'] += 1
                if case == 'rows':
                    fold['validation_rows'][0] = fold['validation_rows'][1]
                if case == 'leak':
                    fold['fitted']['mean'] = native['ridge']['out']['model']['mean']
                if case == 'metrics':
                    native['logistic']['out']['metrics']['brier'] += .01
                if case == 'class':
                    native['logistic']['prediction']['classes'][0] ^= 1
                if case == 'cluster':
                    native['kmeans']['out']['model']['parameters'][1][0] += .2
                if case == 'coefficient':
                    fold['fitted']['parameters'][0][0] += 1
                if case == 'revision':
                    item['web'] = '0'*40
                if case == 'engine':
                    item['wasm'] = '0'*64
                if case == 'file':
                    item['inputs']['ridge'] += ' '
                if case == 'stale':
                    del item['runs']['live']['390']
                if case == 'refit':
                    files[log] = [l.rsplit(' ', 1)[0]+' 1e-5' if l.startswith('PASS scikit-learn logistic ')
                                  else l for l in files[log]]
                if case == 'native':
                    files[log] = [l for l in files[log] if not l.startswith('PASS native ridge ')]
                for stage in item['runs'].values():
                    if case == 'width':
                        del stage['390']
                    if case == 'shape':
                        stage['1350']['ridge']['rejects'].pop()
                    if case == 'prediction':
                        stage['1350']['logistic']['prediction']['predictions'][0] += 1
                    if case == 'features':
                        stage['1350']['kmeans']['out']['model']['features'].reverse()
                files[name] = [json.dumps(item)]
                with self.assertRaises(ValueError):
                    validate_learning(files, meta)

    def test_project_replay(self):
        from track import validate_project
        meta = json.loads((self.base/'baseline.json').read_text())
        tag = meta['web'][:12]
        name, log = f'project-{tag}.json', f'project-{tag}.log'
        original = {f:(self.base/'evidence'/self.version/f).read_text().splitlines()
                    for f in (name, log, f'site-{tag}.log')}
        validate_project(original, meta)
        for case in ('parent','membership','wire','checkpoint','set','layout','sample','event',
                     'script','revision','native','engine','viewport','headless','stale'):
            files = dict(original)
            receipt = json.loads('\n'.join(files[name]))
            for stage in receipt['runs'].values():
                for data in stage.values():
                    doc = data['doc']
                    current = doc['current']
                    if case=='parent':
                        current['systems'][1]['parent']='root'
                    elif case=='membership':
                        current['owners']['b1']='s1'
                    elif case=='wire':
                        current['graph']['wires'][2]['from']='b1'
                    elif case=='checkpoint':
                        doc['versions'][0]['state']['graph']['blocks'][1]['value']=0.82
                    elif case=='set':
                        current['sets'][0]['values']['b1.at']=10
                    elif case=='layout':
                        current['graph']['blocks'][2]['y']+=1
                    elif case=='sample':
                        data['edited']=data['edited'].replace('0,0.1,0','0,nan,0',1)
                    elif case=='event':
                        data['events']=data['events'].replace('15,b1','16,b1')
                    elif case=='script':
                        data['script']=data['script'].replace('Station','Wrong')
                    elif case=='engine':
                        receipt['engine']['jmax_wasm.js']='a'*64
                    elif case=='revision':
                        receipt['rust']='a'*40
                    elif case=='native':
                        files[log]=[x for x in original[log] if not x.startswith('PASS native')]
                    elif case=='headless':
                        files[log]=[x for x in original[log] if not x.startswith('live PASS script station.jmds pilot')]
                    elif case=='stale':
                        receipt['runs']['live']['390']['base']=''
                if case=='viewport':
                    del stage['1350']
            files[name]=[json.dumps(receipt)]
            with self.subTest(case=case), self.assertRaises(ValueError):
                validate_project(files, meta)

    def test_hybrid_replay(self):
        from track import validate_hybrid
        meta = json.loads((self.base/'baseline.json').read_text())
        tag = meta['web'][:12]
        name = f'hybrid-{tag}.json'
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in (name, f'site-{tag}.log', f'hybrid-{tag}.log')}
        validate_hybrid(files, meta)
        for failure in ('time', 'kind', 'sample', 'coarse', 'diagnostic', 'kernel', 'revision',
                        'viewport', 'statistics', 'nonfinite', 'mismatch'):
            data = json.loads('\n'.join(files[name]))
            for stage in data['runs'].values():
                run = stage['390']
                if failure == 'time':
                    run['hybrid']['events'] = run['hybrid']['events'].replace('0,b4,on', '0.01,b4,on', 1)
                elif failure == 'kind':
                    run['sampled']['events'] = run['sampled']['events'].replace('sample', 'step', 1)
                elif failure == 'sample':
                    run['sampled']['csv'] = run['sampled']['csv'].replace('0,2,-1.6', '0,1,-1.6', 1)
                elif failure == 'coarse':
                    del run['coarse']
                elif failure == 'diagnostic':
                    run['diagnostics'].pop()
                elif failure == 'kernel':
                    data['wasm'] = '0'*64
                elif failure == 'revision':
                    data['rust'] = 'f'*40
                elif failure == 'viewport':
                    del stage['1350']
                elif failure == 'statistics':
                    run['hybrid']['result'] = 'Completed'
                elif failure == 'nonfinite':
                    run['coarse'] = run['coarse'].replace('0,b4,on', 'nan,b4,on', 1)
                else:
                    data['runs']['live']['1350']['coarse'] = ''
            with self.subTest(failure=failure), self.assertRaises(ValueError):
                validate_hybrid({**files, name: [json.dumps(data)]}, meta)

    def test_diagram_replay(self):
        from track import validate_diagram
        meta = json.loads((self.base/'baseline.json').read_text())
        tag = meta['web'][:12]
        name = f'diagram-{tag}.json'
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in (name, f'site-{tag}.log', f'diagram-{tag}.log')}
        validate_diagram(files, meta)
        for failure in ('layout', 'wiring', 'trace', 'series', 'differ', 'kernel', 'revision', 'widths'):
            data = json.loads('\n'.join(files[name]))
            for stage in data['runs'].values():
                run = stage['390']
                if failure == 'layout':
                    run['draft']['blocks'][3]['x'] += 1
                elif failure == 'wiring':
                    run['draft']['wires'][0]['to'] = 'b3'
                elif failure == 'trace':
                    run['loop']['data'][55][1] += 0.01
                elif failure == 'series':
                    run['solar']['data'].pop()
                elif failure == 'differ':
                    data['runs']['live']['1350']['custom']['data'][0][1] += 1
                elif failure == 'kernel':
                    data['wasm'] = '0'*64
                elif failure == 'revision':
                    data['rust'] = 'f'*40
                else:
                    del stage['1350']
            with self.subTest(failure=failure), self.assertRaisesRegex(ValueError, failure):
                validate_diagram({**files, name: [json.dumps(data)]}, meta)

    def test_iq_replay(self):
        from track import validate_iq
        meta = json.loads((self.base/'baseline.json').read_text())
        tag = meta['web'][:12]
        name = f'iq-{tag}.json'
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in (name, f'site-{tag}.log', f'iq-rust-{tag}.log')}
        validate_iq(files, meta)
        for failure in ('budget', 'frames', 'spectrum', 'kernel', 'reference', 'widths'):
            data = json.loads('\n'.join(files[name]))
            run = data['runs']['live']['390']
            if failure == 'budget':
                for row in run['serial'][-2:]:
                    row[2] = 121
            elif failure == 'frames':
                run['replay'].pop()
            elif failure == 'spectrum':
                run['db'][201] += 0.01
            elif failure == 'kernel':
                data['wasm'] = '0'*64
            elif failure == 'reference':
                data['calibration'][4] = 0
            else:
                del data['runs']['web']['1350']
            with self.subTest(failure=failure), self.assertRaisesRegex(ValueError, failure):
                validate_iq({**files, name: [json.dumps(data)]}, meta)

    def test_replaced_browser_receipt(self):
        snapshot = self.base/'revisions/003/0.1.16'
        (snapshot/'evidence/modem.log').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'Changed evidence modem.log'):
            score(self.base, snapshot)

    def test_signal_vectors(self):
        from track import validate_replay
        _, meta, _ = score(self.base)
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in meta['files']}
        log = files["filters.log"]
        phase = next(s for s in log if s.startswith("VECTOR fresh iir phase "))
        altered = phase.split()
        values = json.loads(altered[6])
        values[23] += 1e-6
        altered[6] = json.dumps(values,separators=(",",":"))
        for source, replacement, reason in [
            (phase, " ".join(altered), "reference mismatch"),
            (phase, "", "Missing"),
            ("VECTOR incremental psd density 33 ", "VECTOR incremental psd density 32 ", "length"),
            ("OUTPUT incremental rate 0.0 ", "OUTPUT incremental rate nan ", "chart"),
            ("Notebook SHA256 ", "Notebook SHA256 0", "inputs"),
        ]:
            files["filters.log"] = [line.replace(source,replacement) for line in log]
            with self.assertRaisesRegex(ValueError, reason):
                validate_replay(files,meta,"N02")

    def test_seeded_receiver_replay(self):
        from track import validate_replay
        _, meta, _ = score(self.base)
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in meta['files']}
        original = files["modem.log"]
        for field in (2,3,4,5,6,7,8,9,10,11,12,13,14,15,16):
            files["modem.log"]=list(original)
            index=next(i for i,s in enumerate(original) if s.startswith("FRAME incremental 770 "))
            frame=original[index].split()
            frame[field]=str(float(frame[field])+0.01)
            files["modem.log"][index]=" ".join(frame)
            with self.assertRaisesRegex(ValueError, "channel parameters|tolerance"):
                validate_replay(files,meta,"N03")
        files["modem.log"]=[s for s in original if not s.startswith("FRAME fresh 101 ")]
        with self.assertRaisesRegex(ValueError, "Missing receiver frame"):
            validate_replay(files,meta,"N03")
        files["modem.log"]=["Largest browser difference nan" if s.startswith("Largest browser") else s
                            for s in original]
        with self.assertRaisesRegex(ValueError, "Browser receiver mismatch"):
            validate_replay(files,meta,"N03")

    def alter_matrix(self, name, mutate):
        from track import digest
        manifest = self.base / "matrix.json"
        meta = json.loads(manifest.read_text())
        p = self.base / "evidence" / meta["version"] / name
        if name.endswith(".json"):
            data = json.loads(p.read_text())
            mutate(data)
            p.write_text(json.dumps(data))
        else:
            p.write_text(mutate(p.read_text()))
        meta["files"][name] = digest(p)
        manifest.write_text(json.dumps(meta))

    def test_array_and_matrix_coverage_do_not_change_baseline(self):
        baseline = score(self.base)[2]
        rows = list(csv.DictReader(io.StringIO(render(self.base)["completion.csv"])))
        self.assertEqual([r["id"] for r,b in zip(rows, baseline, strict=True)
                          if int(r["credit"]) != b["credit"]], ["A03", "A05", "B04", "B05", "C05", "E02", "E03", "E04", "E05", "F04", "F05", "G02", "G05", "H03", "H04", "I04", "J02", "J03", "J04", "J05", "K02", "K03", "K05", "L05", "M03", "M04", "M05", "O04", "Q02", "R02", "S05", "T03", "T04", "T05", "U04", "U05", "V05", "W04", "X01", "X04"])
        assignment = next(r for r in rows if r["id"] == "B05")
        self.assertEqual(assignment["note"], "Verified on 0.1.31.")
        self.assertIn("mutation-native.json", assignment["evidence"])
        self.assertIn("mutation-wasm.json", assignment["evidence"])
        self.assertIn("mutation-browser.json", assignment["evidence"])
        row = next(r for r in rows if r["id"] == "C05")
        self.assertEqual(row["note"], "Verified on 0.1.17.")
        self.assertEqual(row["credit"], "1")
        self.assertTrue(all("/0.1.17/" in url for url in row["evidence"].split()))

    def test_partial_release_cannot_double_count(self):
        rows = list(csv.DictReader(io.StringIO(render(self.base)["completion.csv"])))
        verified = {r["id"] for r in score(self.base)[2] if r["credit"]}
        verified.update(("A03", "A05", "C05", "I04", "J02", "J03", "J04", "J05", "K02", "K03", "K05", "L05", "M03", "M04", "M05", "O04", "Q02", "R02", "S05", "T03", "T04", "T05", "U04", "U05", "V05", "W04", "X01", "X04"))
        for version in ("0.1.17", "0.1.18", "0.1.19", "0.1.20", "0.1.21", "0.1.22", "0.1.23", "0.1.24", "0.1.25", "0.1.26", "0.1.27", "0.1.28", "0.1.29", "0.1.30", "0.1.31"):
            partial = score(self.base, self.base / "partial" / version)[2]
            verified.update(r["id"] for r in partial if r["credit"])
        self.assertEqual(verified, {r["id"] for r in rows if int(r["credit"])})
        for row in rows:
            if not int(row["credit"]):
                continue
            version = row["note"].split()[2].rstrip(".")
            self.assertTrue(all(f"/{version}/" in url for url in row["evidence"].split()))
        for key in ("C01","C02","C03","C04","C05","B04","B05","E02","E03","E04","E05","F04","F05","G02","G05","H03","H04"):
            self.assertIn(key, verified)
        latest = {r["id"] for r in rows if "Verified on 0.1.31." in r["note"]}
        self.assertEqual(latest, {r["id"] for r in partial if r["credit"]})

    def test_assignment_receipt_must_match_platform(self):
        from track import digest
        manifest = self.base / "partial/0.1.19/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.19/writes.log"
        lines = path.read_text().splitlines()
        lines[-1] = lines[-1].rsplit(" ", 1)[0] + " " + lines[-2].split()[-1]
        path.write_text("\n".join(lines) + "\n")
        meta["files"][path.name] = digest(path)
        manifest.write_text(json.dumps(meta))
        with self.assertRaisesRegex(ValueError, "Assignment checks"):
            render(self.base)

    def test_assignment_fix_does_not_close_mutation(self):
        rows = score(self.base, self.base / "partial/0.1.19")[2]
        assignment = next(row for row in rows if row["id"] == "B05")
        self.assertEqual(assignment["credit"], 0)

    def alter_array(self, name, mutate):
        from track import digest
        manifest = self.base / "partial/0.1.18/baseline.json"
        meta = json.loads(manifest.read_text())
        p = self.base / "evidence" / meta["version"] / name
        data = json.loads(p.read_text())
        mutate(data)
        p.write_text(json.dumps(data))
        meta["files"][name] = digest(p)
        manifest.write_text(json.dumps(meta))

    def alter_update(self, filename, change):
        from track import digest
        manifest = self.base / "partial/0.1.20/baseline.json"
        meta = json.loads(manifest.read_text())
        p = self.base / "evidence/0.1.20" / filename
        data = json.loads(p.read_text())
        change(data)
        p.write_text(json.dumps(data))
        meta["files"][filename] = digest(p)
        manifest.write_text(json.dumps(meta))

    def test_dataset_rejects_changed_coordinates_and_missing_pairs(self):
        from track import digest
        manifest = self.base / "partial/0.1.23/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.23/dataset-results.json"
        original = path.read_text()
        for defect in ("axis", "sample", "missing", "binary"):
            data = json.loads(original)
            sample = data["pairs"]["octave.h5/mat"]["sweep"]
            if defect == "axis":
                sample["shape"] = [2, 5]
            elif defect == "sample":
                sample["values"].reverse()
            elif defect == "missing":
                del data["pairs"]["base.rds/nc"]
            else:
                data["binary"] = "0"*64
            path.write_text(json.dumps(data))
            meta["files"][path.name] = digest(path)
            manifest.write_text(json.dumps(meta))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Dataset"):
                render(self.base)

    def test_streaming_memory_and_projection_evidence(self):
        from track import digest
        manifest = self.base / "partial/0.1.24/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.24/query-results.json"
        original = path.read_text()
        for defect in ("rss", "projection", "missing", "digest", "reused"):
            data = json.loads(original)
            queries = data["inputs"]["full"]["queries"]
            if defect == "rss":
                queries["identifier"]["peak_rss_kib"] = 131073
            elif defect == "projection":
                queries["boundary"]["columns"].reverse()
            elif defect == "missing":
                del queries["empty"]
            elif defect == "digest":
                queries["selected"]["sha256"] = "0"*64
            else:
                queries["nulls"] = data["inputs"]["small"]["queries"]["nulls"]
            path.write_text(json.dumps(data,indent=2))
            meta["files"][path.name] = digest(path)
            manifest.write_text(json.dumps(meta))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Streaming"):
                render(self.base)

    def test_inference_requires_numerical_and_sampling_evidence(self):
        from track import digest
        manifest = self.base / "partial/0.1.25/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.25/inference-results.json"
        original = path.read_text()
        for defect in ("binary", "replicates", "indices", "seed", "power", "adjustment", "interval", "effect"):
            data = json.loads(original)
            results = data["results"]
            if defect == "seed":
                results["percentile_19"]["seed"] = 20261215
            elif defect == "power":
                results["power_two.sample_8"]["power"] = 0.42
            elif defect == "adjustment":
                results["adjust"]["BY"].reverse()
            elif defect == "interval":
                results["binomial"]["interval"][1] = 1.0
            elif defect == "effect":
                results["paired"]["cohen_dz"] = 0.1
            else:
                data[defect] = "0"*64
            path.write_text(json.dumps(data,indent=2))
            meta["files"][path.name] = digest(path)
            manifest.write_text(json.dumps(meta))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Inference"):
                render(self.base)

    def test_models_require_reference_values_and_visible_tables(self):
        from track import digest
        manifest = self.base / "partial/0.1.26/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.26/models-results.json"
        report = path.with_name("report.html")
        html, original = report.read_text(), path.read_text()
        for defect in ("binary", "risk", "limits", "prior", "fit", "icc", "mass", "report"):
            data = json.loads(original)
            results = data["results"]
            if defect == "risk":
                results["outages"]["curve"][1]["risk"] -= 1
            elif defect == "limits":
                results["outages"]["curve"][0]["interval"].reverse()
            elif defect == "fit":
                results["power"]["converged"] = False
            elif defect == "icc":
                results["power"]["icc"] = 0.5
            elif defect == "prior":
                results["transmissions_1"]["prior"] = [5,5]
            elif defect == "mass":
                results["transmissions_1"]["predictive"].reverse()
            elif defect == "report":
                report.write_text(html.replace('data-key="median">10.0','data-key="median">3.0'))
                data["report"] = meta["files"][report.name] = digest(report)
            else:
                data[defect] = "0"*64
            path.write_text(json.dumps(data,indent=2))
            meta["files"][path.name] = digest(path)
            manifest.write_text(json.dumps(meta))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Model"):
                render(self.base)

    def test_seasonal_training_times_and_intervals(self):
        from track import digest
        manifest = self.base / "partial/0.1.27/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.27/seasonal-results.json"
        original = path.read_text()
        for defect in ("binary", "training", "last", "time", "level", "se", "lower", "coverage"):
            data = json.loads(original)
            run = data["runs"][-1]
            output = run["output"]
            if defect == "binary":
                data["binary"] = "0"*64
            elif defect == "training":
                run["input"]["values"][-1] = 15
            elif defect == "last":
                output["last_observed"] = run["input"]["time"][-1]
            elif defect == "level":
                output["level"] = 0.8
            elif defect == "coverage":
                run["scores"][-1] = 0
            else:
                output["predictions"][0][defect] += 0.01
            path.write_text(json.dumps(data,indent=2))
            meta["files"][path.name] = digest(path)
            manifest.write_text(json.dumps(meta))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Seasonal"):
                render(self.base)

    def test_neural_hardware_gradients_and_calibration(self):
        from track import digest
        manifest = self.base / "partial/0.1.28/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.28/neural-vulkan.json"
        original = path.read_text()
        for defect in ("binary", "fallback", "gradient", "temperature", "ece", "bin", "probability", "loss"):
            data = json.loads(original)
            run = data["runs"][-1]
            gpu = run["gpu"]
            if defect == "binary":
                data["binary"] = "0"*64
            elif defect == "fallback":
                gpu["execution"]["device_type"] = "Cpu"
            elif defect == "gradient":
                gpu["final_gradient"][2] += 0.01
            elif defect == "temperature":
                gpu["temperature"] = 0.75
            elif defect == "ece":
                gpu["calibrated"]["ece"] += 0.1
            elif defect == "bin":
                gpu["raw"]["reliability"][1][0] += 1
            elif defect == "probability":
                run["cpu"]["raw"]["probabilities"][1] += 0.01
            else:
                gpu["loss"][3] += 0.1
            path.write_text(json.dumps(data,indent=2))
            meta["files"][path.name] = digest(path)
            manifest.write_text(json.dumps(meta))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Network"):
                render(self.base)

    def test_precision_disk_series_transform_and_significance(self):
        from track import digest
        manifest = self.base / "partial/0.1.29/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.29/precision-results.json"
        original = path.read_text()
        for defect in ("binary", "residual", "multiple", "center", "laplace", "series", "limit", "rational", "digits"):
            data = json.loads(original)
            run = data["runs"]["80"]
            if defect == "binary":
                data["binary"] = "0"*64
            elif defect == "residual":
                run["small-residual"]["decimal"] = "0"
            elif defect == "multiple":
                run["roots-multiple"]["roots"][0]["multiplicity"] = 1
            elif defect == "center":
                run["roots-quartic"]["roots"][0]["center"][1] = "0"
            elif defect == "laplace":
                run["laplace-damped"]["abscissa"] = "2"
            elif defect == "series":
                run["series-sine"]["coefficients"][-1] = "0"
            elif defect == "limit":
                run["limit-cosine"]["exact"] = "2"
            elif defect == "rational":
                run["rational-power"]["exact"] = "0"
            else:
                del data["runs"]["40"]
            path.write_text(json.dumps(data,indent=2))
            meta["files"][path.name] = digest(path)
            manifest.write_text(json.dumps(meta))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Precision"):
                render(self.base)

    def test_original_domains_and_parameter_branches(self):
        from track import digest
        manifest = self.base / "partial/0.1.30/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.30/domains-results.json"
        original = path.read_text()
        for defect in ("binary", "hole", "inequality", "excluded", "radical", "branch", "substitution", "recovery"):
            data = json.loads(original)
            rows = data["results"]
            if defect == "binary":
                data["binary"] = "0"*64
            elif defect == "hole":
                rows["identity"]["domain"] = [["-oo","oo",False,False]]
            elif defect == "inequality":
                rows["strict"]["solution"][0][3] = True
            elif defect == "excluded":
                rows["positive"]["excluded"] = []
            elif defect == "radical":
                rows["function-2"]["operation"] = "rational"
            elif defect == "branch":
                rows["symmetric"]["branches"].pop()
            elif defect == "substitution":
                rows["symmetric"]["branches"][2]["offset"]["numerator"] = ["2"]
            else:
                data["rejected"].pop()
            path.write_text(json.dumps(data,indent=2))
            meta["files"][path.name] = digest(path)
            manifest.write_text(json.dumps(meta))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Domain"):
                render(self.base)

    def test_conditional_integral_requires_kernel_and_intact_replays(self):
        from track import digest
        folder = self.base / "partial/0.1.31"
        row = next(r for r in score(self.base, folder)[2] if r["id"] == "H05")
        self.assertEqual((row["state"], row["credit"]), ("active", 0))
        self.assertIn("integrals.log", row["evidence"])
        results = folder / "results.json"
        saved = results.read_text()
        records = json.loads(saved)
        records["H05"]["state"] = "verified"
        results.write_text(json.dumps(records))
        with self.assertRaisesRegex(ValueError, "Integral"):
            score(self.base, folder)
        results.write_text(saved)
        manifest = folder / "baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.31/integral-results.json"
        original = path.read_text()
        for defect in ("binary", "condition", "branch", "step", "value", "divergence"):
            data = json.loads(original)
            rows = data["results"]
            if defect == "binary":
                data["binary"] = "0"*64
            elif defect == "condition":
                rows["symbolic"]["condition"]["relation"] = "gt"
            elif defect == "branch":
                rows["pulse-11"]["branches"].pop()
            elif defect == "step":
                rows["pulse-11"]["steps"].pop()
            elif defect == "value":
                rows["polynomial"]["exact"] = "0"
            else:
                rows["odd"]["status"] = "finite"
            path.write_text(json.dumps(data,indent=2))
            meta["files"][path.name] = digest(path)
            manifest.write_text(json.dumps(meta))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Integral"):
                score(self.base, folder)

    def test_smith_controls_and_exports(self):
        from smith_reference import ID, check_studio
        from track import load, digest
        folder = self.base/"evidence"/ID
        manifest = self.base/"smith.json"
        record = load(manifest)
        for key in ("frequency", "signed", "lift", "disk", "inverse", "missing"):
            packet = folder/"smith-390.json"
            raw = packet.read_text()
            d = json.loads(raw)
            if key == "frequency":
                d["rows"][0][1] /= 1e6
            elif key == "signed":
                d["rows"][7][7] = 0
            elif key == "lift":
                d["rows"][0][-1] = 1
            elif key == "disk":
                d["boundary"][16] = 0.06
            elif key == "inverse":
                d["decoded"][3][3] = 0
            else:
                d["inverses"].pop()
            packet.write_text(json.dumps(d))
            record["files"][packet.name] = digest(packet)
            manifest.write_text(json.dumps(record))
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Smith"):
                check_studio(self.base, load, digest)
            packet.write_text(raw)
        record["files"][packet.name] = digest(packet)
        manifest.write_text(json.dumps(record))
        check_studio(self.base, load, digest)
        record["web"] = "0"*40
        manifest.write_text(json.dumps(record))
        with self.assertRaisesRegex(ValueError, "Smith"):
            check_studio(self.base, load, digest)

    def alter_exchange(self, change):
        from track import digest
        manifest = self.base / "partial/0.1.22/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.22/exchange-results.json"
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data, indent=2))
        meta["files"][path.name] = digest(path)
        manifest.write_text(json.dumps(meta))

    def test_missing_empty_table_conversion(self):
        self.alter_exchange(lambda d: d["pairs"].pop("empty/json/csv"))
        with self.assertRaisesRegex(ValueError, "Exchange values"):
            render(self.base)

    def test_multibatch_results_cannot_reuse_short_example(self):
        def corrupt(data):
            data["pairs"]["batches/arrow/csv"] = data["pairs"]["stations/arrow/csv"]
        self.alter_exchange(corrupt)
        with self.assertRaisesRegex(ValueError, "Exchange values"):
            render(self.base)

    def test_reference_output_from_unpublished_build(self):
        self.alter_exchange(lambda d: d.update(binary="a"*64))
        with self.assertRaisesRegex(ValueError, "Wrong PyArrow comparison binary"):
            render(self.base)

    def alter_station(self, filename, change):
        from track import digest
        manifest = self.base / "partial/0.1.21/baseline.json"
        meta = json.loads(manifest.read_text())
        path = self.base / "evidence/0.1.21" / filename
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data))
        meta["files"][filename] = digest(path)
        manifest.write_text(json.dumps(meta))

    def test_missing_station_measurement_cannot_turn_into_zero(self):
        def replace(data):
            joined = next(v for v in data["stations"]["variables"] if v["name"] == "joined")
            mw = next(c for c in joined["columns"] if c["name"] == "mw")
            mw["values"][3] = 0
            mw["missing"] = 0
        self.alter_station("station-native.json", replace)
        with self.assertRaisesRegex(ValueError, "differs from R"):
            render(self.base)

    def test_unused_factor_level_must_survive_browser_export(self):
        def drop(data):
            frame = data["live-390"]["telemetry"]["windows"]
            next(c for c in frame["columns"] if c["name"] == "band")["levels"].pop()
        self.alter_station("station-browser.json", drop)
        with self.assertRaisesRegex(ValueError, "levels"):
            render(self.base)

    def test_window_must_preserve_order_for_equal_days(self):
        def swap(data):
            frame = next(v for v in data["stations"]["variables"] if v["name"] == "windows")
            values = next(c for c in frame["columns"] if c["name"] == "sample")["values"]
            values[2], values[3] = values[3], values[2]
        self.alter_station("station-wasm.json", swap)
        with self.assertRaisesRegex(ValueError, "differs from R"):
            render(self.base)

    def test_loop_update_must_observe_the_next_value(self):
        self.alter_update("mutation-native.json", lambda d: d["live"].update(result=d["snapshot"]["result"]))
        with self.assertRaisesRegex(ValueError, "live differs"):
            render(self.base)

    def test_repeated_view_write_reaches_all_aliases(self):
        self.alter_update("mutation-wasm.json", lambda d: d["repeated_view"]["result"]["numeric"].__setitem__(4, 1))
        with self.assertRaisesRegex(ValueError, "repeated_view differs"):
            render(self.base)

    def test_browser_copy_stays_independent(self):
        def corrupt(d):
            fields = d["live-390"]["repaired"]
            fields["original"]["array"] = fields["corrected"]["array"]
        self.alter_update("mutation-browser.json", corrupt)
        with self.assertRaisesRegex(ValueError, "repair differs"):
            render(self.base)

    def test_array_misaligned_broadcast(self):
        self.alter_array("arrays-wasm.json", lambda d:
                         d["broadcast2"]["result"]["array"]["values"].reverse())
        with self.assertRaisesRegex(ValueError, "differs from Julia"):
            render(self.base)

    def test_array_rank_loss(self):
        self.alter_array("arrays-native.json", lambda d:
                         d["rankzero"]["result"]["array"].update(ndims=1,shape=[1]))
        with self.assertRaisesRegex(ValueError, "differs from Julia"):
            render(self.base)

    def test_array_bad_csv_coordinate(self):
        def corrupt(d):
            item = d["live-390"]
            item["csv"] = item["csv"].replace("0,0,0,2","1,0,0,2",1)
        self.alter_array("arrays-browser.json", corrupt)
        with self.assertRaisesRegex(ValueError, "coordinate"):
            render(self.base)

    def test_array_missing_capture(self):
        self.alter_array("arrays-browser.json", lambda d:d.pop("web-1350"))
        with self.assertRaisesRegex(ValueError, "viewport"):
            render(self.base)

    def test_missing_replay_does_not_fall_back(self):
        p = self.base / "partial/0.1.17/results.json"
        data = json.loads(p.read_text())
        del data["C03"]
        p.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "Incomplete partial release"):
            render(self.base)

    def test_partial_regression_withdraws_previous_credit(self):
        p = self.base / "partial/0.1.17/results.json"
        data = json.loads(p.read_text())
        data["C04"] = dict(state="regressed", reason="Failed replay")
        p.write_text(json.dumps(data))
        rows = list(csv.DictReader(io.StringIO(render(self.base)["completion.csv"])))
        row = next(r for r in rows if r["id"] == "C04")
        self.assertEqual((row["state"], row["credit"], row["evidence"]), ("regressed", "0", ""))

    def test_matrix_wrong_lu(self):
        self.alter_matrix("matrix-browser.json",
                          lambda d: d["live-390"]["lu"]["matrix"].update(permutation=[0,0]))
        with self.assertRaisesRegex(ValueError, "permutation"):
            render(self.base)

    def test_matrix_missing_width(self):
        self.alter_matrix("matrix-browser.json", lambda d: d.pop("web-1350"))
        with self.assertRaisesRegex(ValueError, "viewport"):
            render(self.base)

    def test_matrix_missing_target(self):
        self.alter_matrix("matrix.log", lambda s: s.replace("x86_64-pc-windows-msvc PASS", "other PASS"))
        with self.assertRaisesRegex(ValueError, "Missing native matrix run"):
            render(self.base)

    def test_matrix_missing_receipt(self):
        (self.base / "evidence/0.1.17/matrix-native.json").unlink()
        with self.assertRaisesRegex(ValueError, "Changed matrix evidence"):
            render(self.base)

    def test_totals(self):
        _, _, rows = score(self.base)
        self.assertEqual(len(rows),120)
        self.assertEqual(len({r['id'] for r in rows}),120)
        self.assertEqual(render(self.base),render(self.base))

    def test_reopen(self):
        old = tally(score(self.base)[2])[0]
        self.change(F01={"state":"regressed","reason":"mismatch"})
        self.assertEqual(tally(score(self.base)[2])[0],old-1)

    def test_no_claim_without_evidence(self):
        self.change(X04={"version":self.version,"evidence":{}})
        with self.assertRaises(ValueError):score(self.base)

    def test_wrong_release(self):
        self.change(X02={"version":"0.0.0","evidence":{"native.txt":["PASS"]}})
        with self.assertRaises(ValueError):score(self.base)

    def test_early_close(self):
        sample = json.loads(self.results.read_text())["A01"]
        policy = self.base/'checks.json'
        policy.write_text(json.dumps({**json.loads(policy.read_text()), "X05":sample["evidence"]}))
        self.change(X05=sample)
        with self.assertRaisesRegex(ValueError,"Final acceptance"):score(self.base)

    def test_changed_evidence(self):
        (self.base/'evidence'/self.version/'native.txt').write_text("")
        with self.assertRaises(ValueError):score(self.base)

    def test_unrelated_evidence(self):
        self.change(B01=json.loads(self.results.read_text())["A01"])
        with self.assertRaisesRegex(ValueError,"Unreviewed evidence"):
            score(self.base)

    def test_history_includes_cumulative_partial_scores(self):
        lines = render(self.base)["completion.md"].splitlines()
        def record(version, verified=40):
            found = [line for line in lines if line.startswith(f"| [{version}](")]
            self.assertEqual(len(found), 1)
            self.assertIn(f"{verified} verified on this release", found[0])
            return [field.strip() for field in found[0].split("|")[2:-1]]
        self.assertEqual(record("0.1.17"), ["69/120", "57.5%", "[C05](#track-c)", "—"])
        self.assertEqual(record("0.1.18"), ["70/120", "58.3%", "[B04](#track-b)", "—"])
        self.assertEqual(record("0.1.19"), ["70/120", "58.3%", "—", "—"])

        self.assertEqual(record("0.1.20", 41), ["71/120", "59.2%", "[B05](#track-b)", "—"])
        self.assertEqual(record("0.1.21", 42), ["72/120", "60%", "[E02](#track-e)", "—"])
        self.assertEqual(record("0.1.22", 43), ["73/120", "60.8%", "[E03](#track-e)", "—"])
        self.assertEqual(record("0.1.23", 44), ["74/120", "61.7%", "[E04](#track-e)", "—"])
        self.assertEqual(record("0.1.24", 45), ["75/120", "62.5%", "[E05](#track-e)", "—"])
        self.assertEqual(record("0.1.25", 46), ["76/120", "63.3%", "[F04](#track-f)", "—"])
        self.assertEqual(record("0.1.26", 47), ["77/120", "64.2%", "[F05](#track-f)", "—"])
        self.assertEqual(record("0.1.27", 48), ["78/120", "65%", "[G02](#track-g)", "—"])
        self.assertEqual(record("0.1.28", 49), ["79/120", "65.8%", "[G05](#track-g)", "—"])
        self.assertEqual(record("0.1.29", 50), ["80/120", "66.7%", "[H04](#track-h)", "—"])
        self.assertEqual(record("0.1.30", 51), ["81/120", "67.5%", "[H03](#track-h)", "—"])
        self.assertEqual(record("0.1.31", 51), ["81/120", "67.5%", "—", "—"])
        from smith_reference import ID
        studio = next(line for line in lines if line.startswith(f"| [{ID}]("))
        self.assertIn("Studio only | 82/120 | 68.3% | [M04](#track-m) | — |", studio)
        from publication_reference import ID as chart_id
        publication = next(line for line in lines if line.startswith(f"| [{chart_id}]("))
        self.assertIn("Studio only | 83/120 | 69.2% | [M05](#track-m) | — |", publication)
        from field_reference import ID as field_id
        fields = next(line for line in lines if line.startswith(f"| [{field_id}]("))
        self.assertIn("Studio only | 84/120 | 70% | [M03](#track-m) | — |", fields)
        from site_reference import ID as site_id
        site = next(line for line in lines if line.startswith(f"| [{site_id}]("))
        self.assertIn("Studio only | 85/120 | 70.8% | [Q02](#track-q) | — |", site)

        self.assertEqual(record("0.1.32", 1), ["86/120", "71.7%", "[A03](#track-a)", "—"])

        self.assertEqual(record("0.1.33", 1), ["87/120", "72.5%", "[A05](#track-a)", "—"])

        from editor_reference import ID as editor_id
        editor = next(line for line in lines if line.startswith(f"| [{editor_id}]("))
        self.assertIn("Studio only | 89/120 | 74.2% | [K02](#track-k), [U05](#track-u) | — |", editor)

        from assistant_reference import ID as study_id
        study = next(line for line in lines if line.startswith(f"| [{study_id}]("))
        self.assertIn("Studio only | 93/120 | 77.5% | [J02](#track-j), [J03](#track-j), [J04](#track-j), [J05](#track-j) | — |", study)

        from access_reference import ID as access_id
        access = next(line for line in lines if line.startswith(f"| [{access_id}]("))
        self.assertIn("Studio only | 94/120 | 78.3% | [K05](#track-k) | — |", access)

        from batch_reference import ID as batch_id
        batch = next(line for line in lines if line.startswith(f"| [{batch_id}]("))
        self.assertIn("Rust companion | 95/120 | 79.2% | [T04](#track-t) | — |", batch)

        from notebook_proofs import ID as proof_id
        proof = next(line for line in lines if line.startswith(f"| [{proof_id}]("))
        self.assertIn("Rust companion | 96/120 | 80% | [I04](#track-i) | — |", proof)

        from debugger_evidence import ID as debugger_id
        debugger = next(line for line in lines if line.startswith(f"| [{debugger_id}]("))
        self.assertIn("Studio only | 97/120 | 80.8% | [K03](#track-k) | — |", debugger)

        from history_evidence import ID as notebook_id
        notebook = next(line for line in lines if line.startswith(f"| [{notebook_id}]("))
        self.assertIn("Notebook and offline replay | 98/120 | 81.7% | [L05](#track-l) | — |", notebook)

        from migration_evidence import ID as migration_id
        migrated = next(line for line in lines if line.startswith(f"| [{migration_id}]("))
        self.assertIn("Rust companion | 99/120 | 82.5% | [S05](#track-s) | — |", migrated)

        from performance_evidence import ID as performance_id
        measured = next(line for line in lines if line.startswith(f"| [{performance_id}]("))
        self.assertIn("Native performance | 100/120 | 83.3% | [T05](#track-t) | — |", measured)

        from accelerator_evidence import ID as device_id
        measured = next(line for line in lines if line.startswith(f"| [{device_id}]("))
        self.assertIn("Hardware replay | 101/120 | 84.2% | [T03](#track-t) | — |", measured)

        from inventory_evidence import ID as inventory_id
        measured = next(line for line in lines if line.startswith(f"| [{inventory_id}]("))
        self.assertIn("Compatibility inventory | 102/120 | 85% | [X01](#track-x) | — |", measured)

        self.assertIn("Radio runtime | 103/120 | 85.8% | [W04](#track-w) | — |", "\n".join(lines))

        self.assertIn("Build review and recovery | 105/120 | 87.5% | [U04](#track-u), [X04](#track-x) | — |", "\n".join(lines))

        self.assertIn("Offline installers | 106/120 | 88.3% | [V05](#track-v) | — |", "\n".join(lines))

        self.assertIn("RF and feedback references | 108/120 | 90% | [O04](#track-o), [R02](#track-r) | — |", "\n".join(lines))

    def test_cpu_replay_requires_both_builders_and_offline_sources(self):
        from release_replay import check, ID
        from track import load, digest
        check(self.base, load, digest)
        for path in (self.base/"evidence"/ID/"linux2/manual.json",
                     self.base/"evidence"/ID/"mac/rust.log",
                     self.base.parent/"examples/conformance"/ID/"offline.py"):
            data = path.read_bytes()
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "CPU replay"):
                check(self.base, load, digest)
            path.write_bytes(data)

    def test_delivery_requires_both_targets_and_the_published_source(self):
        from delivery_replay import check
        from track import load, digest
        check(self.base, load, digest)
        for name in ("download-f.log", "download-m.log", "manifest.json.sig", "SHA256SUMS"):
            path = self.base/"evidence/delivery-rc5"/name
            original = path.read_bytes()
            path.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Delivery replay"):
                check(self.base, load, digest)
            path.write_bytes(original)

    def test_recovery_checks_require_intact_signed_production_and_audit_records(self):
        from recovery_evidence import check,ID
        from track import load,digest
        check(self.base,load,digest)
        for name in ("review.json","studio.json","manifest.json.sig","mac-clean.json","browser.json"):
            path=self.base/"evidence"/ID/name
            old=path.read_bytes()
            path.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError,"Recovery review"):
                check(self.base,load,digest)
            path.write_bytes(old)

    def test_radio_study_requires_both_replays_and_exact_inputs(self):
        from window_evidence import check
        from track import load, digest
        check(self.base, load, digest)
        for path in (self.base/"evidence/window-v1/linux.json", self.base.parent/"examples/conformance/window-v1/window.jmnb"):
            old=path.read_bytes()
            path.write_bytes(old+b" ")
            with self.assertRaisesRegex(ValueError,"radio study"):
                check(self.base, load, digest)
            path.write_bytes(old)

    def test_partial_engineer_require_intact_recovery_evidence(self):
        from inventory_evidence import check_engineer
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual((rows["W03"]["state"], rows["W03"]["credit"]), ("active", "0"))
        self.assertIn("review.py", rows["W03"]["evidence"])
        path = self.base / "evidence/engineer-v1/manifest.json"
        path.write_text("{}")
        with self.assertRaisesRegex(ValueError, "engineer manifest"):
            check_engineer(self.base, load, digest)

    def test_partial_manual_require_intact_recovery_evidence(self):
        from inventory_evidence import check_manual
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual((rows["W05"]["state"], rows["W05"]["credit"]), ("active", "0"))
        self.assertIn("replay.py", rows["W05"]["evidence"])
        path = self.base / "evidence/manual-v1/manifest.json"
        path.write_text("{}")
        with self.assertRaisesRegex(ValueError, "manual manifest"):
            check_manual(self.base, load, digest)

    def test_partial_isolation_require_intact_recovery_evidence(self):
        from inventory_evidence import check_isolation
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual((rows["U03"]["state"], rows["U03"]["credit"]), ("active", "0"))
        self.assertIn("grants.py", rows["U03"]["evidence"])
        path = self.base / "evidence/isolation-v1/manifest.json"
        path.write_text("{}")
        with self.assertRaisesRegex(ValueError, "isolation manifest"):
            check_isolation(self.base, load, digest)

    def test_partial_limits_require_intact_recovery_evidence(self):
        from inventory_evidence import check_limits
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual((rows["U02"]["state"], rows["U02"]["credit"]), ("active", "0"))
        self.assertIn("limits.py", rows["U02"]["evidence"])
        path = self.base / "evidence/limits-v1/manifest.json"
        path.write_text("{}")
        with self.assertRaisesRegex(ValueError, "limits manifest"):
            check_limits(self.base, load, digest)

    def test_common_workload_replay_earns_no_partial_credit(self):
        from inventory_evidence import check_references
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual((rows["X02"]["state"], rows["X02"]["credit"]), ("active", "0"))
        self.assertIn("comparison.csv", rows["X02"]["evidence"])
        path = self.base / "evidence/science-v1/manifest.json"
        old = path.read_bytes()
        try:
            path.write_text(json.dumps(dict(load(path), complete=True, credit=1)))
            with self.assertRaisesRegex(ValueError, "science manifest"):
                check_references(self.base, load, digest)
        finally:
            path.write_bytes(old)

    def test_native_preview_binds_fresh_references_and_cpu_gpu_results(self):
        from preview_evidence import check, ID
        from track import load, digest
        check(self.base, load, digest)
        for name in ("references/R.txt", "linux/guide.json", "mac/workspace.txt", "metal/comparison.json"):
            with self.subTest(file=name):
                path = self.base/"evidence"/ID/name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b" ")
                    with self.assertRaisesRegex(ValueError, "Native preview evidence"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_inventory_requires_declarations_controls_and_exclusions(self):
        from inventory_evidence import check, ID, LABELS
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual(rows["X01"]["state"], "verified")
        self.assertTrue(all(rows[k]["state"] != "verified" for k in ("X02","X03","X05")))
        self.assertEqual(rows["X04"]["state"],"verified")
        self.assertEqual(rows["U04"]["state"],"verified")
        for name in [*LABELS,"migrations.json","next-browser.json","workflows.json"]:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid inventory"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_hardware_requires_every_host_and_manifest(self):
        from accelerator_evidence import check, ID, LABELS
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual(rows["T03"]["state"], "verified")
        self.assertIn(f"Verified on {ID}. Packet delivery", rows["T03"]["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid accelerator"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_performance_requires_protocol_and_complete_results(self):
        from performance_evidence import check, ID, LABELS
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual(rows["T05"]["state"], "verified")
        self.assertIn(f"Verified on {ID}. JMax 0.1.33", rows["T05"]["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid performance"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_migration_requires_every_host_and_control(self):
        from migration_evidence import check, ID, LABELS
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual(rows["S05"]["state"], "verified")
        self.assertIn(f"Verified on {ID}. Rust importer", rows["S05"]["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid migration"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_history_requires_both_platforms_and_an_intact_merge(self):
        from history_evidence import check, ID, LABELS, inspect_chain
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual(rows["L05"]["state"], "verified")
        self.assertIn(f"Verified on {ID}. Notebook file", rows["L05"]["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid notebook history"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)
        archive = load(self.base / "evidence" / ID / "phone.jmh")
        archive["log"][3]["body"]["choices"] = ["local"]
        with self.assertRaisesRegex(ValueError, "Invalid notebook history evidence for chain"):
            inspect_chain(archive, archive["env"])

    def test_debugger_requires_every_trace_and_deployment_record(self):
        from debugger_evidence import check, ID, LABELS
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual(rows["K03"]["state"], "verified")
        self.assertIn(f"Verified on {ID}. Studio recorded", rows["K03"]["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid debugger evidence"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_notebook_proof_covers_dependencies_and_each_artifact(self):
        from notebook_proofs import check, ID, LABELS
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual(rows["I04"]["state"], "verified")
        self.assertIn(f"Verified on {ID}. JMax 0.1.33", rows["I04"]["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid notebook proof"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_parallel_batch_requires_both_hosts_and_recovery(self):
        from batch_reference import check, ID, LABELS
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual(rows["T04"]["state"], "verified")
        self.assertIn(f"Verified on {ID}. Rust companion", rows["T04"]["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid batch"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_studio_access_requires_offline_recovery_and_labels(self):
        from access_reference import check, ID, LABELS
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        self.assertEqual(rows["K05"]["state"], "verified")
        self.assertIn(f"Verified on {ID}. Studio only.", rows["K05"]["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid access"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_assistant_requires_studies_receipts_and_benchmark(self):
        from assistant_reference import check, ID, LABELS
        from track import load, digest
        rows = {r["id"]: r for r in csv.DictReader(io.StringIO(render(self.base)["completion.csv"]))}
        for key in ("J02", "J03", "J04", "J05"):
            self.assertEqual(rows[key]["state"], "verified")
            self.assertIn(f"Verified on {ID}. Studio only.", rows[key]["note"])
        self.assertIn("28 of 48", rows["J05"]["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"changed")
                    with self.assertRaisesRegex(ValueError, "Invalid assistant"):
                        check(self.base, load, digest)
                finally:
                    path.write_bytes(original)

    def test_project_editor_requires_both_widths_and_unmodified_evidence(self):
        from editor_reference import check, ID, LABELS
        from track import load, digest
        rows = list(csv.DictReader(io.StringIO(render(self.base)["completion.csv"])))
        for key in ("K02", "U05"):
            row = next(r for r in rows if r["id"] == key)
            self.assertEqual((row["credit"], row["completion"], row["state"]), ("1", "100%", "verified"))
            self.assertIn(f"Verified on {ID}. Studio only.", row["note"])
        for name in LABELS:
            with self.subTest(name=name):
                path = self.base / "evidence" / ID / name
                original = path.read_bytes()
                path.write_bytes(original.replace(b"390", b"391") + b"changed")
                with self.assertRaisesRegex(ValueError, "Invalid project"):
                    check(self.base, load, digest)
                path.write_bytes(original)

    def test_format_study_requires_original_evidence(self):
        from format_reference import check, VERSION, LABELS
        from track import load, digest
        rows = list(csv.DictReader(io.StringIO(render(self.base)["completion.csv"])))
        row = next(r for r in rows if r["id"] == "A05")
        self.assertEqual((row["credit"], row["completion"], row["state"]), ("1", "100%", "verified"))
        self.assertIn("Verified on 0.1.33.", row["note"])
        folder = self.base / "evidence" / VERSION
        for name in LABELS:
            with self.subTest(name=name):
                path = folder / name
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.assertRaisesRegex(ValueError, "Invalid A05"):
                    check(self.base, load, digest)
                path.write_bytes(original)
        meta = load(folder / "format.json")
        meta["evidence"]["kernel-format.log"] = "0" * 64
        (folder / "format.json").write_text(json.dumps(meta))
        with self.assertRaisesRegex(ValueError, "release identity"):
            check(self.base, load, digest)

    def test_recovery_study_requires_original_evidence(self):
        from exception_reference import check, VERSION, LABELS
        from track import load, digest
        rows = list(csv.DictReader(io.StringIO(render(self.base)["completion.csv"])))
        row = next(r for r in rows if r["id"] == "A03")
        self.assertEqual((row["credit"], row["completion"], row["state"]), ("1", "100%", "verified"))
        self.assertIn("Verified on 0.1.32.", row["note"])
        folder = self.base / "evidence" / VERSION
        for name in LABELS:
            with self.subTest(name=name):
                path = folder / name
                original = path.read_bytes()
                path.write_bytes(original + b" ")
                with self.assertRaisesRegex(ValueError, "Invalid A03"):
                    check(self.base, load, digest)
                path.write_bytes(original)
        meta = load(folder / "recovery.json")
        meta["evidence"]["kernel-recovery.log"] = "0" * 64
        (folder / "recovery.json").write_text(json.dumps(meta))
        with self.assertRaisesRegex(ValueError, "release identity"):
            check(self.base, load, digest)

    def test_site_rejects_changed_terrain_service_and_map(self):
        from site_reference import ID, check_studio
        from track import load, digest
        folder = self.base/"evidence"/ID
        manifest = self.base/"site.json"
        original = manifest.read_text()
        for defect in ("distance", "outage", "service", "cost", "coordinates"):
            target = folder/("site-390.geojson" if defect == "coordinates" else "site-390-result.json")
            raw = target.read_text()
            record = load(manifest)
            data = json.loads(raw)
            if defect == "distance":
                data["gateways"][0]["links"][4]["link"]["distance_m"] += 1
            if defect == "outage":
                data["transport_min"][0] -= 1
            if defect == "service":
                data["gateways"][1]["links"][1]["service_pct"] = 100
            if defect == "cost":
                data["gateways"][2]["installed_usd"] = 0
            if defect == "coordinates":
                data["features"][-1]["geometry"]["coordinates"][0].reverse()
            try:
                target.write_text(json.dumps(data))
                record["files"][target.name] = digest(target)
                manifest.write_text(json.dumps(record))
                with self.assertRaises(ValueError):
                    check_studio(self.base, load, digest)
            finally:
                target.write_text(raw)
                manifest.write_text(original)


    def test_fields_reject_wrong_plane_depth_and_projection(self):
        from field_reference import ID, check_studio
        from track import load, digest
        folder = self.base/"evidence"/ID
        manifest = self.base/"fields.json"
        record = load(manifest)
        for defect in ("slice", "depth", "spacing", "projection", "clip"):
            name = {"projection":"slice.svg", "clip":"camera.json"}.get(defect, "results.json")
            target = folder/("fields-390-"+name)
            raw = target.read_text()
            if defect == "projection":
                target.write_text(raw.replace('data-depth="-0.', 'data-depth="0.'))
            else:
                data = json.loads(raw)
                if defect == "slice":
                    data["slices"][0].pop()
                if defect == "depth":
                    data["front"] = data["corner"]
                if defect == "spacing":
                    data["spacing"] = 0.5
                if defect == "clip":
                    data["clip"][0][1] = 2
                target.write_text(json.dumps(data))
            record["files"][target.name] = digest(target)
            manifest.write_text(json.dumps(record))
            with self.subTest(defect=defect), self.assertRaisesRegex(ValueError, "Field study"):
                check_studio(self.base, load, digest)
            target.write_text(raw)
            record["files"][target.name] = digest(target)
        manifest.write_text(json.dumps(record))
        check_studio(self.base, load, digest)


    def test_publication_rejects_lost_extrema_and_altered_assets(self):
        from publication_reference import ID, check_studio
        from track import load, digest
        folder = self.base/"evidence"/ID
        manifest = self.base/"publication.json"
        record = load(manifest)
        for suffix in ("measure.json", "full.svg", "zoom.pdf", "units.png"):
            target = folder/("publication-390-"+suffix)
            old = target.read_bytes()
            if suffix == "measure.json":
                data = json.loads(old)
                data["windows"][2]["hi"] = 501237
                target.write_text(json.dumps(data))
            elif suffix == "full.svg":
                target.write_bytes(old.replace(b"Amplitude", b"Wrong axis"))
            else:
                target.write_bytes(old[:3])
            record["files"][target.name] = digest(target)
            manifest.write_text(json.dumps(record))
            with self.subTest(suffix=suffix), self.assertRaisesRegex(ValueError, "Publication"):
                check_studio(self.base, load, digest)
            target.write_bytes(old)
            record["files"][target.name] = digest(target)
        manifest.write_text(json.dumps(record))
        check_studio(self.base, load, digest)


    def test_history_is_recomputed(self):
        old = self.base/'history'/'0.1.7'/'results.json'
        archived = json.loads(old.read_text())
        archived["A01"] = {"state":"regressed","reason":"test"}
        old.write_text(json.dumps(archived))
        self.assertIn("24/120", render(self.base)["completion.md"])

    def test_history_integrity(self):
        (self.base/'evidence/0.1.7/native.txt').write_text("partial")
        with self.assertRaisesRegex(ValueError,"Changed evidence"):
            render(self.base)

    def test_open_work_matches_credits_and_includes_reopened_rows(self):
        from track import remaining_work
        files = render(self.base)
        rows = list(csv.DictReader(io.StringIO(files["completion.csv"])))
        queue = files["completion.md"].split("## Remaining work\n")[1].split("## Release history")[0]
        for row in rows:
            self.assertEqual(queue.count(f'./dashboard.html#{row["id"]})'), int(row["credit"] == "0"))
        changed = [dict(id="A01", criterion="Repeat comparison", credit=0),
                   dict(id="U02", criterion="Execution", credit=1)]
        result = "\n".join(remaining_work(changed))
        self.assertIn("Repeat comparison", result)
        self.assertNotIn("U02", result)

    def test_exports_match(self):
        files = render(self.base)
        rows = list(csv.DictReader(io.StringIO(files["completion.csv"])))
        data = files["dashboard.html"].split('type="application/json">',1)[1].split('</script>',1)[0]
        dashboard = json.loads(data)
        self.assertEqual(dashboard["version"], self.version)
        self.assertEqual(len(rows),120)
        for record, visible in zip(rows, dashboard["rows"], strict=True):
            self.assertEqual(record, {k:str(v) for k,v in visible.items()})
            self.assertEqual(record["completion"],"100%" if record["state"]=="verified" else "0%")
            self.assertIn(record["criterion"], files["completion.md"])

    def test_reason_cannot_terminate_dashboard_data(self):
        self.change(F01={"state":"regressed","reason":"</script> updated"})
        self.assertNotIn("</script> updated",render(self.base)["dashboard.html"])

    def test_lean_receipts(self):
        from track import validate_proof
        path = self.base/'evidence/0.1.9/proof.json'
        for index, changes in [
            (0, {"axioms": ["sorryAx"]}), (1, {"input": "x == y"}),
            (2, {"theorem": "theorem jmax_claim : True"}), (3, {"lean_exit": 1}),
            (-1, {"witness": None}), (-2, {"lean_exit": 0}),
        ]:
            with self.subTest(index=index, changes=changes):
                proof = json.loads(path.read_text())
                proof["claims"][index].update(changes)
                with self.assertRaises(ValueError):
                    validate_proof(proof, "0.1.9")
        proof = json.loads(path.read_text())
        proof["claims"].pop()
        with self.assertRaisesRegex(ValueError, "Incomplete proof corpus"):
            validate_proof(proof, "0.1.9")

    def test_formal_model_checks(self):
        from track import validate_runtime
        folder = self.base/'evidence/0.1.9'
        log = (folder/'runtime-proofs.log').read_text()
        rust = log.splitlines()[0].split()[-1]
        with self.assertRaisesRegex(ValueError, "Wrong proof revision"):
            validate_runtime(log.splitlines(), "wrong")
        with self.assertRaisesRegex(ValueError, "Unreviewed axiom"):
            validate_runtime(log.replace("propext", "sorryAx", 1).splitlines(), rust)
        with self.assertRaisesRegex(ValueError, "Duplicate theorem"):
            validate_runtime(log.replace("arithmetic.add_exact","arithmetic.neg_exact").splitlines(),rust)

    def test_package_chain(self):
        from track import validate_linux
        folder = self.base/'evidence/0.1.9'
        records = {p.name:p.read_text().splitlines() for p in folder.glob("*.log")}
        with self.assertRaisesRegex(ValueError, "Wrong package release"):
            validate_linux(records, "0.1.8")
        records["rev-arm.log"] = ["broken"+line for line in records["rev-arm.log"]]
        with self.assertRaisesRegex(ValueError, "installed package disagree"):
            validate_linux(records,"0.1.9")

    def test_isolated_and_numerical_replay(self):
        from track import validate_replay
        path = self.base/'evidence/0.1.11'
        meta = json.loads((self.base/'baseline.json').read_text())
        if meta["version"] != "0.1.11":
            meta = json.loads((self.base/'history/0.1.11/baseline.json').read_text())
        records = {name:(path/name).read_text().splitlines() for name in meta["files"]}
        for key, name, start in [
            ("C03","complex.log","PASS 2 "), ("C03","complex.log","JMax SHA256 "),
            ("I05","offline.log","Verifier timeout"), ("I05","offline.log",meta["files"]["proof.json"]),
            ("I05","offline.log",meta["files"]["check-lean.py"]),
            ("I05","download-revision.log",records["payload.log"][1])
        ]:
            with self.subTest(key=key, name=name, start=start):
                validate_replay(records, meta, key)
                altered = [line for line in records[name] if not line.startswith(start)]
                with self.assertRaises(ValueError):
                    validate_replay({**records, name:altered}, meta, key)

    def test_solver_references_and_residuals(self):
        from track import validate_solver
        path = self.base/'evidence/0.1.12'
        binary = (path/'payload.log').read_text().split()[0]
        for key, name, marker in [
            ("D02", "ivp.log", " max_abs="),
            ("D04", "constrained.log", " stationarity="),
        ]:
            with self.subTest(key=key):
                lines = (path/name).read_text().splitlines()
                validate_solver({name:lines}, binary, key)
                with self.assertRaisesRegex(ValueError, "executable"):
                    validate_solver({name:lines}, "other", key)
                with self.assertRaisesRegex(ValueError, "tolerance"):
                    validate_solver({name:[line.split(marker)[0]+marker+"nan" if marker in line else line
                                           for line in lines]}, binary, key)
                with self.assertRaises(ValueError):
                    validate_solver({name:lines+lines}, binary, key)

    def test_regression_combinations(self):
        from track import validate_regression
        path = self.base/'evidence/0.1.13'
        binary = (path/'payload.log').read_text().split()[0]
        for key, name in [("F02", "lm.log"), ("F03", "glm-release.log")]:
            with self.subTest(key=key):
                lines = (path/name).read_text().splitlines()
                validate_regression({name:lines}, binary, key)
                with self.assertRaisesRegex(ValueError, "executable"):
                    validate_regression({name:lines}, "other", key)
                with self.assertRaisesRegex(ValueError, "tolerance"):
                    altered = lines[:2] + [lines[2].split(" error=")[0]+" error=0.01"] + lines[3:]
                    validate_regression({name:altered}, binary, key)
                with self.assertRaisesRegex(ValueError, "Missing"):
                    validate_regression({name:lines[:2]+lines[3:]}, binary, key)
                with self.assertRaisesRegex(ValueError, "Duplicate"):
                    validate_regression({name:lines[:3]+lines[2:]}, binary, key)

    def test_web_revision_and_widths(self):
        from track import validate_web
        _, meta, _ = score(self.base)
        evidence = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                    for f in meta['files']}
        tag = meta['web'][:12]
        for key in ("M02", "L04", "L03", "N04", "R01", "R03", "R04", "G03", "G04"):
            if key not in json.loads(self.results.read_text()):
                continue
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, "revision"):
                    validate_web(evidence, dict(meta, web="a"*40), key)
                for stage in ("web", "live"):
                    file = f"{stage}-{tag}.txt"
                    broken = [line for line in evidence[file] if not line.endswith("PASS 390")]
                    with self.assertRaisesRegex(ValueError, "viewport"):
                        validate_web({**evidence, file:broken}, meta, key)

    def test_web_archive(self):
        path = self.base/'revisions/001/0.1.13'
        self.assertEqual(tally(score(self.base, path)[2])[0], 39)
        (path/'results.json').write_text('{"A01":{"version":"unreviewed","evidence":{}}}')
        with self.assertRaisesRegex(ValueError, "Stale result"):
            render(self.base)

    def test_pending_marker_records(self):
        from track import validate_replay
        _, meta, _ = score(self.base)
        evidence = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                    for f in meta['files']}
        for file in ("marker-installation.csv", "marker-inspection.csv"):
            changed = evidence[file].copy()
            changed[1] += "observed"
            with self.assertRaisesRegex(ValueError, "Pending"):
                validate_replay({**evidence, file:changed}, meta, "Q03")

    def test_notebook_download_integrity(self):
        from track import validate_web
        _, meta, _ = score(self.base)
        evidence = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                    for f in meta['files']}
        for key, prefix in (("L03","pdf"), ("L04","nbformat")):
            name = f"{prefix}-{meta['web'][:12]}.log"
            altered = evidence[name][:-1] + [evidence[name][-1] + "a"]
            with self.assertRaisesRegex(ValueError, "differ"):
                validate_web({**evidence, name:altered}, meta, key)

    def test_fleet_checks_the_downloaded_configuration(self):
        from track import validate_replay
        _, meta, _ = score(self.base)
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in meta['files']}
        data = json.loads("\n".join(files["fleet.json"]))
        data["paused-2.mission.json"] += " "
        files["fleet.json"] = [json.dumps(data)]
        with self.assertRaisesRegex(ValueError, "Fleet digest mismatch"):
            validate_replay(files, meta, "Q04")

    def test_city_tolerance(self):
        from track import validate_replay
        _, meta, _ = score(self.base)
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in meta['files']}
        log = files["city.log"]
        log[2] = log[2].split("max_abs ")[0] + "max_abs 0.01"
        with self.assertRaisesRegex(ValueError, "tolerance"):
            validate_replay(files, meta, "Q05")

    def test_boundary_receipts(self):
        from track import validate_boundaries
        path = self.base / "evidence" / self.version
        lines = (path / "boundary.log").read_text().splitlines()
        binary = lines[0].split()[1]
        validate_boundaries(lines, binary)
        with self.assertRaisesRegex(ValueError, "payload"):
            validate_boundaries(lines, "bad")
        index = next(i for i, line in enumerate(lines) if line.startswith("CHECK "))
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            validate_boundaries(lines[:index] + lines[index+1:], binary)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate_boundaries(lines + [lines[index]], binary)
        item = json.loads(lines[index][6:])
        item["value"] += 1
        lines[index] = "CHECK " + json.dumps(item)
        with self.assertRaisesRegex(ValueError, "tolerance"):
            validate_boundaries(lines, binary)

    def test_mesh_receipts(self):
        from track import validate_mesh
        path = self.base / "evidence" / self.version
        from track import digest
        meta = {"files": {p.name: digest(p) for p in path.glob("mesh-*")}}
        for arch in ("x64", "arm", "apple"):
            lines = (path / f"mesh-{arch}.log").read_text().splitlines()
            binary = lines[0].split()[2]
            validate_mesh(lines, meta, binary)
            i = next(i for i, row in enumerate(lines) if row.startswith("GRID fresh wave 16 "))
            with self.assertRaisesRegex(ValueError, "Incomplete"):
                validate_mesh(lines[:i]+lines[i+1:], meta, binary)
            lines[i] = lines[i].rsplit(" ",1)[0] + " 1.2"
            with self.assertRaisesRegex(ValueError, "order"):
                validate_mesh(lines, meta, binary)

    def test_solar_replay(self):
        from track import validate_replay
        _, meta, _ = score(self.base)
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in meta['files']}
        original = files["solar.log"]
        for prefix, replacement, reason in [
            ("PASS solar fresh ", "PASS solar fresh 0 0 0 0 nan", "tolerance"),
            ("PASS solar incremental ", "PASS solar incremental 0 0 0 0", "tolerance"),
            ("Energy Wh ", "Energy Wh 132 2 2 2 129", "imbalance"),
            ("Notebook SHA256 ", "Notebook SHA256 invalid", "input mismatch")
        ]:
            files["solar.log"] = [replacement if s.startswith(prefix) else s for s in original]
            with self.assertRaisesRegex(ValueError, reason):
                validate_replay(files, meta, "P02")

    def test_energy_replay(self):
        from track import validate_replay
        _, meta, _ = score(self.base)
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in meta['files']}
        original = files["energy.log"]
        for key, prefix, replacement, reason in [
            ("P03", "PASS energy fresh ", "PASS energy fresh 0 0 nan 0", "tolerance"),
            ("P03", "Sources ", "Sources " + "0 "*12, "bounds"),
            ("P04", "Brownouts ", "Brownouts 0 59 22 0", "ledger"),
            ("P05", "Winner ", "Winner " + "0 "*10, "selection"),
            ("P05", "PASS impossible ", "Missing", "selection")
        ]:
            files["energy.log"] = [replacement if s.startswith(prefix) else s for s in original]
            with self.assertRaisesRegex(ValueError, reason):
                validate_replay(files, meta, key)

    def test_path_and_service_replay(self):
        from track import validate_replay
        _, meta, _ = score(self.base)
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in meta['files']}
        original = files["links.log"]
        for key, prefix, replacement, reason in [
            ("Q01", "Stressed ", "Stressed " + "1 "*8, "stress"),
            ("N05", "air ", "air " + "1 "*5, "duration"),
            ("N05", "joules ", "joules " + "0 "*5, "energy"),
            ("N05", "ok ", "ok " + "0 "*4, "vector"),
            ("Q01", "PASS links fresh ", "PASS links fresh nan 0", "tolerance")
        ]:
            files["links.log"] = [replacement if s.startswith(prefix) else s for s in original]
            with self.assertRaisesRegex(ValueError, reason):
                validate_replay(files, meta, key)

    def test_performance_receipts(self):
        from track import validate_performance
        _, meta, _ = score(self.base)
        files = {f: (self.base/'evidence'/self.version/f).read_text().splitlines()
                 for f in meta["files"]}
        sample = json.loads("\n".join(files["frame-a.json"]))
        for key,value,message in [
            ("end_uj",sample["warm"][0]["start_uj"],"energy"),
            ("elapsed_ns",1,"timing"),
            ("requests",sample["warm"][0]["requests"][:-1],"Incomplete")
        ]:
            bad = json.loads(json.dumps(sample))
            bad["warm"][0][key]=value
            files["frame-a.json"]=[json.dumps(bad)]
            with self.assertRaisesRegex(ValueError,message):
                validate_performance(files,meta)
        sample["warm"][0]["requests"][1][1]+=1
        files["frame-a.json"]=[json.dumps(sample)]
        with self.assertRaisesRegex(ValueError,"timed result"):
            validate_performance(files,meta)

    def test_scope_change(self):
        (self.base/'scope-v1.json').write_text("[]")
        with self.assertRaises(ValueError):score(self.base)

if __name__ == "__main__":
    unittest.main()
