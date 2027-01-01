"""Report all comparisons, with queue residency for exceptions. No observations trimmed."""
import gzip
import json
import statistics
from pathlib import Path

base = Path(__file__).resolve().parents[3]/'conformance/evidence/startup-rc18'
hosts = ('linux','linux2')
studies = ('original','confirm','fresh')


def timing(group, index):
    def median(values):
        return round(statistics.median(values)/1e6, 5)
    counts = [r['accounting'][index] for r in group]
    return {
        'p95_ms':median(sorted(frame[2] for frame in r['samples'][index][4:])[19] for r in group),
        'engine_cpu_ms':median(r['engine'][0] for r in counts),
        'engine_queue_ms':median(r['engine'][1] for r in counts),
        'client_queue_ms':median(r['client'][1] for r in counts),
    }


def report():
    result = {}
    previous = json.loads((base.parent/'square-rc18/totals.json').read_text())
    for study in studies:
        passed = {}
        seen = []
        outliers = []
        revisit = []
        for host in hosts:
            ratios = []
            for cycle in range(3):
                name = study+str(cycle)
                folder = base/host
                scores = json.loads((folder/(name+'.score.json')).read_text())
                with gzip.open(folder/(name+'.json.gz'),'rt') as file:
                    records = json.load(file)['records']
                for task, modes in scores.items():
                    values = modes['shared']['ratios']
                    ratios.extend(values)
                    for index, value in enumerate(values):
                        key = [host, cycle+1, task, index+1]
                        prior = next((p[4] for p in previous[study]['missed'] if p[:4]==key),None)
                        if prior is not None:
                            revisit.append(dict(window=key,previous=prior,current=round(value,5)))
                        if value > 1.30:
                            details = {}
                            for mode in ('pinned','shared'):
                                group = [r for r in records if r['task']==task and r['mode']==mode]
                                if len(group)!=11:
                                    raise ValueError('Incomplete session group')
                                details[mode] = timing(group,index)
                            outliers.append(dict(window=key,ratio=round(value,5),**details))
            if len(ratios)!=108:
                raise ValueError('Incomplete host')
            passed[host] = sum(r<=1.30 for r in ratios)
            seen.extend(ratios)
        result[study] = dict(passed=sum(passed.values()),hosts=passed,missed=outliers,
                             previous_windows=revisit,median=round(statistics.median(seen),5),
                             worst=round(max(seen),5))
    return result


if __name__=='__main__':
    print(json.dumps(report(),indent=2))
