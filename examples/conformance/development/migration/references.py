"""Execute only the reviewed sample programs, never a directory of customer inputs."""
import json, os, subprocess, tempfile, csv
from pathlib import Path

def run(*args):
    return subprocess.check_output(args,timeout=60,text=True).strip()

def docker(*args):
    return run("docker","run","--rm","--network","none","--read-only","--tmpfs","/tmp:rw,size=128m",
               "-v",f"{Path.cwd()}:/case:ro","-w","/case","-e","HOME=/tmp","-e","OPENBLAS_NUM_THREADS=1",
               os.environ.get("IMAGE","jmax-stat-reference:013"),*args)

if __name__=="__main__":
    julia=os.environ.get("JULIA","julia")
    refs={"versions":{"octave":docker("octave-cli","-qf","--eval","disp(version)"),
                      "r":docker("Rscript","--vanilla","-e","cat(R.version.string)"),
                      "julia":run(julia,"--version")},"results":{}}
    for name,var in [("octave/ceiling.m","limit"),("octave/energy.m","cost"),
                     ("matlab/recover.m","decoded"),("matlab/regime.m","decoded"),("matlab/transfer.m","required")]:
        refs["results"][name]={"runtime":"octave","stdout":docker("octave-cli","-qf","--eval",
                 f"run('cases/{name}'); printf('%.17g',{var});")}
    for name in ["julia/deadline","julia/reserve"]:
        refs["results"][name]={"runtime":"julia","stdout":run(julia,"--startup-file=no","--compiled-modules=no",
                 f"--project=cases/{name}","-e",f'print(include("cases/{name}/main.jl"))')}
    data=json.loads(Path("cases/r/data.json").read_text())
    with tempfile.TemporaryDirectory(dir=".") as tmp:
        path=Path(tmp)/"data.csv"
        with path.open("w") as handle:
            writer=csv.writer(handle)
            writer.writerow(data)
            writer.writerows(zip(*data.values(),strict=True))
        for name in ["r/offset.R","r/slope.R"]:
            refs["results"][name]={"runtime":"r","stdout":docker("Rscript","--vanilla","reference.R","cases/"+name,str(path.resolve().relative_to(Path.cwd())))}
    print(json.dumps(refs,indent=2,sort_keys=True))
