"""Match successful command runs to the rc.6 command inventory on all three hosts."""
from pathlib import Path
import csv, json, shlex, sys
root=Path(__file__).resolve().parents[3]
evidence=root/'conformance/evidence'
previous=evidence/'release-rc6'
extra=evidence/'commands-rc6'
def read(file):
    return json.loads(file.read_text())

def require(condition,detail):
    if not condition:
        raise ValueError(detail)

def coverage():
    commands=set(read(previous/'linux/surface.json')['help'])
    require(len(commands)==99,'changed command catalog')
    rows={}
    for host in ['linux','linux2','mac']:
        prior=previous/host
        manual=read(prior/'manual.json')
        guide=read(prior/'notebook-rc5-cli_guide.txt')
        new=read(extra/(host+'.json'))
        require(manual['native']==guide['native']==new['binary']==read(prior/'cross.json')['native'],host)
        require(all(c['state']=='pass' for c in manual['cases']),host)
        examples={c['command'] for c in manual['cases'] if c['exit']==0}
        for c in guide['cases']:
            argv=shlex.split(c['command'])
            require(c['exit']==0 and argv[0]=='jmax',argv)
            examples.add(argv[1])
        added=set(new['cases'])
        require(added==commands-examples and len(added)==40, (host,commands-examples-added,added & examples))
        for command in sorted(commands):
            case=new['cases'].get(command)
            if case:
                require(case['exit']==0 and case['expected'],command)
            rows.setdefault(command,[]).append('fixture' if case else 'manual or CLI guide')
    return rows

if __name__=='__main__':
    rows=coverage()
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['command','linux','linux2','mac'])
    writer.writerows([name,*row] for name,row in rows.items())
