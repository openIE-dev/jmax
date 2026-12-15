"""Check a JMax BPSK receiver with a separate complex-baseband NumPy model."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import subprocess
import sys

import numpy as np
from generate import cases, notebook

if not __debug__:
    raise SystemExit("Enable assertion checks.")

def reference(seed, delay, rotation, loss):
    rng = Random(seed)
    bits = np.array([rng.randrange(2) for _ in range(96)])
    u, v = np.array([[rng.randrange(1,65536) for _ in range(308)] for _ in range(2)]) / 65536
    pilot = np.array([1,1,1,1,1,-1,-1,1,1,-1,1,-1,1])
    encoded = bits.repeat(3)
    tx = 2*encoded-1
    samples = np.pad(np.r_[pilot,tx], (delay,7-delay))
    # Linear link budget in milliwatts, independent of the JMax dB summation.
    received = 1.0 * 10**.2 * 10**.2 / (10**(loss/10) * 10**.2)
    noise = 1e-11
    z = np.sqrt(-np.log(u)*noise/received) * np.exp(2j*np.pi*v)
    rx = samples*np.exp(1j*rotation) + z
    scores = np.abs(np.correlate(rx,pilot,"valid")[:8])**2
    at = int(scores.argmax())
    assert at == delay
    estimate = np.linalg.lstsq(pilot[:,None], rx[at:at+13], rcond=None)[0][0]
    payload = rx[at+13:at+301] / estimate
    evm = np.linalg.norm(payload-tx)/np.linalg.norm(tx)
    hard = (payload.real>0).astype(int)
    decoded = (np.count_nonzero(hard.reshape(-1,3),axis=1)>=2).astype(int)
    errors = int(np.count_nonzero(hard-encoded))
    residual = int(np.count_nonzero(decoded-bits))
    metrics = [at, 10*np.log10(received/noise), errors/288, residual/96, evm]
    return dict(bits=bits, chips=tx, frame=samples, ri=rx.real, rq=rx.imag, corr=scores,
                hi=estimate.real, hq=estimate.imag, ei=payload.real, eq=payload.imag,
                hard=hard, decoded=decoded, power_dbm=10*np.log10(received)), metrics

def check(row, case):
    targets, metrics = reference(*case)
    actual = {v['name']:v['numeric'] for v in row['variables']}
    def compare(key, got, want):
        x=np.asarray(got,dtype=float)
        assert x.shape == np.shape(want) and np.isfinite(x).all(),key
        diff=float(abs(x-want).max())
        assert diff < 1e-9,key
        return diff
    errors=[compare(k,actual[k],v) for k,v in targets.items()]
    (figure,)=row['figures']
    xs,ys=figure['data']
    errors.extend((compare("lag",xs,np.arange(8)),compare("plot",ys,targets["corr"]),
                   compare("metrics",row["result"]["numeric"],metrics)))
    return max(errors),[float(x) for x in metrics]

if __name__=="__main__":
    binary=Path(sys.argv[1]).resolve()
    book=Path(__file__).with_name("modem.jmnb")
    assert book.read_bytes()==notebook().encode()
    for label,path in (("JMax",binary),("Notebook",book),("Reference",Path(__file__)),
                       ("Generator",book.with_name("generate.py"))):
        print(label,"SHA256",sha256(path.read_bytes()).hexdigest())
    print("NumPy",np.__version__)
    for mode in ("fresh","incremental"):
        args=[binary,"notebook",book,"--json"]
        if mode=="fresh":
            args.append("--fresh")
        rows=[json.loads(s) for s in subprocess.check_output(args,timeout=60).splitlines()]
        assert [r['cell'] for r in rows]==[3,5,7,9]
        for row, case in zip(rows,cases):
            error,target=check(row,case)
            print("FRAME",mode,*case,*row["result"]["numeric"],*target,error)
            for field in ("chips","ri","corr","eq","hard","decoded","plot","metrics"):
                altered=deepcopy(row)
                if field=="plot":
                    a=altered["figures"][0]["data"][1]
                elif field=="metrics":
                    a=altered["result"]["numeric"]
                else:
                    a=next(v["numeric"] for v in altered["variables"] if v["name"]==field)
                a[-1]+=0.1
                try:
                    check(altered,case)
                except AssertionError as exc:
                    assert str(exc)==field
                else:
                    raise AssertionError("undetected change to "+field)
        print("PASS",mode,"4 offsets, 1152 hard symbols, 384 decoded bits, 4 pilot plots, 32 rejected changes")
