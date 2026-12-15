"""Build an editable JMax notebook and replay a two-unit digital design review."""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import tarfile


HERE = Path(__file__).resolve().parent
PENDING = 'Physical qualification pending'
STEPS = [
    ('Review', 'Record the site owner and approved fixture, drawing revision, instrument, date and evidence reference.'),
    ('Acceptance', 'Agree on the service, outage limit, swap limit and energy reserve. Four minutes is a design target only.'),
    ('Inventory', 'Record distinct primary and spare IDs. Verify each part and the approved software revision against owner records.'),
    ('Primary', 'Compare the housing and opening measurements against the approved drawing. Record exceptions.'),
    ('Spare', 'Repeat the independent measurements and interface review for the spare.'),
    ('Installation', 'Use the owner-approved installation procedure on the approved fixture. Record installer sign-off.'),
    ('Baseline', 'Record a timestamped weather reading and its arrival at the local receiver. Leave unavailable evidence blank.'),
    ('Replacement', 'Use the approved swap procedure. Record the start, service interruption, restoration and any failed attempts.'),
    ('Recovery', 'Check a fresh weather reading and local delivery after the swap. Record reserve and exceptions.'),
    ('Rollback', 'If acceptance fails, follow the owner recovery plan and record the outcome separately.'),
    ('Disposition', 'Retain every observation and request independent review before field use.'),
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify_sources(ref, archive):
    geo = ref['geometry']
    assert sha(archive) == geo['sha256'], 'Unreviewed release archive'
    with tarfile.open(fileobj=io.BytesIO(archive)) as pack:
        mesh = pack.extractfile('./cad/enclosure_signback_nema4x.stl').read()
    assert sha(mesh) == geo['meshSha256'], 'Unreviewed housing'
    vertices = [list(map(float, row.split()[1:])) for row in mesh.splitlines()
                if row.strip().startswith(b'vertex ')]
    assert len(vertices) == geo['triangles'] * 3
    assert [max(v)-min(v) for v in zip(*vertices)] == geo['dimensionsMm']
    print('PASS released housing', geo['meshSha256'], geo['triangles'], 'triangles')


def verify_model(ref):
    response = json.loads(subprocess.check_output([
        'curl', '-qfsS', '--max-time', '25', '-H', 'Content-Type: application/json',
        '--data-binary', json.dumps(ref['request']), 'https://studio.thermoedge.ai/api/cad/synthesize'
    ]))
    model = response['cad']
    assert response['ok'] and model['appliance_id'] == 'marker'
    assert model['core_id'] == ref['request']['core'] and model['pods'] == ref['request']['pods']
    assert model['dims_mm'] == ref['geometry']['dimensionsMm']
    assert [{k:r[k] for k in ('id','role','label')} for r in model['parts']] == ref['parts']
    assert response['sim']['thermal']['active_power_w'] == ref['model_w']
    print('PASS public model', model['core_id'], *model['pods'], ref['model_w'], 'W')


def table(rows):
    text = io.StringIO()
    csv.writer(text, lineterminator='\n').writerows(rows)
    return text.getvalue().rstrip('\n')


def study(ref):
    geo = ref['geometry']
    parts = ref['parts']
    assert len({p['id'] for p in parts}) == len(parts) == 8
    book = {'schema':'jmax.notebook.v1', 'cells':[]}
    def add(kind, text):
        book['cells'].append({'type':kind, 'source':text})
    add('md', '# Corridor Marker and spare\n\n' + PENDING +
        '. This is a digital planning study. The released artifact covers the sign-back housing. '
        'The equipment service supplies a modeled assembly. Component ratings, fit, installation time, service and reserve require separate evidence.\n\n'
        'Archive SHA-256  ' + geo['sha256'] + '\n\nHousing SHA-256  ' + geo['meshSha256'])
    add('code', 'let housing_mm = '+json.dumps(geo['dimensionsMm'])+
        '\nlet spare_reference_mm = housing_mm\nspare_reference_mm')
    add('md', '## Geometry review\n\nBoth units reference the same digital drawing. '
        'Leave the field columns empty until an inspection. Nominal profiles are in millimetres.')
    profiles = [['feature','nominal_mm','primary_mm','spare_mm']]
    for name, val in zip(['width','height','depth','rear diameter (8)','side +X diameter (2)','side -X diameter (1)'],
                         [*geo['dimensionsMm'],geo['rearXYDiameterMm'][0][2],geo['positiveX_YZDiameterMm'][0][2],geo['negativeX_YZDiameterMm'][0][2]]):
        profiles.append([name,val,'',''])
    add('code','let inspection = read_csv('+json.dumps(table(profiles))+')\ninspection')
    add('md','## Planning bill of materials\n\nEach line counts one assembly per model. '
        'Mounting hardware, storage sizing, part numbers and purchasing approval remain open. '
        'One primary and one cold spare require two assembly sets.')
    bom = [['id','assembly','primary','spare','total']]+[[p['id'],p['label'],1,1,2] for p in parts]
    add('code','let bom = read_csv('+json.dumps(table(bom))+')\nbom')
    add('md','## Active energy\n\nThe model uses 25 °C, a 350 mW base allowance, a 5.5 W C3 Pro, '
        'an 85 mW weather pod and a 240 mW radar pod. Change the hours below. '
        'The result is [active W, demand Wh] for one active unit. The spare stays off. No generation or autonomy is assumed.')
    add('code','let hours = 24.0\nlet active_mw = '+json.dumps(list(ref['load_mw'].values()))+
        '\nlet active_w = sum(active_mw) / 1000.0\n[active_w,active_w * hours]')
    add('md','## Installation and replacement checklist\n\nUse the approved fixture and owner procedures. '
        'No step records a completed installation or a measurement.')
    checklist = [['stage','check','status','evidence']]+[[stage,text,'pending',''] for stage,text in STEPS]
    add('code','let review = read_csv('+json.dumps(table(checklist))+')\nreview')
    return book


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jmax',default='jmax')
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--online',action='store_true')
    parser.add_argument('--archive',type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit('Run with Python assertions enabled.')
    ref = json.loads((HERE/'reference.json').read_text())
    if args.online:
        verify_sources(ref,subprocess.check_output([
            'curl','-qfsS','--max-time','30','--max-filesize','8000000',
            'https://docs.thermoedge.ai/releases/thermoedge-hw-fabrication-pack.tar.gz'
        ]))
        verify_model(ref)
    elif args.archive:
        verify_sources(ref,args.archive.read_bytes())
    else:
        print('Offline replay of the saved reference. No live comparison.')
    book = study(ref)
    args.out.mkdir(parents=True,exist_ok=True)
    path = args.out/'marker.jmnb'
    path.write_text(json.dumps(book,indent=2,ensure_ascii=False)+'\n', encoding='utf-8')
    cmd = [args.jmax,'notebook',str(path),'--json','--fresh']
    output = subprocess.check_output(cmd,timeout=45)
    (args.out/'results.jsonl').write_bytes(output)
    rows = [json.loads(line) for line in output.splitlines()]
    assert [r['cell'] for r in rows] == [2,4,6,8,10] and all(r['ok'] for r in rows)
    assert rows[0]['result']['numeric'] == [220,140,42]
    power, demand = rows[3]['result']['numeric']
    assert math.isclose(power,6.175,abs_tol=1e-12) and math.isclose(demand,148.2,abs_tol=1e-10)
    assert abs(ref['model_w']-power) <= 0.0050001
    print('PASS modeled single-unit power',power,'W and day demand',demand,'Wh')
    for index, name in [(1,'inspection'),(2,'bom'),(4,'installation')]:
        result = rows[index]['result']
        keys = [c['name'] for c in result['columns']]
        cols = {c['name']:c['values'] for c in result['columns']}
        if name == 'inspection':
            assert cols['nominal_mm'] == [220,140,42,7,16.2,12.4]
            assert cols['primary_mm'] == cols['spare_mm'] == [None]*6
        elif name == 'bom':
            assert cols['id'] == [p['id'] for p in ref['parts']]
            assert cols['assembly'] == [p['label'] for p in ref['parts']]
            assert cols['primary'] == cols['spare'] == [1]*8 and cols['total'] == [2]*8
        else:
            assert list(zip(cols['stage'],cols['check'])) == STEPS
            assert cols['status'] == ['pending']*11 and cols['evidence'] == [None]*11
        values = list(zip(*cols.values(), strict=True))
        assert len(values) == result['rows']
        with (args.out/(name+'.csv')).open('w',newline='',encoding='utf-8') as out:
            csv.writer(out,lineterminator='\n').writerows([keys,*values])
    print('PASS 8 assemblies for each unit, 12 blank readings, 11 pending installation checks')
    print(PENDING)
    for file in ['marker.jmnb','inspection.csv','bom.csv','installation.csv']:
        print(sha((args.out/file).read_bytes()),file)


if __name__ == '__main__':
    main()
