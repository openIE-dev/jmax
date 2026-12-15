# Julia 1.11+, CLI output is parsed as numbers, never as code.
using LinearAlgebra, Random, Printf
const binary = only(ARGS)
const rng = MersenneTwister(4219)
matrix(a) = "[" * join(["[" * join(repr.(r), ",") * "]" for r in eachrow(a)], ",") * "]"
function runop(op, a)
    mktemp() do path, io
        write(io, op, "(", matrix(a), ")\n")
        close(io)
        raw = try
            strip(read(`$binary run $path`, String))
        catch
            @error "Operation failed" op a
            rethrow()
        end
        op == "rank" && return parse(Int, raw)
        @assert startswith(raw,"[") && endswith(raw,"]")
        rows = split(strip(raw, ['[',']']), r"\]\s*,\s*\[")
        numbers = [parse.(Float64,split(r,',')) for r in rows]
        op == "svd" && return only(numbers)
        return reduce(vcat, permutedims.(numbers))
    end
end
function compare()
    cases = 0
    worst = 0.0
    for (m,n) in ((2,3),(3,2),(4,4),(4,7),(7,4)), scale in (1e-100,1e-18,1.0,1e18,1e100)
        a = randn(rng,m,n)
        b = copy(a)
        if m <= n
            b[end,:] .= 2 .* b[1,:]
        else
            b[:,end] .= 2 .* b[:,1]
        end
        for input in (a,b,zeros(m,n))
            x = input .* scale
            r = runop("rank",x)
            s = runop("svd",x)
            p = runop("pinv",x)
            @assert length(s)==min(m,n) && size(p)==(n,m)
            ref = svdvals(x)
            cutoff = max(m,n)*eps()*maximum(ref)
            @assert count(>(cutoff),ref)==r (x,ref,s,r)
            target = pinv(x; atol=cutoff,rtol=0.0)
            err(x,y) = norm(x-y) / max(norm(y),floatmin())
            residuals = (err(s,ref),err(p,target),err(x*p*x,x),err(p*x*p,p),
                         err(x*p,(x*p)'),err(p*x,(p*x)'))
            @assert all(e -> isfinite(e) && e < 1e-10, residuals) (x,residuals)
            worst = max(worst, maximum(residuals))
            cases += 1
        end
    end
    @printf("PASS %d spectra, ranks and pseudoinverses vs Julia %s including four Penrose identities, worst normalized residual %.4g\n",cases,string(VERSION),worst)
end
compare()
