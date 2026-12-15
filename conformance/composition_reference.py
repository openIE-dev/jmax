"""Check S03 against the signed sources, locked engines and both sets of samples."""
import csv
import hashlib
import json
import re
from statistics import median

TARGETS = ('linux-aarch64','linux-x86_64','macos-aarch64','macos-x86_64','windows-x86_64')
CASES = [key+'_'+field for key in ('dd','df','fd') for field in ('slope','value')]
KEYS = ('ns','allocations','bytes')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def summary(rows):
    require(len(rows) == 32 and all(len(r)==3 and all(type(n) is int and n >= 0 for n in r)
            and r[0] > 0 and r[2] >= r[1] for r in rows), 'Invalid allocation or timing series')
    return list(rows[0]) + [median(col) for col in zip(*rows[1:])]


def validate_composition(evidence, meta):
    doc = json.loads('\n'.join(evidence['composition-0.2.0.json']))
    lines = evidence['composition-0.2.0.log']
    for k in ('rust','release'):
        require(doc[k] == meta['composition_'+k] and re.fullmatch('[0-9a-f]{40}',doc[k]),
                'Wrong composition revision')
    require(doc['version']=='0.2.0' and lines[:4] == ['Rust '+doc['rust'],'Public '+doc['release'],
            'https://github.com/openIE-dev/jmax/releases/tag/pkg-v0.2.0','pkg-v0.2.0'], 'Different companion')
    require(set(doc['runs']) == set(doc['assets']) == set(TARGETS), 'Missing profile platform')
    require(set(doc['programs']) == set(doc['julia']) == set(CASES), 'Missing Julia case')
    host, = [line for line in lines if line.startswith('Model name:')]
    require('linux-x86_64 '+host in lines, 'Different comparison host')
    inputs = doc['inputs']
    for name, text in inputs.items():
        require(sha(text)+'  examples/composition/'+name in lines, 'Different source input')
    libs = ('dual','grid')
    key = inputs['catalog/public.hex']
    policy = json.loads(inputs['catalog/trust.json'])
    pins = {}
    for lib, label in zip(libs, ('PowerDual','GridBalance')):
        require(inputs[f'julia/{label}/src/{label}.jl'].startswith('module '+label+'\n')
                and f'julia/{label}/Project.toml' in inputs, 'Julia package missing')
        raw = inputs[f'catalog/registry/{lib}@1.0.0.jmx']
        artifact = json.loads(raw)
        manifest = json.loads(inputs[f'sources/{lib}/JMax.json'])
        require(artifact['payload']==dict(manifest=manifest,source=inputs[f'sources/{lib}/lib.jm'])
                and manifest['name']==lib and manifest['version']=='1.0.0'
                and manifest['dependencies']==({'dual':'^1'} if lib=='grid' else {})
                and artifact['key']==key and policy['publishers'][lib]==[key]
                and f'SIGNATURE {lib}@1.0.0.jmx {sha(raw)}' in lines, 'Different signed package')
        pins[lib] = {k:manifest[k] for k in ('version','targets','jmax','dependencies')}
        pins[lib].update(sha256=sha(raw),publisher=key)
    require('julia/compare.jl' in inputs and 'PASS all six dispatch and allocation comparisons' in lines,
            'Missing Julia comparison')
    reference = list(csv.reader(inputs['reference.csv'].splitlines()))
    require(len(reference)==13, 'Incomplete allocation summary')
    expected = {}
    for pos,case in enumerate(CASES):
        mode, field = case.split('_')
        program = inputs['plant/main.jm'].replace('delivered.slope', 'delivered.'+field)
        if mode=='fd':
            program = program.replace('dual__Dual(320.0, 2.0)','320.0')
        if mode=='df':
            program = program.replace('dual__Dual(0.9375, -0.001953125)','0.9375')
        source = ''.join(inputs['sources/'+lib+'/lib.jm']+'\n\n' for lib in libs)+program+'\n'
        require(source==doc['programs'][case], 'Different verified assembly')
        slope = (2 if mode[0]=='d' else 0)*0.9375 - (320/512 if mode[1]=='d' else 0) - 0.25
        value = 320*0.9375-5 if field=='value' else slope
        types = ['Dual' if t=='d' else 'Float64' for t in mode]
        trace = doc['julia'][case]
        rows = list(csv.reader(trace.splitlines()))
        require(rows[0]==['1.11.9','x86_64',case,*types,'missing','ambiguous'] and
                all(len(row)==4 and float(row[0])==value for row in rows[1:]), 'Different Julia dispatch')
        stats = summary([list(map(int,r[1:])) for r in rows[1:]])
        require(sha(trace)+f'  julia/{case}.csv' in lines and
                f"PASS Julia 1.11.9 {case} {value} {' '.join(types)}" in lines, 'Different Julia record')
        require(reference[2*pos+2]==[case,str(value),'Julia',*map(str,stats)], 'Julia summary differs')
        expected[case] = (sha(source), value, ['dual__Dual' if t=='d' else 'f64' for t in mode])
    earlier = json.loads('\n'.join(evidence['packages-0.1.0.json']))
    sums = ''
    for target in TARGETS:
        run = doc['runs'][target]
        asset = doc['assets'][target]
        suffix = '.zip' if target.startswith('windows') else '.tar.gz'
        filename = 'jmax-pkg-0.2.0-'+target+suffix
        require(asset['file']==filename and
                f"ARCHIVE {filename} {asset['archive']} 65 {asset['binary']}" in lines, 'SDK archive changed')
        sums += asset['archive']+'  '+filename+'\n'
        lock = json.loads(run['lock'])
        engine = json.loads(earlier['runs'][target]['lock'])['engine']
        require(lock['engine']==engine and lock['packages']==pins and engine['target']==target,
                'Package pins changed')
        for record in ('COMPANION jmax-pkg 0.2.0 '+asset['binary'],'ENGINE jmax 0.1.16 '+engine['sha256'],
                       'PASS two signed packages, exact dispatch, both rejections, recovery',
                       'REJECT profile revoked package','REJECT source revoked package',
                       'REJECT source destination already exists','REJECT profile project changed',
                       'REJECT run No matching method','REJECT run Ambiguous method',
                       'REJECT profile No matching method','REJECT profile Ambiguous method'):
            require(target+' '+record in lines, 'Missing package replay')
        require(set(run['profiles'])==set(CASES), 'Incomplete profile set')
        for pos,case in enumerate(CASES):
            profile = run['profiles'][case]
            fingerprint, value, params = expected[case]
            require(profile['stable'] is True and profile['scalar']==value and
                    profile['source_sha256']==fingerprint and profile['schema']=='jmax.profile.v1'
                    and profile['tool']=='0.2.0', 'Wrong graph result')
            functions = {f['symbol']:f for f in profile['functions']}
            symbol, = functions['main']['calls']
            require(symbol.startswith('grid__net$') and functions[symbol]['parameters']==params and
                    functions['grid__net$0']['calls']==['dual__mul','dual__add'] and
                    f'{target} PASS {case} {symbol} {value} {fingerprint}' in lines, 'Wrong JMax dispatch')
            samples = [profile['compile'],profile['first'],*profile['warm']]
            require(all(set(s)==set(KEYS) and all(type(s[k]) is int and s[k]>0 for k in KEYS)
                        for s in samples), 'Missing JMax measurement')
            stats = summary([[sum(s[k] for s in samples[:2]) for k in KEYS]]+
                            [[s[k] for k in KEYS] for s in samples[2:]])
            if target=='linux-x86_64':
                require(reference[2*pos+1]==[case,str(value),'JMax',*map(str,stats)], 'JMax summary differs')
            digest = sha(json.dumps(profile,sort_keys=True,separators=(',',':')))
            require(f'{target} {case} {digest} canonical profile' in lines, 'Different raw profile')
    require('Checksums '+sha(sums) in lines, 'Changed package checksums')
