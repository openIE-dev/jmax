"""Build a fresh mdBook output directory for publication. Use Python 3.11+."""
import argparse
import hashlib
from pathlib import Path
import subprocess

def build(exe, directory):
    if directory.exists():
        raise SystemExit("Choose a fresh output directory")
    subprocess.run([exe,"build","--dest-dir",directory],cwd=Path(__file__).resolve().parent,check=True)
    # Older mdBook themes install a no-op handler that browsers block on Pages.
    # Leave future releases alone once they drop it. Keep the asset URL immutable.
    for source in directory.glob("book-*.js"):
        original = source.read_bytes()
        handler = b"window.onunload = function() { };"
        if handler not in original:
            continue
        data = original.replace(b"// Fix back button cache problem\n",b"").replace(handler,b"")
        target = source.with_name("book-"+hashlib.sha256(data).hexdigest()[:12]+".js")
        target.write_bytes(data)
        pages = 0
        for page in directory.rglob("*.html"):
            body = page.read_bytes()
            if source.name.encode() in body:
                page.write_bytes(body.replace(source.name.encode(),target.name.encode()))
                pages += 1
        if not pages:
            raise ValueError("Unexpected mdBook asset references")
        print(f"Updated {pages} pages to use {target.name}")
        source.unlink()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("destination",type=Path)
    p.add_argument("--mdbook",default="mdbook")
    args=p.parse_args()
    build(args.mdbook,args.destination.resolve())
