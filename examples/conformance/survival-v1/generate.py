"""Generate programs only from the fixed source recipes alongside this study."""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent/'common-v1'))
from run import preambles, recipes, outputs, source

d = Path(sys.argv[1])
d.mkdir(exist_ok=True)
keys = ['km_curve','km_survival','km_rmst','km_quantile','km_stderr','km_before','km_after','km_open','km_zero']
def extra(n,pre,values):
    return pre + ''.join(f'name="{key}"; y={expr}; {outputs[n]}\n' for key,expr in zip(keys,values,strict=True))

base = """
tt=[4;2;2;6]; ee=[1;0;1;0]; times=unique(tt);
risk=arrayfun(@(t) sum(tt>=t),times);
events=arrayfun(@(t) sum(tt==t & ee==1),times);
lost=arrayfun(@(t) sum(tt==t & ee==0),times);
km=cumprod(1-events./risk);
"""
vals = ['[times,risk,events,lost,km]','km(2)','sum(diff([0;times]).*[1;km(1:end-1)])',
        'times(find(km<=.5,1))','km(2)*sqrt(sum(events(1:2)./(risk(1:2).*(risk(1:2)-events(1:2)))))',
        'prod(1-events(times<2)./risk(times<2))','sum(diff([0;2;4;8]).*cumprod([1;1-1/2;1-1/1]))',
        'prod(1-[0,0]./[2,1])','prod(1-[2]./[3])']
(d/'study.m').write_text(source(0)+extra(0,base,vals))
mat = preambles[0].replace('total+=j','total=total+j')
fmt = outputs[0].replace('printf(', 'fprintf(').replace('rows(y)','size(y,1)').replace('columns(y)','size(y,2)').replace('y(:)','full(y(:))')
for key,expr in sorted(recipes.items()):
    e = expr[0].replace('arg(z)','angle(z)').replace('hanning(3)','hann(3)')
    mat += f"""name="{key}";
try
 y={e}; {fmt}
catch err
 fprintf(2,'UNAVAILABLE %s %s\\n',name,err.identifier);
end
"""
mat += base + """
try
 [surv,at]=ecdf(tt,'Censoring',1-ee,'Function','survivor');
 ks=arrayfun(@(t) surv(find(at<=t,1,'last')),times);
 assert(max(abs(ks-km))<1e-12)
 km=ks;
 fprintf(2,'MATLAB ecdf verified\\n');
catch err
 fprintf(2,'MATLAB ecdf unavailable or inconsistent %s\\n',err.identifier);
end
"""
for key,e in zip(keys,vals,strict=True):
    mat+=f'name="{key}"; y={e}; {fmt}\n'
(d/'matlab_reference.m').write_text(mat)
(d/'study.R').write_text(source(1)+extra(1,"""
library(survival)
fit=function(t,e) survfit(Surv(t,e)~1,conf.type="plain")
s=fit(c(4,2,2,6),c(1,0,1,0))
""", ['cbind(s$time,s$n.risk,s$n.event,s$n.censor,s$surv)','s$surv[2]',
      'sum(diff(c(0,s$time))*c(1,head(s$surv,-1)))','min(s$time[s$surv<=0.5])',
      'summary(s)$std.err[2]','summary(s,times=1)$surv',
      'sum(diff(c(0,2,4,8))*c(1,fit(c(2,4),c(1,1))$surv))',
      'fit(c(2,4),c(0,0))$surv[2]','fit(c(0,0,3),c(1,1,1))$surv[1]']))
(d/'study.jl').write_text(source(2)+extra(2,"""
tt=[4,2,2,6]; ee=[1,0,1,0]; times=sort(unique(tt))
risk=[count(>=(t),tt) for t in times]
events=[sum(ee[tt.==t]) for t in times]
lost=[sum(1 .- ee[tt.==t]) for t in times]
km=cumprod(1 .- events./risk)
""", ['hcat(times,risk,events,lost,km)','km[2]','sum(diff([0;times]).*[1;km[1:end-1]])',
      'times[findfirst(<=(0.5),km)]','km[2]*sqrt(sum(events[1:2]./(risk[1:2].*(risk[1:2]-events[1:2]))))',
      'prod(1 .- events[times.<2]./risk[times.<2])','sum(diff([0,2,4,8]).*cumprod([1,1-1/2,1-1/1]))',
      'prod(1 .- [0,0]./[2,1])','prod(1 .- [2]./[3])']))
