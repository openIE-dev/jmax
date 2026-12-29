"""Additional synthetic cohorts and lower-tail checks outside the fixed inventory."""
import json
from pathlib import Path
from random import Random
import sys

out = Path(sys.argv[1])
rng = Random(302912)
cases = {}
r = ['library(survival)', 'put=function(key,x) cat(key, paste(sprintf("%.17g",x), collapse=" "), "\\n")']
for i in range(32):
    n = 5 + i * 3
    t = [rng.randrange(20) for _ in range(n)]
    e = [int(rng.random() > (i%8)/9) for _ in t]
    # The final observation is censored, so its Greenwood error is defined.
    t[-1], e[-1] = 20, 0
    name = f'cohort{i}'
    h = 2 + i % 18
    args = f'{t},{e},{h}'
    cases[name] = {'input':f'[km_survival({args}),km_rmst({args}),km_stderr({args})]'}
    r.extend([f't=c({str(t)[1:-1]});e=c({str(e)[1:-1]});h={h}',
              's=survfit(Surv(t,e)~1,conf.type="plain")',
              'at=summary(s,times=h)',
              'area=sum(diff(c(0,pmin(s$time,h)))*c(1,head(s$surv,-1)))',
              f'put("{name}",c(at$surv,area,at$std.err))'])
for i,x in enumerate([-30,-20,-12,-9,-8,-5,-2,-1,-0.5,0,0.5,1,2,5,8]):
    cases[f'z{i}'] = {'input':f'normal_cdf({float(x)})'}
    r.append(f'put("z{i}",pnorm({x}))')
(out/'cohorts.json').write_text(json.dumps(cases))
(out/'cohorts.R').write_text('\n'.join(r)+'\n')
