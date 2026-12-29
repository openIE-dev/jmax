% MATLAB and GNU Octave. Columns are baseline success, candidate success, paired.
function metrics=compare(filename)
  a=dlmread(filename,',');
  assert(size(a,2)==3 && size(a,1)>0 && all(a(:)==0 | a(:)==1));
  n=size(a,1);
  d=a(a(:,3)==1,2)-a(a(:,3)==1,1);
  w=sum(d==1);
  l=sum(d==-1);
  m=n-length(d);
  metrics=[sum(a(:,1))/n, sum(a(:,2))/n, n-m, w, l, (sum(d)-m)/n, (sum(d)+m)/n];
end
