println("Julia ",VERSION)
emit(name, x) = println(name, " ", join(vec(x), ","))
a = [1,2,3,4]
b = a
c = copy(a)
v = view(a,2:4)
b[2] = 9
v[2] = 7
emit("alias", [a; b; c; v])
a[[1,1,4]] = [10,20,30]
emit("repeated", a)
a[2:4] = view(a,1:3)
emit("overlap", a)
a = [1,2,3]
window = view(a,[1,1,3])
window[1] = 9
emit("repeated_view",[a;window])
function during()
    a=[1,2,3]
    seen=Int[]
    for x in a
        push!(seen,x)
        if x==1
            a[2]=8
        end
    end
    emit("live",[seen;a])
end
during()
a=reshape(collect(1:8),2,2,2)
slab=view(a,:,2,:)
slab[:,1]=[9,8]
a[2,1,2]=42
emit("slab",a)
power=reshape([2,4,3,0,4,10,5,0],2,4)
original=copy(power)
second=view(power,2,:)
second[[2,2,4]]=[5,6,12]
emit("corrected",power)
emit("original",original)
emit("delta",power-original)
emit("second",second)
