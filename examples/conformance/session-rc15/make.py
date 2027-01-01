"""Build the standalone launcher from the two approved rc.15 sources."""
import hashlib
from pathlib import Path
def pinned(name,sha):
    raw=Path(name).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=sha:raise ValueError(name)
    return raw.decode()
s=pinned('install.py','ae6eb6b94871a1671431f931618ade42eb04191754ebfb1aa6e6b57af8de1380')
p=pinned('placement.py','9ef802016e2f1f757e19c652aa6f2d2932bd85d7b4c574d049bd72cd83d9a7d4')
text=p[:p.index('def main(')].replace('Optional Linux CPU selection','Shared-host Linux launcher')
text+='import hashlib, platform, subprocess\n'+s[s.index('TARGETS='):s.index('PINS=')]+s[s.index('def require('):s.index('def activate(')]
text+=s[s.index('BINARIES ='):s.index('if __name__')]
text+='''
def main(args):
    if not sys.flags.isolated or not sys.platform.startswith('linux'):
        raise SystemExit("Use python3 -I interactive.py on Linux.")
    if not args or args == ['--help']:
        print("Use [--pin] --stream -- session --json or [--pin] -- eval EXPRESSION.")
        return
    # Keep the incoming affinity for shared sessions. A snapshot cannot predict a moving load.
    if args[0] == '--pin':
        args = args[1:]
        cpu, _ = choose()
        if cpu is not None and cpu in os.sched_getaffinity(0):
            try:
                os.sched_setaffinity(0,{cpu})
            except OSError:
                pass
    run_isolated(args)

if __name__ == '__main__':
    main(sys.argv[1:])
'''
Path('interactive.py').write_text(text)
