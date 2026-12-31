"""Create the two canonical tar archives, given verified input folders."""
from pathlib import Path
import hashlib, io, tarfile, json, sys
out=Path(sys.argv[1])
out.mkdir(exist_ok=True)
for folder,triple in [('mac','aarch64-apple-darwin'),('linux','x86_64-unknown-linux-gnu')]:
    stem="jmax-0.1.34-rc.15-"+triple
    with tarfile.open(out/(stem+".tar"),"w",format=tarfile.USTAR_FORMAT) as tar:
        for name in ["jmax","COPYRIGHT","LICENSE-APACHE","LICENSE-MIT","NOTICES.txt","inventory.json","origins.json"]:
            data=(Path("native39",folder,name) if name=="jmax" else Path(name)).read_bytes()
            info=tarfile.TarInfo(stem+"/"+name)
            info.mode=0o755 if name=="jmax" else 0o644
            info.size=len(data)
            tar.addfile(info,io.BytesIO(data))
    print(hashlib.sha256((out/(stem+".tar")).read_bytes()).hexdigest(),stem+".tar")
