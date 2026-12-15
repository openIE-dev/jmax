module PowerDual
export Dual
struct Dual <: Number
    value::Float64
    slope::Float64
end
Base.:*(x::Dual, y::Dual) = Dual(x.value*y.value, x.slope*y.value + x.value*y.slope)
Base.:+(x::Dual, y::Dual) = Dual(x.value+y.value, x.slope+y.slope)
end
