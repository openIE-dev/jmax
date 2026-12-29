"""Replay the fixed S1P study through native JMax, or compare calibrated CSV pairs."""
from pathlib import Path
import argparse, csv, json, math, subprocess, tempfile

def require(ok, why):
    if not ok:
        raise ValueError(why)

def read(path):
    with Path(path).open(newline="",encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream, strict=True)
        require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames),
                "Missing or repeated column name")
        rows = list(reader)
    require(rows and all(None not in row and None not in row.values() for row in rows),"Incomplete CSV")
    return rows

def compare(model, measurements):
    schema = set("quantity reference_plane frequency_hz rbw_hz value standard_uncertainty source_id calibration_id".split())
    # Values are linear |S11| or spectral power in dBm at the same resolution.
    def index(rows, measured):
        points = {}
        require(set(rows[0]) == schema, "Use the trace template columns")
        for row in rows:
            row = {k:v.strip() for k,v in row.items()}
            kind = row["quantity"]
            hz = float(row["frequency_hz"])
            width = float(row["rbw_hz"])
            value = float(row["value"])
            sigma = float(row["standard_uncertainty"])
            require(all(map(math.isfinite,[hz,width,value,sigma])) and hz>0 and sigma>=0,"Units or uncertainty")
            require((kind=="s11_abs" and width==0 and value>=0) or (kind=="power_dbm" and width>0),"Quantity or RBW")
            require(row["reference_plane"].strip() and row["source_id"].strip(),"Missing provenance")
            require(not measured or row["calibration_id"].strip(),"Calibration required")
            key = (kind,row["reference_plane"],hz,width)
            require(key not in points,"Duplicate reading")
            points[key] = value,sigma,row["source_id"],row.get("calibration_id")
        return points
    x,y = index(read(model),False),index(read(measurements),True)
    require(x.keys()==y.keys(),"Frequency, quantity, bandwidth or plane mismatch")
    require({p[2] for p in x.values()}.isdisjoint(p[2] for p in y.values()),
            "Model and trace source sets must be disjoint")
    output = []
    for key in sorted(x):
        a,u,model_id,_ = x[key]
        b,v,trace_id,cal = y[key]
        require(model_id!=trace_id,"Use separate model and measurement sources")
        sigma = math.hypot(u,v)
        require(math.isfinite(sigma) and sigma>0 and math.isfinite(b-a),"Invalid joint uncertainty")
        score = (b-a)/sigma
        require(math.isfinite(score), "Nonfinite normalized residual")
        output.append(dict(point=key,residual=b-a,combined_standard_uncertainty=sigma,
                           standardized_residual=score,
                           model=model_id,trace=trace_id,calibration=cal))
    return output

def simulate(exe):
    lines = Path("fixture.s1p").read_text().splitlines()
    require(lines[1]=="# MHz S RI R 50","Only the supplied one-port fixture is supported")
    points = []
    for line in lines[2:]:
        f,a,b = map(float,line.split())
        g = complex(a,b)
        z = 50*(1+g)/(1-g)
        require(abs(z-complex(35,12*(f-100)))<1e-10,"Unexpected load")
        points.append((1e6*f,z))
    require([f for f,z in points]==[1e6*i for i in range(95,106)],"Frequency grid")
    out = []
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)/"sweep.jmnb"
        for r in (14.5,15.0,15.5):
            items = []
            for _,z in points:
                x,y = z.real+r,z.imag
                items.append(f"sqrt((({x}-50.0)^2+({y})^2)/(({x}+50.0)^2+({y})^2))")
            p.write_text(json.dumps(dict(schema="jmax.notebook.v1",cells=[dict(type="code",source="["+",".join(items)+"]")])))
            reply = json.loads(subprocess.check_output([exe,"notebook",p,"--fresh","--json"],timeout=15))
            g = reply["result"]["numeric"]
            require(len(g)==len(points) and all(abs(v-abs((z+r-50)/(z+r+50)))<1e-10 for v,(_,z) in zip(g,points)),"Reflection mismatch")
            edge = math.sqrt(0.1)
            low,high = [points[i][0]+1e6*(edge-a)/(b-a) for i,(a,b) in enumerate(zip(g,g[1:])) if (a<=edge)!=(b<=edge)]
            out.append(dict(ohms=r,low_hz=low,high_hz=high,bandwidth_hz=high-low,min_gamma=min(g)))
    return out

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--jmax")
    mode.add_argument("--traces",nargs=2)
    parser.add_argument("--matlab")
    args=parser.parse_args()
    require(not args.matlab or args.jmax,"Supply --jmax to compare MATLAB")
    results=simulate(args.jmax) if args.jmax else compare(*args.traces)
    if args.matlab:
        reference=read(args.matlab)
        require(len(reference)==3,"Expected three resistance settings")
        for row,ref in zip(results,reference):
            for k,v in row.items():
                require(math.isclose(v,float(ref[k]),rel_tol=0,abs_tol=0.001 if k.endswith("_hz") else 1e-10),k)
    print(json.dumps(results,indent=2,allow_nan=False))
