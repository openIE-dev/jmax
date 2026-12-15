module GridBalance
using PowerDual
export net, choice
net(x::Dual, y::Dual) = x*y + Dual(-5.0, -0.25)
net(x::Dual, y::Float64) = net(x, Dual(y, 0.0))
net(x::Float64, y::Dual) = net(Dual(x, 0.0), y)
choice(a::Dual, b) = a.value
choice(a, b::Dual) = b.value
end
