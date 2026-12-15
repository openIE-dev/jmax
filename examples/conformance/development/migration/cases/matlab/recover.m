% In a 2+2+2+1 schedule any two whole bursts yield at least three frames.
p = 0.8;
r = 0.2;
miss = (1-p)^4 + 4*p*(1-p)^3;
decoded = (1-r)*0.995328 + r*(1-miss);
