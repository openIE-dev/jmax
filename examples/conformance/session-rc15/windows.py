"""Check the Windows archive layout and checksum without claiming Windows execution."""
import hashlib, io, struct, urllib.request, zipfile
name='jmax-0.1.33-x86_64-pc-windows-msvc'
url='https://github.com/openIE-dev/jmax/releases/download/v0.1.33/'+name+'.zip'
with urllib.request.urlopen(url+'.sha256',timeout=45) as res:
    expected=res.read().decode().split()[0]
with urllib.request.urlopen(url,timeout=80) as res:
    raw=res.read()
if hashlib.sha256(raw).hexdigest()!=expected:
    raise ValueError('archive digest')
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    filename=name+'/jmax.exe'
    if z.testzip() or z.namelist().count(filename)!=1:raise ValueError('ZIP layout')
    exe=z.read(filename)
    pe=struct.unpack_from('<I',exe,60)[0]
    if exe[:2]!=b'MZ' or exe[pe:pe+6]!=b'PE\0\0\x64\x86':raise ValueError('target')
print('PASS archive',expected,filename,hashlib.sha256(exe).hexdigest())
