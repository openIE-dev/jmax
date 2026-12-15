using LinearAlgebra, SparseArrays
BLAS.set_num_threads(1)
println("Julia ",VERSION)
function row(name,x)
    println(name,",",join(x,","))
end
grid=sparse([1,1,1,2,2,2,3,3,3,4,4,4,5,5],[1,1,2,1,2,3,2,3,4,3,4,5,4,5],
    [1.,3.,-1.,-1.,5.,-1.,-1.,4.,-1.,-1.,4.,-1.,-1.,3.],5,5)
row("grid",grid \ [1.,0.,2.,0.,1.])
row("condition",[cond(Matrix(grid),1)])
row("pivot",[0. 2.;1. 3.] \ [4.,7.])
row("general",sparse([4. -1. 0.;2. 6. 1.;1. 0. 5.]) \ [1.,2.,3.])
row("chol",vec(cholesky([4. 1.;1. 3.]).L))
row("kappa",[cond([4. 1.;1. 3.])])
for (m,n) in ((2,5),(5,2),(4,4))
    A=[Float64(mod(i*7+j*2,11)-5+(i==j ? 7 : 0)) for i=0:m-1,j=0:n-1]
    row("qr_$(m)_$(n)",vec(Matrix(qr(A).R)'*Matrix(qr(A).R)))
end
