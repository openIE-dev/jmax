"""Exercise the exact integration and replay controls on both Linux builds."""
from pathlib import Path
import hashlib
import platform
import sys

sys.path.insert(0,str(Path.cwd()/'examples/integrals'))
import verify_integrals

builds = {
    'aarch64': 'bf69a30369b0a3e48941a75b6e12f4fe9d526c1b5bc34ce6b1c3f3b8580be534',
    'x86_64': 'b619d411b2e327363b935af25c8e1bb3feb81766519d52f3b5e7d9bf0a0aba17',
}
if (verify_integrals.VERSION != '0.1.31' or platform.system() != 'Linux' or
        hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != builds[platform.machine()]):
    raise ValueError('Unexpected study or release')
verify_integrals.VERSION='0.1.34-rc.24'
verify_integrals.main()
