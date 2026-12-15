names = {"gain","power","sweep","cube"};
dims = {[2 3],[3 2 4],[2 1 5],[2 3 1 4]};
a = load("signals.mat");
b = load("-hdf5","signals.h5");
assert(numfields(a),4);
assert(numfields(b),4);
for k = 1:4
  shape = dims{k};
  table = a.(names{k});
  assert(isa(table,"double"));
  assert(size(table),shape);
  indices = cell(1,length(shape));
  [indices{:}] = ind2sub(shape,1:numel(table));
  expected = -3.25;
  for d = 1:length(shape)
    expected = expected + (indices{d}-1)*10^(d-1);
  end
  assert(table(:)',expected);
  % Octave exposes raw HDF5 dimensions in reverse order.
  raw = b.(names{k});
  assert(isa(raw,"double"));
  assert(size(raw),fliplr(shape));
  assert(permute(raw,ndims(raw):-1:1),table);
end
disp(version);
disp("PASS Octave MAT and HDF5 shape and coordinates");
if any(strcmp(argv(),"--write"))
  save("-mat7-binary","octave.mat","-struct","a");
end
if any(strcmp(argv(),"--write"))
  save("-hdf5","octave.h5","-struct","a");
end
