% Independent 10 ms fixed-step replay of the sampled voltage example.
% The plant has constant derivative between action ticks.
args = argv();
assert(numel(args) == 1 && !exist(args{1}, "file"));
voltage = 2; demand = 0; reference = 0; action = 0;
fid = fopen(args{1}, "w");
assert(fid > 0);
fprintf(fid,"time_s,voltage_V,action_V_per_s\n");
for k=0:240
    if k == 37, demand = 3; endif
    if mod(k - 4, 30) == 0, reference = demand; endif
    if mod(k, 20) == 0, action = 0.8 * (reference - voltage); endif
    fprintf(fid, "%.17g,%.17g,%.17g\n", k/100, voltage, action);
    voltage += action / 100;
endfor
assert(fclose(fid) == 0);
