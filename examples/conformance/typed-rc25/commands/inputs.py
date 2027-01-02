"""Create deterministic, synthetic inputs for the manual in an empty folder."""
from pathlib import Path
import math

def create(folder):
    def write(name, rows):
        (folder/name).write_text("".join(str(s)+"\n" for s in rows),encoding="utf-8")
    def matrix(name,a):
        write(name,(" ".join(str(x) for x in r) for r in a))
    def triplets(name,a):
        write(name,(f"{i} {j} {v}" for i,row in enumerate(a) for j,v in enumerate(row) if v))
    a=[[4,1,0],[1,3,1],[0,1,2]]
    matrix("A.dat",a)
    matrix("K.dat",a)
    matrix("M.dat",[[1,0,0],[0,2,0],[0,0,3]])
    matrix("B.dat",[[1,2],[3,4],[5,6]])
    triplets("big.txt",a)
    write("b.vec",[6,10,8])
    write("f.vec",[6,10,8])
    tri=[[4 if i==j else -1 if abs(i-j)==1 else 0 for j in range(16)] for i in range(16)]
    matrix("matrix.dat",tri)
    triplets("laplacian.txt",tri)
    matrix("counts.dat",[[1+(i*j+3*i+j*j)%13 for j in range(8)] for i in range(16)])
    matrix("data.dat",[[i/4,2*math.exp(0.25*i/4)] for i in range(17)])
    write("data.csv",["region,sales,cost","east,10,4","west,15,8","east,11,5","west,7,3"])
    write("sales.csv",["city,revenue","NY,120","LA,200","NY,90","SF,150"])
    write("fit.csv",[f"{i/4},{2*math.exp(i/16)}" for i in range(17)])
    write("series.dat",[5+i/40+math.cos(i/4)+0.2*math.sin(i*7) for i in range(96)])
    write("sales.dat",[10+i/10+math.sin(math.pi*i/6)+0.03*math.cos(i) for i in range(96)])
    write("track.dat",[i/5+math.cos(2*i)/10 for i in range(50)])
    write("signal.dat",[math.sin(2*math.pi*i/32)+0.2*math.cos(2*math.pi*i/5) for i in range(1024)])
if __name__=="__main__":
    if any(Path.cwd().iterdir()):
        raise SystemExit("Choose an empty directory for the example data.")
    create(Path.cwd())
