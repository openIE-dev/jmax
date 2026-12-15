# A Julia package-directory environment containing only the two local packages.
empty!(LOAD_PATH)
push!(LOAD_PATH, @__DIR__, "@stdlib")
using PowerDual, GridBalance

# Keep dynamic input loads and a common invocation boundary on every call.
const input = Ref((320.0, 2.0, 0.9375, -0.001953125))
function evaluate(::Val{kind}, ::Val{field}) where {kind,field}
    p, dp, e, de = input[]
    x = kind == :fd ? p : Dual(p, dp)
    y = kind == :df ? e : Dual(e, de)
    getfield(net(x, y), field)
end

function sample(kind, field)
    r = @timed Base.invokelatest(evaluate, kind, field)
    (r.value, round(Int, r.time * 1e9), Base.gc_alloc_count(r.gcstats), r.bytes)
end

function main(key, output)
    kind, field = Symbol.(split(key, "_"))
    @assert kind in (:dd,:fd,:df) && field in (:value,:slope)
    k, f = Val(kind), Val(field)
    GC.gc()
    first = sample(k, f)
    warm = [sample(k, f) for _ in 1:31]
    @assert all(row->row[1]==first[1], warm)
    types = (kind == :fd ? Float64 : Dual, kind == :df ? Float64 : Dual)
    signature = which(net, types).sig.parameters
    @assert (signature[2], signature[3]) == types
    @assert Base.isambiguous(which(choice,(Dual, Float64)), which(choice,(Float64, Dual)))
    for (fn, a, b) in ((net,1.0,1.0), (choice,Dual(1.0,0.0),Dual(2.0,0.0)))
        try
            Base.invokelatest(fn,a,b)
            error("unexpected method")
        catch e
            @assert e isa MethodError && e.f === fn
        end
    end
    open(output, "w") do io
        println(io, join((VERSION, Sys.ARCH, key, signature[2], signature[3], "missing", "ambiguous"), ','))
        for row in [first;warm]
            println(io, join(row, ','))
        end
    end
    println("PASS Julia ",VERSION," ",key," ",first[1]," ",signature[2]," ",signature[3])
end
main(ARGS...)
