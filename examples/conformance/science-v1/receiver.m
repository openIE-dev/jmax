% Run with octave-cli -qf --no-history receiver.m
codes = [2 5 3 6 4 2 1 3];
watts = polyval([0.0625 0.5 0.25], codes);
filtered = filter([0.5 0.25 0.25],1,watts);
smooth = conv(filtered,ones(1,3)/3,'valid')';
reference = [2 3.5 4 4.5 3 2.5]';
C = cov([smooth reference]);
disp(version);
printf('%.17g\n', [sum(watts)/4 quantile(smooth,0.9,1,7) var(smooth) C(1,2) corr(smooth,reference)]);
