"""Reuse the published 0.1.31 mathematical checks on one pinned preview."""
from pathlib import Path
import hashlib
import sys

sys.path.insert(0,str(Path.cwd()/'examples/integrals'))
import verify_integrals

if (verify_integrals.VERSION!='0.1.31' or
    hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()!='ce1285bad7e8ee89f3a6b24e6a1c52c3b0b4c1465b5b1348d8b9e42b6669cb65'):
    raise ValueError('Unexpected study or release')
verify_integrals.VERSION='0.1.34-rc.18'
verify_integrals.main()
