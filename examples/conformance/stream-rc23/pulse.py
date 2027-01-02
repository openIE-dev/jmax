"""Exercise the exact integration and replay controls on both Linux builds."""
from pathlib import Path
import hashlib
import platform
import sys

sys.path.insert(0,str(Path.cwd()/'examples/integrals'))
import verify_integrals

builds = {
    'aarch64': '759ab0f125d07ca11c2f0cb4ffa3abe996ec9144d291a39088e61309da602659',
    'x86_64': '1cf3b9bedf5dc80d83857a050609bf6d4283eb18fe0b71298928672e607ef318',
}
if (verify_integrals.VERSION != '0.1.31' or platform.system() != 'Linux' or
        hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != builds[platform.machine()]):
    raise ValueError('Unexpected study or release')
verify_integrals.VERSION='0.1.34-rc.23'
verify_integrals.main()
