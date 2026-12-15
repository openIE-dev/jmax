"""Generate a JMax study without computing any of its numerical outputs."""
import json
from pathlib import Path

cases = [(1000,55),(800,55),(600,55),(400,25),(400,40),(400,55)]
model = """let tk = temp + 273.15
let ratio = tk/298.15
let band = 1.121*(1.0 - 0.0002677*(temp-25.0))
let il = sun/1000.0*(5.114+0.004539*(temp-25.0))
let sat = 8.196e-10*ratio*ratio*ratio*exp((1.121/298.15-band/tk)/0.00008617333262145)
let a = 2.6373*ratio
let rs = 1.065
let g = sun/381680.0
let oc = a*log(1.0+il/sat)
for j in 0..6:
  let eoc = sat*exp(oc/a)
  oc += (il+sat-eoc-g*oc)/(eoc/a+g)
let peak = oc
for k in 0..11:
  let ep = sat*exp(peak/a)
  let ip = il+sat-ep-g*peak
  let slope = -ep/a-g
  let w = peak-2.0*rs*ip
  peak -= (ip+w*slope)/(2.0*slope*(1.0-rs*slope)-w*ep/(a*a))
let im = il+sat-sat*exp(peak/a)-g*peak
let vm = peak-rs*im
let pm = vm*im"""
sample = """let sc = rs*il
for n in 0..5:
  let es = sat*exp(sc/a)
  sc -= (sc-rs*(il+sat-es-g*sc))/(1.0+rs*(es/a+g))
let diode = [sc+(oc-sc)*i/100.0 for i in 0..=100]
let amps = [il+sat-sat*exp(u/a)-g*u for u in diode]
let volts = [diode[m]-rs*amps[m] for m in 0..=100]
plot line volts, amps, title="CONDITION", xlabel="Voltage (V)", ylabel="Current (A)"
[amps[0],oc,vm,im,pm]"""

def generate():
    cells = []
    def add(kind,source):
        cells.append(dict(type=kind,source=source))
    add("md","# Solar module under changing light\n\nModeled Canadian Solar CS5P-220M. Each trace gives 101 points from short circuit to open circuit. Read the five results as short-circuit current (A), open-circuit voltage (V), maximum-power voltage (V), current (A) and power (W). Hold irradiance at 400 W/m² to isolate temperature in the last three traces.")
    for sun,temp in cases:
        source = f"let sun = {sun}.0\nlet temp = {temp}.0\n" + model + "\n" + sample.replace("CONDITION",f"{sun} W/m² at {temp} °C")
        add("code","fn main():\n  "+source.replace("\n","\n  "))
    add("md","## One hour under moving shade\n\nTwelve modeled five-minute intervals. Shade uniformly reduces light over one module. Cell temperature is prescribed. The tracker starts at the optimal voltage and holds the preceding interval's optimum during each following interval. This deliberate delay isolates tracking loss from shade. A 150 W converter clips the tracked power. Read the results in Wh as clear potential, shade loss, tracking loss, clipping loss and delivered DC energy. The plot shows delivered DC power.")
    def function(name,params,body):
        return "fn "+name+"("+params+") -> float:\n  "+body.replace("\n","\n  ")
    peakv = function("peakv","sun: float, temp: float",model+"\nvm")
    hold = function("held","sun: float, temp: float, vset: float",model.split("let oc")[0]+"""let op = vset+rs*il
for n in 0..9:
  let es = sat*exp(op/a)
  op -= (op-vset-rs*(il+sat-es-g*op))/(1.0+rs*(es/a+g))
max(0.0,vset*(il+sat-sat*exp(op/a)-g*op))""")
    run = """let clear = [400.0,400.0,600.0,800.0,1000.0,1000.0,1000.0,800.0,800.0,600.0,400.0,400.0]
let cell = [25.0,40.0,55.0,55.0,55.0,55.0,55.0,55.0,55.0,55.0,40.0,25.0]
let shade = [1.0,1.0,1.0,1.0,1.0,0.4,0.6,0.5,1.0,1.0,1.0,1.0]
let light = clear .* shade
let target = [peakv(light[i],cell[i]) for i in 0..12]
let ideal = [held(clear[i],cell[i],peakv(clear[i],cell[i])) for i in 0..12]
let available = [held(light[i],cell[i],target[i]) for i in 0..12]
let demand = [target[0],target[0],target[1],target[2],target[3],target[4],target[5],target[6],target[7],target[8],target[9],target[10]]
let tracked = [held(light[i],cell[i],demand[i]) for i in 0..12]
let output = [min(150.0,x) for x in tracked]
let minute = [i*5.0 for i in 0..12]
plot line minute, output, title="After shade, tracking and clipping", xlabel="Interval start (min)", ylabel="Delivered DC (W)"
[sum(ideal)/12.0,sum(ideal-available)/12.0,sum(available-tracked)/12.0,sum(tracked-output)/12.0,sum(output)/12.0]"""
    add("code",peakv+"\n"+hold+"\nfn main():\n  "+run.replace("\n","\n  "))
    add("md","## Limits\n\nThe reference is the published pvlib single-diode example. Newton iteration operates on the internal diode voltage. The first six plots use the published irradiance and temperature conditions. The sequence and controller are synthetic. This calculation excludes substring bypass, hot spots, storage and inverter losses. No field measurements were taken.")
    return json.dumps(dict(schema="jmax.notebook.v1",cells=cells),ensure_ascii=False,indent=2)+"\n"

if __name__=="__main__":
    Path(__file__).with_name("solar.jmnb").write_text(generate())
