println("Julia ", VERSION)
a = [1,2,3,4]
b = a
c = copy(a)
v = view(a,2:4)
b[2] = 9
println("alias ",a," copy ",c," view ",v)
v[2] = 7
println("write ",a)
a[[1,1,4]] = [10,20,30]
println("repeat ",a)
a[2:4] = view(a,1:3)
println("overlap ",a)
function during()
 a=[1,2,3]
 seen=Int[]
 for x in a
   push!(seen,x)
   if x==1
     a[2] = 8
   end
 end
 println("iteration ",seen)
end
during()
