"""Review the static ecosystem map against the public architecture and release sources."""
import hashlib,sys
from pathlib import Path
diagram,architecture,cli,energy=[Path(x).read_text() for x in sys.argv[1:]]
for label in ('lux-lang','jmax','joule-lang'):
    if label not in diagram or '/'+label+'):' not in architecture or '→ flowG' not in next(line for line in architecture.splitlines() if '/'+label+'):' in line):
        raise ValueError(label)
if 'flow-g' not in diagram or 'jouledb' not in diagram or 'metered by [JouleDB]' not in architecture:
    raise ValueError('flowG metering')
if 'substrate-energy' not in diagram or 'substrate-energy =' not in cli or 'jmax-flowg =' not in cli or 'name = "substrate-energy"' not in energy:
    raise ValueError('telemetry')
for item in sys.argv[1:]:
    print(Path(item).name,hashlib.sha256(Path(item).read_bytes()).hexdigest())
print('PASS static-diagram')
