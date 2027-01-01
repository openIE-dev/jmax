"""Reuse the published 0.1.31 mathematical checks on one pinned preview."""
from pathlib import Path
import hashlib
import sys

sys.path.insert(0,str(Path.cwd()/'examples/integrals'))
import verify_integrals

if (verify_integrals.VERSION!='0.1.31' or
    hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()!='641f383ad40fd007c6710b7955246e5c755cdd21c538ea247becc3e07ed9ed0d'):
    raise ValueError('Unexpected study or release')
verify_integrals.VERSION='0.1.34-rc.21'
verify_integrals.main()
