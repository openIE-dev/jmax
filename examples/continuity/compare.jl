# Read one task per row. A third column marks a usable, independent pair.
x = [parse.(Int,split(row,',')) for row in readlines(ARGS[1])]
@assert !isempty(x) && all(r -> length(r)==3 && all(in(0:1),r),x)
n = length(x)
matched = filter(r -> r[3]==1,x)
w = count(r -> r[1]<r[2],matched)
l = count(r -> r[1]>r[2],matched)
m = n-length(matched)
println(join([sum(first,x)/n,sum(r->r[2],x)/n,n-m,w,l,(w-l-m)/n,(w-l+m)/n],","))
