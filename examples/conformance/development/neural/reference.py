"""Independent automatic differentiation and calibration reference for G05."""
from pathlib import Path
import autograd.numpy as np
from autograd import grad
import json
import random

# Normalized synthetic signal margin, supply reserve and channel load.
def generate(seed):
    rng = random.Random(seed)
    def rows(n):
        values = []
        for _ in range(n):
            a,b,c = [round(rng.uniform(-1,1),5) for _ in range(3)]
            logit = 2*a+1.3*b-1.9*c+2.5*a*c-0.2
            values.append([a,b,c,int(rng.random()<1/(1+np.exp(-logit)))])
        return values
    return dict(schema="jmax.network.v1",features=["margin","reserve","load"],hidden=4,
                train=rows(128),validation=rows(48),test=rows(64),
                weights=[round(rng.uniform(-0.7,0.7),6) for _ in range(21)],
                epochs=32,rate=0.6,temperatures=[0.5,0.75,1.,1.25,1.5,2.,3.],bins=10)


def logits(w, data):
    # Row-major hidden weights followed by bias for each unit, then output
    # weights and one output bias. The input rows end in the observed label.
    hidden = np.reshape(w[:16],(4,4))
    x = np.tanh(np.dot(data[:,:3],hidden[:,:3].T)+hidden[:,3])
    return np.dot(x,w[16:20])+w[20]


def log_loss(z,y):
    return np.mean(np.logaddexp(0.,z)-y*z)


def loss(w,data):
    return log_loss(logits(w,data),data[:,3])


def metrics(z,y,bins):
    p = 1/(1+np.exp(-z))
    groups = np.minimum(bins-1,(p*bins).astype(int))
    summary = []
    for i in range(bins):
        mask = groups==i
        summary.append([int(np.sum(mask)),float(np.sum(p[mask])),int(np.sum(y[mask]))])
    return dict(probabilities=p.tolist(),brier=float(np.mean((p-y)**2)),
                nll=float(log_loss(z,y)),accuracy=float(np.mean((p>=0.5)==y)),
                reliability=summary,ece=sum(abs(s-a) for _,s,a in summary)/len(y))


def reference(case):
    w = np.array(case["weights"])
    train = np.array(case["train"])
    validation = np.array(case["validation"])
    test = np.array(case["test"])
    gradient = grad(loss)
    first = gradient(w,train)
    steps = np.eye(len(w))*1e-5
    numerical = [(loss(w+d,train)-loss(w-d,train))/2e-5 for d in steps]
    if np.max(np.abs(first-numerical))>1e-8:
        raise ValueError("gradient check failed")
    history = []
    for _ in range(case["epochs"]):
        history.append(float(loss(w,train)))
        w = w-case["rate"]*gradient(w,train)
    history.append(float(loss(w,train)))
    valid_z=logits(w,validation)
    scores=[float(log_loss(valid_z/t,validation[:,3])) for t in case["temperatures"]]
    temperature=case["temperatures"][int(np.argmin(scores))]
    z=logits(w,test)
    return dict(first_gradient=first.tolist(),finite_difference=numerical,loss=history,
                final_gradient=gradient(w,train).tolist(),weights=w.tolist(),
                validation_nll=scores,temperature=temperature,
                raw=metrics(z,test[:,3],case["bins"]),
                calibrated=metrics(z/temperature,test[:,3],case["bins"]))


if __name__=="__main__":
    for seed in (719,20261215):
        case=generate(seed)
        result=reference(case)
        for key,value in [("input",case),("reference",result)]:
            Path(f"{key}-{seed}.json").write_text(json.dumps(value,allow_nan=False,indent=2)+"\n")
        print(seed,result["loss"][0],result["loss"][-1],result["temperature"],
              result["calibrated"]["nll"],result["calibrated"]["ece"])
