"""Run a bounded one-shot JMax job in a private Linux namespace."""
import argparse, os, re, resource, signal, stat, subprocess, sys, tempfile
from pathlib import Path

MIB=1024*1024
MAX_INPUT=1500000
MAX_OUTPUT=8*MIB

def snapshot(name):
    if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,127}",name):
        raise ValueError("expected a local file name")
    with os.fdopen(os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC),"rb") as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
            raise ValueError("expected a regular file")
        data=f.read(MAX_INPUT+1)
        if len(data)>MAX_INPUT:
            raise ValueError("file exceeds input limit")
        return data

def limits():
    for key,value in ((resource.RLIMIT_CORE,0),(resource.RLIMIT_CPU,20),
                      (resource.RLIMIT_AS,1024*MIB),(resource.RLIMIT_NOFILE,128),
                      (resource.RLIMIT_FSIZE,MAX_OUTPUT)):
        resource.setrlimit(key,(value,value))

def launch(engine, files, command, payload):
    if len(files)>16 or len(set(files))!=len(files):
        raise ValueError("file count or duplicate name")
    if not command or command[0] not in {"run","eval","notebook","mcp","df"}:
        raise ValueError("choose run, eval, notebook, mcp or df")
    if len(payload)>MAX_INPUT or sum(len(os.fsencode(s))+1 for s in command)>65536:
        raise ValueError("input limit exceeded")
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        budget=8*MIB
        for name in files:
            data=snapshot(name)
            budget-=len(data)
            if budget<0:
                raise ValueError("aggregate file limit exceeded")
            (root/name).write_bytes(data)
        # No host home, system configuration, sockets or host environment.
        args=["/usr/bin/bwrap","--unshare-all","--die-with-parent","--new-session",
              "--cap-drop","ALL","--clearenv","--setenv","HOME","/tmp",
              "--setenv","PATH","/bin","--setenv","RAYON_NUM_THREADS","1",
              "--ro-bind",str(Path(engine).resolve(strict=True)),"/bin/jmax",
              "--proc","/proc","--dev","/dev","--size",str(32*MIB),"--tmpfs","/tmp",
              "--ro-bind",str(root),"/project","--chdir","/project"]
        for lib in ("libm.so.6","libc.so.6","libgcc_s.so.1","ld-linux-x86-64.so.2"):
            source="/usr/lib/x86_64-linux-gnu/"+lib
            target="/lib64/" if lib.startswith("ld-linux") else "/lib/x86_64-linux-gnu/"
            args.extend(["--ro-bind",source,target+lib])
        args.extend(["--remount-ro","/","--","/bin/jmax",*command])
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            # File-backed streams bound memory and prevent pipe deadlocks.
            with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=out,stderr=err,
                                  env={},preexec_fn=limits) as child:
                try:
                    child.communicate(payload,timeout=30)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
                    raise ValueError("job time limit exceeded")
                if out.tell()+err.tell()>=MAX_OUTPUT or child.returncode==-signal.SIGXFSZ:
                    raise ValueError("output limit reached")
                out.seek(0)
                err.seek(0)
                return child.returncode,out.read(MAX_OUTPUT),err.read(MAX_OUTPUT)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--engine",required=True)
    ap.add_argument("--input",action="append",default=[])
    ap.add_argument("command",nargs=argparse.REMAINDER)
    opts=ap.parse_args()
    try:
        data=sys.stdin.buffer.read(MAX_INPUT+1) if opts.command[:1]==["mcp"] else b""
        code,out,err=launch(opts.engine,opts.input,opts.command,data)
        sys.stdout.buffer.write(out)
        sys.stderr.buffer.write(err)
        sys.exit(code if 0<=code<=255 else 1)
    except (ValueError,OSError) as error:
        sys.exit("Offline job rejected: "+(str(error) if isinstance(error,ValueError) else "check engine, input or sandbox availability"))
