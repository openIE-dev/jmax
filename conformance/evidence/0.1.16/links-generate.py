"""Emit reproducible scenario inputs and JMax code for link and service studies."""
from pathlib import Path
import json

paths = """fn db(x: float) -> float:
  10.0*log(x)/log(10.0)
fn rf(m: float, hz: float) -> float:
  2.0*db(4.0*3.141592653589793*m*hz/299792458.0)
fn main():
  let ground = rf(1500.0,915000000.0)+12.0
  let aerial = rf(sqrt(1200.0*1200.0+500.0*500.0),2400000000.0)+2.0
  let leo = rf(550000.0,2000000000.0)+3.0
  let meo = rf(20200000.0,2000000000.0)+3.0
  let geo = rf(35786000.0,2000000000.0)+3.0
  let tunnel = rf(10.0,915000000.0)+0.08*(500.0-10.0)+15.0
  let sound = 2.0*db(1500.0)+1.2*1.5
  let spot = 0.04+0.002*1000.0
  let optical = 2.0*db(spot/0.10)+1.5+3.0
  let loss = [ground,aerial,leo,meo,geo,tunnel,sound,optical]
  let extra = [9.0,10.0,5.0,5.0,5.0,25.0,12.0,30.0]
  let allowed = [120.0,115.0,165.0,185.0,185.0,110.0,75.0,47.0]
  let ids = [1.0,2.0,3.0,4.0,5.0,6.0,7.0,8.0]
  let margin = allowed-loss
  let stress = margin-extra
  plot line ids, stress, title="Stressed margin by path ID", xlabel="Scenario ID", ylabel="Margin (dB)"
  [margin[0],margin[1],margin[2],margin[3],margin[4],margin[5],margin[6],margin[7]]"""

service = """fn main():
  let ids = [1.0,2.0,3.0,4.0,5.0]
  let distance = 100.0
  let speed = [299792458.0,299792458.0,1500.0,1500.0,200000000.0]
  let chips = 32.0+144.0
  let chip_s = 26.0/4160.0
  let air = [128.0/50000.0,128.0/1000000.0,128.0/1000.0,chips*chip_s,128.0/10000000.0]
  let tx = [0.08,0.45,2.0,2.0,0.2]
  let rx = [0.04,0.20,0.4,0.4,0.12]
  let wake = [0.0003,0.001,0.04,0.04,0.0001]
  let p = [0.88,0.98,0.75,0.93,0.999]
  let blocked = [0.02,0.10,0.05,0.05,0.001]
  let attempts = [1.0+(1.0-x)+(1.0-x)^2 for x in p]
  let tries = [(1.0-blocked[i])*attempts[i]+3.0*blocked[i] for i in 0..5]
  let ok = [(1.0-blocked[i])*(1.0-(1.0-p[i])^3) for i in 0..5]
  let joules = [tries[i]*(wake[i]+air[i]*(tx[i]+rx[i])) for i in 0..5]
  let bits = [16.0*x for x in ok]
  let per_j = [bits[i]/joules[i] for i in 0..5]
  let latency = [air[i]+distance/speed[i] for i in 0..5]
  plot line ids, ok, title="Delivery probability by link ID", xlabel="Link ID", ylabel="Success probability"
  [per_j[0],per_j[1],per_j[2],per_j[3],per_j[4]]"""

def generate():
    cells = []
    def add(t,s):
        cells.append(dict(type=t,source=s))
    add("md","# Which path can carry an alert?\n\nThese modeled comparisons answer two separate questions. The first tests path feasibility under different environments. The second compares a common 16-bit alert at 100 m. The delivery probabilities in the second experiment are explicit assumptions, independent of the first experiment. Neither experiment predicts field performance.")
    add("md","## Path margin\n\nRead the eight IDs as ground, aerial, LEO, MEO, GEO, tunnel, underwater acoustic and free-space optical. The result gives nominal dB margin. The chart subtracts additional environmental losses. A negative margin exceeds that path’s assumed loss allowance. The IDs are categories. Ignore connecting segments.")
    add("code",paths)
    add("md","## Comparable alert service\n\nThe IDs are radio, free-space optical, acoustic modem, JANUS baseline and guided fiber. Each carries the same 16 useful bits. Three attempts are allowed. Some incidents block every attempt. Otherwise individual attempts succeed independently. The chart gives delivery probability. The result gives expected delivered bits per active joule across both endpoints. The model excludes acknowledgment energy, idle draw and access scheduling.")
    add("code",service)
    add("md","## Scope\n\nThe JANUS case models baseline timing only. It excludes optional wake tones and cargo. There is no interoperability or certification claim. Power, error probabilities and loss allowances are illustrative. Inspect the assumptions before applying them to a project.")
    return json.dumps(dict(schema="jmax.notebook.v1",cells=cells),ensure_ascii=False,indent=2)+"\n"

if __name__=="__main__":
    Path(__file__).with_name("links.jmnb").write_text(generate())
