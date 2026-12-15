"""Independently verify all nine signed files with OpenSSL 3."""
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "catalog"

def verify(key, data, signature, tmp):
    # SubjectPublicKeyInfo header for the Ed25519 algorithm identifier.
    (tmp/"key.der").write_bytes(bytes.fromhex("302a300506032b6570032100"+key))
    (tmp/"message").write_bytes(data)
    (tmp/"signature").write_bytes(signature)
    return subprocess.run(["openssl","pkeyutl","-verify","-pubin","-inkey",str(tmp/"key.der"),
                           "-keyform","DER","-rawin","-in",str(tmp/"message"),"-sigfile",str(tmp/"signature")],
                           capture_output=True).returncode == 0

def verify_catalog():
    policy = json.loads((CATALOG/"trust.json").read_bytes())
    key = (CATALOG/"public.hex").read_text()
    files = sorted((CATALOG/"registry").glob("*.jmx"))
    if len(files) != 9:
        raise ValueError("incomplete catalog")
    with tempfile.TemporaryDirectory() as tmp:
        for file in files:
            data = file.read_bytes()
            artifact = json.loads(data)
            payload = artifact["payload"]
            m = payload["manifest"]
            source = ROOT/"sources"/(m["name"]+"-"+m["version"])
            source_meta = json.loads((source/"JMax.json").read_bytes())
            source_meta["targets"].sort()
            if (m != source_meta or payload["source"] != (source/"lib.jm").read_text()
                    or artifact["key"] != key or policy["publishers"][m["name"]] != [key]
                    or file.name != m["name"]+"@"+m["version"]+".jmx"):
                raise ValueError("catalog differs from source or policy")
            msg = b"JMax source extension v1\0"+json.dumps(payload, ensure_ascii=False, separators=(",",":")).encode()
            sig = bytes.fromhex(artifact["signature"])
            if not verify(key,msg,sig,Path(tmp)) or verify(key,msg+b"!",sig,Path(tmp)):
                raise ValueError("signature check failed")
            print("SIGNATURE",file.name,hashlib.sha256(data).hexdigest())

if __name__ == "__main__":
    print(subprocess.check_output(["openssl","version"],text=True).strip())
    verify_catalog()
