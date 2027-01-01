"""Reuse the published 0.1.31 mathematical checks on one pinned preview."""
from pathlib import Path
import hashlib
import sys

sys.path.insert(0,str(Path.cwd()/'examples/integrals'))
import verify_integrals

if (verify_integrals.VERSION!='0.1.31' or
    hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()!='a2e746e77ebeaacc481c2dcda7447d64e6fce731824ca942173f49000de84160'):
    raise ValueError('Unexpected study or release')
verify_integrals.VERSION='0.1.34-rc.20'
verify_integrals.main()
