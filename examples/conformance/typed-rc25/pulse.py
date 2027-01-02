"""Exercise the exact integration and replay controls on both Linux builds."""
from pathlib import Path
import hashlib
import platform
import sys

sys.path.insert(0,str(Path.cwd()/'examples/integrals'))
import verify_integrals

builds = {
    'aarch64': '26b3e08bae39688c164ec507674ed0a8648e41f23758ef007c0d53a2db5b7fb2',
    'x86_64': '36df12f1874e5e91530a69dc3c80519bf16f6735ede8d20a8896409385c4b2d6',
}
if (verify_integrals.VERSION != '0.1.31' or platform.system() != 'Linux' or
        hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != builds[platform.machine()]):
    raise ValueError('Unexpected study or release')
verify_integrals.VERSION='0.1.34-rc.25'
verify_integrals.main()
