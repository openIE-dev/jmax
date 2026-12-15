"""Check both browser environments against the original profiling study."""
from datetime import datetime
from hashlib import sha256
import json
from math import isfinite
import re


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def positive(value):
    return type(value) is int and value > 0


def nonnegative(value):
    return type(value) in (int, float) and isfinite(value) and value >= 0


def check_costs(r):
    nodes = r['nodes']
    require(0 < len(nodes) <= 64 and r['droppedVisits'] == r['omittedNodes'] == 0,
            'Unexpected trace truncation in small fixture')
    require(positive(r['graphNodes']) and positive(r['total']['allocations'])
            and positive(r['total']['bytes']), 'Missing allocation data')
    seen = set()
    for node in nodes:
        identity = (node['graph'], node['index'])
        require(identity not in seen and positive(node['visits']) and node['operation']
                and node['function'] and all(type(i) is int and i >= 0 for i in identity),
                'Invalid graph attribution')
        seen.add(identity)
    for key in ('ms', 'allocations', 'bytes'):
        values = [n['cost'][key] for n in nodes] + [r['other'][key]]
        total = r['total'][key]
        require(all(nonnegative(x) and (key == 'ms' or type(x) is int)
                    for x in values + [total]), 'Invalid measured cost')
        require(abs(sum(values) - total) < 1e-6, 'Costs do not reconcile')
    require(nonnegative(r['elapsedMs']) and r['elapsedMs'] + 1e-6 >= r['total']['ms'],
            'Elapsed time smaller than exclusive costs')
    require(datetime.fromisoformat(r['started']).utcoffset().total_seconds() == 0,
            'Missing UTC timestamp')


def check_runs(runs, kernel):
    first = 'let gain = 3.0\nlet v = linspace(1.0,8.0,1024)\nlet p = v .* v\nmean(p)'
    end = 'let watts = mean(p) * gain\nwatts'
    main = 'fn main():\n  let x = [1.0,2.0,3.0]\n  mean(x)'
    prefix = '# %% Cell 2\n' + first + '\n\n'
    sources = {'notebook': {2: prefix, 3: main, 4: prefix + '# %% Cell 4\n' + end + '\n\n'},
               'studio': {1: first+'\n', 2: first+'\n# %% Delivery\n'+end}}
    expected = {name+'-'+width for name in ('web','live') for width in ('390','1350')}
    require(set(runs) == expected, 'Incomplete candidate and live browser matrix')
    results, ids = {}, set()
    for pair in runs.values():
        require(set(pair) == {'notebook','studio','meter'}, 'Missing browser comparison')
        for kind, inputs in sources.items():
            run = pair[kind]
            require(run['id'] and run['id'] not in ids and run['document'] == kind
                    and run['schema'] == 'jmax.profile.comparison.v1' and run['kernel'] == kernel
                    and run['clock'] == 'performance.now', 'Wrong profiling scope or kernel')
            ids.add(run['id'])
            require([item['cell'] for item in run['cells']] == list(inputs), 'Cell set changed')
            for item in run['cells']:
                text = inputs[item['cell']]
                require(item['sourceHash'] == sha256(text.encode()).hexdigest(),
                        'Wrong execution prefix')
                fresh, repeat = item['fresh'], item['repeat']
                require(fresh['reused'] == 0 and positive(repeat['reused']),
                        'Missing cold or cached measurements')
                if text != main:
                    require({'elem_mul', 'jmax_linspace'} <= {n['operation'] for n in fresh['nodes']},
                            'Missing vector operations')
                for r in (fresh, repeat):
                    check_costs(r)
                    result = r['resultHash']
                    # Notebook and script prefixes use different cell comments.
                    group = 'main' if text == main else 'end' if end in text else 'first'
                    require(re.fullmatch('[0-9a-f]{64}', result)
                            and results.setdefault(group, result) == result, 'Result drift')
                    elapsed = r['elapsedMs']
                    expected_energy = (
                        dict(kind='estimate', watts=20, source='Example load assumption',
                             joules=20*elapsed/1000 if elapsed else None) if kind == 'notebook'
                        else dict(kind='unavailable', joules=None,
                                  source='Browser has no hardware energy counter'))
                    require(r['energy'] == expected_energy, 'Invalid energy estimate or provenance')
        meter = json.loads(json.dumps(pair['notebook']))
        for i, cell in enumerate(meter['cells']):
            for j, name in enumerate(('fresh', 'repeat')):
                cell[name]['energy'] = dict(kind='external', joules=(i*2+j+1)/1000,
                                            source='Test fixture, simulated')
        require(meter == pair['meter'], 'Unbound meter reading or partial import')
    require(len(set(results.values())) == 3, 'Collapsed result fingerprints')
    return results


def validate_profiles(evidence, meta):
    web = meta['profile_web']
    tag = web[:12]
    study = json.loads('\n'.join(evidence[f'profile-{tag}.json']))
    log = evidence[f'profile-{tag}.log']
    rust = meta['profile_rust']
    require(re.fullmatch('[a-f0-9]{40}', rust) and study['rust'] == rust and study['web'] == web
            and log[:2] == ['Rust '+rust, 'Web revision '+web], 'Wrong profile revisions')
    kernel = study['kernel']
    require(re.fullmatch('[a-f0-9]{20}', kernel), 'Invalid kernel revision')
    for stage in ('web', 'live'):
        lines = evidence[f'{stage}-{tag}.txt']
        require(lines.count('Kernel URL revision PASS '+kernel) == 1, 'Untested kernel')
        for width in ('390', '1350'):
            require(lines.count('PASS profiles '+width+' 3 2 hashes, exclusive costs, cached equality, '
                                'meter binding, rollback, stop, recovery, CSV and JSON') == 1,
                    'Missing profile run')
    require('PASS '+study['wasm']+' https://charlot-lang.dev/wasm/jmax_wasm_bg.wasm'
            in evidence[f'site-{tag}.log'] and study['wasm']+'  jmax_wasm_bg.wasm' in log,
            'Wrong deployed binary')
    checked = check_runs(study['runs'], kernel)
    for key, value in checked.items():
        require(log.count('REFERENCE '+key+' '+value) == 1, 'Browser output differs from checked example')
    for key, group in study['runs'].items():
        for kind, run in group.items():
            digest = sha256(json.dumps(run, sort_keys=True, separators=(',',':')).encode()).hexdigest()
            require(digest+'  '+key+'/'+kind in log, 'Unrecorded browser comparison')
