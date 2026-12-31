"""Replay historical kernel guides in disposable directories, verifying pins before import."""
from hashlib import sha256
from pathlib import Path
import json, re, shutil, subprocess, tempfile

root = Path(__file__).resolve().parents[1] / 'development'
cases = {
    'assertions': ['assertions'],
    'closures': ['check', 'compare'],
    'exceptions': ['exceptions'],
    'fields': ['verify', 'kernel-check'],
    'format': ['check'],
    'site': ['kernel-check'],
    'smith': ['check'],
}


def replay(name):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)/name
        shutil.copytree(root/name, folder)
        doc = (folder/'README.md').read_text()
        pins = (folder/'studio.txt').read_text() if name == 'smith' else doc
        receipt = {}
        for pattern, filename in [(r'jmax_wasm\.[a-f0-9]{12}\.js', 'kernel.mjs'),
                                  (r'jmax_wasm_bg\.[a-f0-9]{12}\.wasm', 'jmax_wasm_bg.wasm')]:
            (url,) = re.findall('https://charlot-lang[.]dev/wasm/'+pattern, doc)
            (expected,) = re.findall(r'(?m)^([a-f0-9]{64})  '+re.escape(filename)+'$', pins)
            data = subprocess.check_output(['curl', '-fsS', '--retry', '2', '--max-time', '40', url])
            if sha256(data).hexdigest() != expected:
                raise ValueError(url)
            (folder/filename).write_bytes(data)
            receipt[filename] = expected
        if name == 'exceptions' and '```text\n'+(folder/'recover.jm').read_text().rstrip()+'\n```' not in doc:
            raise ValueError('exception example')
        if name == 'smith':
            if subprocess.check_output(['python3', 'reference.py'], cwd=folder) != (folder/'smith.json').read_bytes():
                raise ValueError('Smith reference')
        for script in cases[name]:
            output = subprocess.check_output(['node', script+'.mjs'], cwd=folder)
            if name == 'format' and output != (folder/'kernel.log').read_bytes():
                raise ValueError('formatter')
            receipt[script] = sha256(output).hexdigest()
        return receipt


if __name__ == '__main__':
    receipts = {}
    for name in cases:
        receipts[name] = replay(name)
        print('PASS', name, flush=True)
    Path('guides.json').write_text(json.dumps(receipts, indent=2)+'\n')
