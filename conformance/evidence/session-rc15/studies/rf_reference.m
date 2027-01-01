function rf_reference(out)
% Pending licensed MATLAB RF Toolbox replay. Use the local synthetic fixture.
assert(~isfile(out) && ~isfile([out '.version.txt']))
s = sparameters('fixture.s1p');
assert(s.Impedance == 50)
g = reshape(s.Parameters(1,1,:),[],1);
f = s.Frequencies(:);
z = 50*(1+g)./(1-g);
% Series resistance trims input reflection but dissipates power.
rows = [];
for r = [14.5 15 15.5]
    a = abs((z+r-50)./(z+r+50));
    k = find(a <= sqrt(0.1));
    assert(k(1)>1 && k(end)<length(f) && all(diff(k)==1))
    left = k(1)-1:k(1);
    right = k(end):k(end)+1;
    lo = interp1(a(left),f(left),sqrt(0.1));
    hi = interp1(a(right),f(right),sqrt(0.1));
    rows = [rows; r lo hi hi-lo min(a)]; %#ok<AGROW>
end
writetable(array2table(rows,'VariableNames',{'ohms','low_hz','high_hz','bandwidth_hz','min_gamma'}),out)
fid = fopen([out '.version.txt'],'w');
assert(fid >= 0)
fprintf(fid,'%s\n%s\n',version,evalc('ver rf'));
fclose(fid);
end
