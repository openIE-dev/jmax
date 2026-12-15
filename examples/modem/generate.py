"""Build self-contained data fixtures. JMax performs both transmit and receive DSP."""
import json
from pathlib import Path
from random import Random

cases = [(411, 2, 0.0, 101.0), (928, 5, 1.1, 106.0), (101, 7, -1.3, 109.0), (770, 0, 2.2, 113.0)]
def source(seed, shift, angle, loss):
    rng = Random(seed)
    bits = [rng.randrange(2) for _ in range(96)]
    u, v = ([rng.randrange(1,65536) for _ in range(308)] for _ in range(2))
    frame = ["0.0"]*shift + [f"pilot[{i}]" for i in range(13)]
    # Payload samples are indexed in the script, including the channel latency.

    return f"""fn main():
  let seed = {seed}
  let path_db = {loss}
  let phase = {angle}
  let power_dbm = 0.0+2.0+2.0-path_db-2.0
  let noise_dbm = -110.0
  let ratio_db = power_dbm-noise_dbm
  let sigma = sqrt(0.5*exp(-ratio_db*log(10.0)/10.0))
  let bits = {bits}
  let pilot = [1,1,1,1,1,-1,-1,1,1,-1,1,-1,1]
  let symbols = [2.0*x-1.0 for x in bits]
  let chips = [symbols[floor(k/3.0)] for k in 0..288]
  let frame = [{','.join(frame+['chips['+str(i)+']' for i in range(288)]+['0.0']*(7-shift))}]
  let u = {u}
  let v = {v}
  let ray = [sigma*sqrt(-2.0*log(a/65536.0)) for a in u]
  let theta = [2.0*3.141592653589793*a/65536.0 for a in v]
  let ri = [frame[k]*cos(phase)+ray[k]*cos(theta[k]) for k in 0..308]
  let rq = [frame[k]*sin(phase)+ray[k]*sin(theta[k]) for k in 0..308]
  let ci = [sum(ri[j+k]*pilot[j] for j in 0..13) for k in 0..8]
  let cq = [sum(rq[j+k]*pilot[j] for j in 0..13) for k in 0..8]
  let corr = [ci[k]^2+cq[k]^2 for k in 0..8]
  let peak = max(corr)
  let bins = [k for k in 0..8 if corr[k]==peak]
  let offset = bins[0]
  let hi = ci[offset]/13.0
  let hq = cq[offset]/13.0
  let gain = hi^2+hq^2
  let ei = [(ri[offset+13+k]*hi+rq[offset+13+k]*hq)/gain for k in 0..288]
  let eq = [(rq[offset+13+k]*hi-ri[offset+13+k]*hq)/gain for k in 0..288]
  let evm = sqrt(sum((ei[k]-chips[k])^2+eq[k]^2 for k in 0..288)/288.0)
  let hard = [min(1.0,max(0.0,ceil(x))) for x in ei]
  let decoded = [floor((hard[3*k]+hard[3*k+1]+hard[3*k+2])/2.0) for k in 0..96]
  let raw_ber = sum(abs(hard[k]-bits[floor(k/3.0)]) for k in 0..288)/288.0
  let ber = sum(abs(decoded[k]-bits[k]) for k in 0..96)/96.0
  let lags = [1.0*k for k in 0..8]
  plot line lags, corr, title="Pilot correlation for seed {seed}", xlabel="Lag (symbols)", ylabel="Squared magnitude"
  [offset,ratio_db,raw_ber,ber,evm]"""

def notebook():
    cells = [dict(type="md",source="# Can the receiver recover the frame?\n\nA 13-symbol pilot precedes 96 bits sent three times each. The receiver searches eight symbol lags, estimates a complex channel from the pilot and uses a majority vote. Each cell returns detected lag, SNR in dB, pre-vote symbol error fraction, decoded bit error fraction and RMS error vector magnitude as a ratio. The plot shows the acquisition peak.")]
    for case in cases:
        seed,delay,angle,loss = case
        cells.append(dict(type="md",source=f"## Seed {seed}\n\nThe simulated path loses {loss:g} dB, rotates phase by {angle:g} radians and delays the frame by {delay} symbols. The detector only sees I and Q data. Edit path loss or phase to test its sensitivity. The seed labels a fixed realization stored in the cell. Regenerate the notebook to change the random draws."))
        cells.append(dict(type="code",source=source(*case)))
    return json.dumps(dict(schema="jmax.notebook.v1",cells=cells),ensure_ascii=False,indent=2)+"\n"
if __name__=="__main__":
    Path(__file__).with_name("modem.jmnb").write_text(notebook(),encoding="utf-8")
