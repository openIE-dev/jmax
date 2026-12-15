% Reproduce the copy and iteration cases with GNU Octave numeric vectors.
fprintf("GNU Octave %s\n", version());
a = [1,2,3,4];
b = a;
s = a(2:4);
b(2) = 9;
s(2) = 7;
fprintf("original %s copy %s slice %s\n",mat2str(a),mat2str(b),mat2str(s));
assert(isequal(a,[1 2 3 4]));
assert(isequal(b,[1 9 3 4]));
assert(isequal(s,[2 7 4]));
% Start this part with the same data as Julia after its two alias writes.
a = [1,9,7,4];
a([1,1,4]) = [10,20,30];
fprintf("repeat %s\n", mat2str(a));
assert(isequal(a,[20 9 7 30]));
a(2:4) = a(1:3);
fprintf("overlap %s\n", mat2str(a));
assert(isequal(a,[20 20 9 7]));
a = [1,2,3];
seen = [];
for x = a
  seen(end+1) = x;
  if x == 1
    a(2) = 8;
  end
end
fprintf("iteration %s final %s\n",mat2str(seen),mat2str(a));
assert(isequal(seen,[1 2 3]));
assert(isequal(a,[1 8 3]));
