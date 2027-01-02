"""Verify the signed preview distributions without extracting or executing their contents."""
from pathlib import Path
import hashlib
import json
import stat
import subprocess
import sys
import tarfile
import zipfile

# Platform, version, file suffix, archive digest
releases = [
    ('aarch64-apple-darwin',15,'.tar','618658d76823c9e48810fb9c635b7e4bfd6f522d926a2d7d1ca12af99404cea1'),
    ('x86_64-pc-windows-msvc',22,'.zip','f35b6d3a9f6f7c9f6db0d77fd5f2a1b07c46c1058233c7c55820e057e0865283'),
    ('x86_64-unknown-linux-gnu',23,'.tar','6c84cd52c803f1b0dd866c827b7c98d438d57e515f5860adb03b8ef98432b22d'),
    ('x86_64-unknown-linux-gnu',24,'.tar','9b03f2b93b80ee9ae1df9fdbf365f83651dcb40a578179a4842ed25f572bc3b3'),
]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_archive(path):
    items = {}
    def add(name, size, stream):
        parts = name.split('/')
        require(len(parts)==2 and parts[0]==path.stem and parts[1] not in items, 'layout')
        require(0 < size <= 32*1024*1024 and len(items)<8, 'size')
        data = stream.read(size+1)
        require(len(data)==size, 'truncated member')
        items[parts[1]] = data
    if path.suffix=='.zip':
        with zipfile.ZipFile(path) as z:
            for m in z.infolist():
                require(not m.is_dir() and not stat.S_ISLNK(m.external_attr >> 16), 'zip member')
                with z.open(m) as f:
                    add(m.filename,m.file_size,f)
    else:
        with tarfile.open(path,mode='r:') as t:
            for m in t:
                require(m.isfile(), 'tar member')
                if m.name.endswith('/jmax'):
                    require(m.mode & 0o111, 'missing executable mode')
                with t.extractfile(m) as f:
                    add(m.name,m.size,f)
    return items


def check(key, folder, spec):
    arch,rc,suffix,want = spec
    filename = f'jmax-0.1.34-rc.{rc}-{arch}{suffix}'
    sums = (folder/'SHA256SUMS').read_bytes()
    signed = subprocess.run(['ssh-keygen','-Y','verify','-f',key,'-I','jmax-build','-n','jmax-build',
                             '-s',folder/'SHA256SUMS.sig'],input=sums,capture_output=True,timeout=10)
    require(signed.returncode==0,'signature')
    pairs = [line.split('  ',1) for line in sums.decode().splitlines()]
    require(len({name for digest,name in pairs})==len(pairs) and [want,filename] in pairs,'wrong release')
    path = folder/filename
    require(sha(path.read_bytes())==want,'archive')
    items = read_archive(path)
    other = {'COPYRIGHT','LICENSE-APACHE','LICENSE-MIT','NOTICES.txt','inventory.json'}
    require(set(items)==other | ({'jmax.exe','README.txt','origins.json'} if rc==22 else {'jmax','origins.json'}),'inventory')
    exe = items['jmax.exe' if rc==22 else 'jmax']
    if rc==22:
        offset = int.from_bytes(exe[60:64],'little')
        require(exe[:2]==b'MZ' and exe[offset:offset+6]==b'PE\0\0\x64\x86','PE x64')
    elif rc==15:
        require(exe[:8]==bytes.fromhex('cffaedfe0c000001'),'Mach-O arm64')
    else:
        require(exe[:6]==b'\x7fELF\x02\x01' and exe[18:20]==b'\x3e\x00','ELF x86-64')
    bom = json.loads(items['inventory.json'])
    require(bom['bomFormat']=='CycloneDX' and bom['components'],'SBOM')
    return dict(archive=want,binary=sha(exe),components=len(bom['components']),
                inventory=sha(items['inventory.json']),format=arch,verified='project signature and archive only')


if __name__ == '__main__':
    if len(sys.argv)!=6:
        raise SystemExit('Supply trusted allowed_signers, then rc.15, rc.22, rc.23 and rc.24 directories')
    key,*folders = map(Path,sys.argv[1:])
    print(json.dumps([check(key,p,s) for p,s in zip(folders,releases,strict=True)],indent=2))
