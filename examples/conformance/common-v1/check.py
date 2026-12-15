"""Recompute comparison from the three transcripts and pinned JMax results."""
import argparse, csv, hashlib, io, json, math
from collections import Counter
from pathlib import Path
from run import recipes, scopes, source

here = Path(__file__).resolve().parent
versions = dict(zip(scopes, ("11.1.0","R version 4.5.2 (2025-10-31)","1.11.9")))
pins = {
    "controls":"dd7f66ba1825800d37c75e527fee9ed98eb02ffa32bff419bd99e0506e01bbdb",
    "native":"c047edc1e7a2aaad26de3feae91fcd89fb9a9249276dc0d66b836725dc1572d0",
    "browser":"231f96227245fe1f33f16783cb8f6245c317d026fbead00250d25da858c746ac",
    "next-native":"dcec999635a94e0fd892763c9870ed213c3e19188a69d6a1951943037f7c036a",
    "next-browser":"d96bd103473c8f32a04399359f6070f38be07347e54224d5b6156bb60cb0e83e",
}

def method(key, lang):
    if key.startswith("syntax/"):
        return "result only"
    if lang == "Julia" and key in "erf erfc gamma lgamma ln_gamma".split():
        return "libm"
    if lang == "R" and key in ("spmv", "spsolve"):
        return "dense equivalent"
    formulas = {
        "Octave":"clamp normal_cdf normal_pdf copy",
        "R":"clamp erf erfc copy dot norm cross polyval pinv tr trace rank ndims",
        "Julia":"normal_cdf normal_pdf fft convolve fir_filter",
    }
    shared = "accuracy mse_loss relu sigmoid swish gelu softmax smith_gamma smith_sphere sma max_drawdown npv"
    if key in (formulas[lang]+" "+shared).split() or (lang != "Octave" and key in ("hann","blackman","hamming")):
        return "expression"
    return "library or operator"

def match(x, y, tol):
    if isinstance(x,list):
        return isinstance(y,list) and len(x)==len(y) and all(match(a,b,tol) for a,b in zip(x,y))
    return type(y) in (float,int) and math.isfinite(y) and abs(x-y)<=tol

def parse(raw, lang, cases):
    lines=raw["stdout"].splitlines()
    if lines[0]!=versions[lang] or raw["source"]!=source(scopes.index(lang)):
        raise ValueError(lang+" version or program changed")
    values={}
    for line in lines[1:]:
        key, numbers=line.split("\t")
        a,b,*data=numbers.split()
        r,c=int(a),int(b)
        v=list(map(float,data))
        if key in values or min(r,c)<1 or len(v)!=r*c:
            raise ValueError("duplicate or malformed "+key)
        y=v[0] if len(v)==1 else v if min(r,c)==1 else [v[j::r] for j in range(r)]
        case=cases[key]
        if not match(case["expected"],y,case.get("atol",1e-12)):
            raise ValueError((lang,key,y,case["expected"]))
        values[key]=y
    if values.keys()!=cases.keys():
        raise ValueError("missing cases in "+lang)
    return values

def compare(root, raw):
    inputs={}
    for engine,digest in pins.items():
        data=(root/(engine+".json")).read_bytes()
        if hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError("modified "+engine)
        inputs[engine]=json.loads(data)
    cases=inputs.pop("controls")
    if len(cases)!=115 or set(raw)!=set(scopes) or any(d.keys()!=cases.keys() for d in [recipes,*inputs.values()]):
        raise ValueError("case or engine coverage changed")
    values={lang:parse(raw[lang],lang,cases) for lang in scopes}
    results=io.StringIO()
    writer=csv.writer(results,lineterminator="\n")
    summary={"versions":versions, "methods":{}, "matches":{}, "cases":len(cases)}
    header=["case","input","expected","absolute tolerance"]
    for lang in scopes:
        summary["methods"][lang]=Counter(method(k,lang) for k in cases)
        header.extend(lang+" "+label for label in ("method","expression","result"))
    for name in inputs:
        header.extend([name+" status", name+" result"])
        summary["matches"][name]=Counter()
    writer.writerow(header)
    for key,case in cases.items():
        tol=case.get("atol",1e-12)
        row=[key,case["input"],json.dumps(case["expected"]),tol]
        for j,lang in enumerate(scopes):
            row.extend([method(key,lang),recipes[key][j],json.dumps(values[lang][key])])
        for name,records in inputs.items():
            record=records[key]
            y=record.get("numeric")
            status="rejected" if "error" in record else "matched" if all(
                match(x[key],y,tol) for x in values.values()) else "mismatch"
            summary["matches"][name][status]+=1
            row.extend([status,json.dumps(record.get("error",y))])
        writer.writerow(row)
    return {"summary.json":json.dumps(summary,indent=2,sort_keys=True)+"\n","comparison.csv":results.getvalue()}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("records",type=Path,nargs="?",default=here.parents[2]/"conformance/evidence/inventory-v1")
    parser.add_argument("--generate",action="store_true")
    args=parser.parse_args()
    raw=json.loads((here/"raw.json").read_text())
    for filename,data in compare(args.records,raw).items():
        if args.generate:
            (here/filename).write_bytes(data.encode())
        elif (here/filename).read_bytes()!=data.encode():
            raise ValueError(filename+" changed")
    for field,change in [("stdout",lambda t:t.replace("abs\t1 1 0.4","abs\t1 1 3.4")),
                         ("source",lambda t:t+"x"),("stdout",lambda t:t.rsplit("\n",2)[0])]:
        mutated=dict(raw["Julia"])
        mutated[field]=change(mutated[field])
        try:
            compare(args.records,dict(raw,Julia=mutated))
        except ValueError:
            continue
        raise ValueError("accepted altered input")
    print("345 reference results and three negative tests passed")
