"""Write a portable JMax engineering study. No model results are generated here."""
from itertools import product
import json
from pathlib import Path

designs = list(product((8000,16000,32000),(500,1000,2000),(1,2,4)))

inputs = """fn dc(raw: float, start: float, eta: float) -> float:
  raw*eta*min(1.0,floor(raw/start))
fn main():
  let gain = [0.8,1.0,1.2]
  let teg = [(0.020*10.0*k)^2/(4.0*5.0)*1000000.0 for k in gain]
  let motion = [0.1*(0.10*k)^2*1000000.0 for k in gain]
  let optical = [20.0*0.0002*k*1000000.0 for k in gain]
  let radio = [0.002*0.01*k*1000000.0 for k in gain]
  let eff = [0.9,1.0,1.1]
  let heatdc = [dc(teg[i],1500.0,0.80*eff[i]) for i in 0..3]
  let vibdc = [dc(motion[i],500.0,0.70*eff[i]) for i in 0..3]
  let photodc = [dc(optical[i],500.0,0.20*eff[i]) for i in 0..3]
  let rfdc = [dc(radio[i],18.0,0.30*eff[i]) for i in 0..3]
  let source = [1.0,2.0,3.0,4.0]
  let central = [heatdc[1],vibdc[1],photodc[1],rfdc[1]]
  plot line source, central, title="Nominal DC by source index", xlabel="1 heat, 2 motion, 3 light, 4 RF", ylabel="Power (uW)"
  [heatdc[0],heatdc[1],heatdc[2],vibdc[0],vibdc[1],vibdc[2],photodc[0],photodc[1],photodc[2],rfdc[0],rfdc[1],rfdc[2]]"""

sim = """fn simulate(size: float, panel: float, rate: float, cold: float, failure: float) -> vec:
  let charge = size*0.75
  let low = charge
  let lost = 0.0
  let consumed = 0.0
  let service = 0.0
  let autonomy = 0.0
  let online = 1.0
  let overflow = 0.0
  let supply = 0.0
  let leak = 0.0
  let need = 120.0+60.0*rate
  for h in 0..336:
    let hour = h%24
    let daylight = min(1.0,max(0.0,7.0-2.0*cold-abs(hour-11.5)-0.5))
    let dark = min(1.0,max(0.0,36.5-abs(h-155.5)))
    let available = panel*(1.0-0.5*cold)*daylight*(1.0-failure*dark)
    let cap = size-h-1.0
    let waste = max(0.0,charge+available-cap)
    let pool = min(cap,charge+available)
    let drain = min(pool,1.0+floor(pool/1000.0))
    let ok = min(1.0,floor((pool-drain)/need))
    let draw = ok*need
    charge = pool-drain-draw
    supply += available
    leak += drain
    consumed += draw
    overflow += waste
    lost += 1.0-ok
    service += ok*rate
    low = min(low,charge)
    online = online*(1.0-dark*(1.0-ok))
    autonomy += dark*online
  let dollars = 12.0+size/2000.0+panel/250.0
  let efficiency = service*1024.0/((consumed+leak)*0.0036)
  [dollars,autonomy,efficiency,lost,service,low,charge,supply,consumed,leak,overflow]"""

def generate():
    cells = []
    def add(kind,source):
        cells.append(dict(type=kind,source=source))
    add("md","# Energy budget for a reporting node\n\nAll powers are modeled. No instrument data or field estimates are used. The four sources are separate scenarios. Each triple gives low, central and high DC output in microwatts for heat, motion, light and RF. A zero means that the front end has insufficient power to start. Source strength varies by 20% and conversion efficiency by 10% relative to nominal. These are engineering bounds, not probabilities.")
    add("code",inputs)
    add("md","## Fourteen days of operation\n\nAn independent optical supply feeds a 16 mWh store. Compare twelve summer daylight hours with eight winter hours at half power. A three-day interruption starts at hour 120. The vector gives cost in USD, hours served continuously during the 72-hour window, payload bits per consumed joule, brownout hours, reports, minimum and final stored energy, input, service draw, leakage and spilled energy. All energy terms use micro-watt-hours.")
    for label,cold,off in [("Summer",0,0),("Winter",1,0),("Summer interruption",0,1),("Winter interruption",1,1)]:
        add("md","### "+label)
        add("code",sim+f"\nfn main():\n  simulate(16000.0,1000.0,2.0,{cold}.0,{off}.0)")
    add("md","## Select a winter design\n\nConsider 8, 16 and 32 mWh storage, 0.5, 1 and 2 mW panel ratings and 1, 2 and 4 reports per hour, with rate varying fastest. Require at least two reports per active hour and 300 served hours in the winter interruption run. Rank eligible designs by autonomy (40%), delivered bits per joule (35%) and savings (25%). The chart shows all 27 scores. Zero marks ineligibility. An all-zero result means no design qualifies. The result gives winning score and the number of tied designs, then the first winning ID, store in mWh, panel in mW, rate, modeled USD cost, outage autonomy in hours, bits per joule and brownout hours.")
    calls = [f"let d{i} = simulate({s}.0,{p}.0,{r}.0,1.0,1.0)" for i,(s,p,r) in enumerate(designs)]
    def column(label,values):
        return "let "+label+" = ["+",".join(map(str,values))+"]"
    for idx,name in enumerate(("cost","hours","bits","missed")):
        calls.append(column(name,[f"d{i}[{idx}]" for i in range(27)]))
    for k,name in enumerate(("store","panelrating","reports")):
        calls.append(column(name,[f"{x[k]}.0" for x in designs]))
    calls += [
        "let ids = [n+1.0 for n in 0..27]",
        "let allowed = [min(1.0,floor(reports[i]/2.0))*min(1.0,floor((336.0-missed[i])/300.0)) for i in 0..27]",
        "let scores = [allowed[i]*(0.4*hours[i]/72.0+0.35*bits[i]/4000.0+0.25*(36.0-cost[i])/18.0) for i in 0..27]",
        "let best = max(scores)",
        "let ties = [i for i in 0..27 if abs(scores[i]-best)<0.000000001]",
        "let win = ties[0]",
        "let eligible = min(1.0,ceil(best))",
        'plot line ids, scores, title="Winter design ranking", xlabel="Design ID", ylabel="Score"',
        "eligible * [best,sum(1.0 for i in ties),win+1.0,store[win]/1000.0,panelrating[win]/1000.0,reports[win],cost[win],hours[win],bits[win],missed[win]]"
    ]
    add("code",sim+"\nfn main():\n  "+"\n  ".join(calls))
    add("md","## Interpretation\n\nThe recommendation depends on assumed duties, service constraints, component prices and weights. The harvester comparison and node supply are separate scenarios. All results use modeled power. Site estimates, hardware measurements and physical qualification are pending.")
    return json.dumps(dict(schema="jmax.notebook.v1",cells=cells),ensure_ascii=False,indent=2)+"\n"

if __name__=="__main__":
    Path(__file__).with_name("energy.jmnb").write_text(generate())
