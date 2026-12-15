# Run on a build host with Julia 1.11+ and a built JMax CLI.
# julia --startup-file=no compare-julia.jl /path/to/jmax
using LinearAlgebra, Random, Printf
const binary = only(ARGS)
const rng = MersenneTwister(2217)
const scales = (1e-100, 1e-15, 1.0, 1e15, 1e100)
vector(xs) = "[" * join(repr.(xs), ",") * "]"
matrix(a) = "[" * join(vector.(eachrow(a)), ",") * "]"
function replay(source)
    mktemp() do path, io
        write(io, source, "\n")
        close(io)
        text = strip(read(`$binary run $path`, String))
        # Parse only numeric arrays. Never execute generated text.
        @assert startswith(text, "[") && endswith(text, "]")
        rows = split(strip(text, ['[', ']']), r"\]\s*,\s*\[")
        return [parse.(Float64, split(s, ',')) for s in rows]
    end
end
function compare()
    maxerr = 0.0
    pairs = 0
    for n in (2, 3, 5, 8), scale in scales, sample in 1:3
        a = randn(rng, n, n) + n*I
        a = circshift(a, (sample % n, 0)) * scale
        b = randn(rng, n) * scale
        reference = inv(a)
        rows = replay("inv(" * matrix(a) * ")")
        @assert length(rows) == n && all(length(row) == n for row in rows)
        actual = reduce(vcat, permutedims.(rows))
        solution = only(replay("solve(" * matrix(a) * "," * vector(b) * ")"))
        @assert length(solution) == n
        x = a \ b
        errors = (norm(actual - reference, Inf) / norm(reference, Inf),
                  norm(solution - x, Inf) / norm(x, Inf),
                  norm(a * actual - I, Inf),
                  norm(a * solution - b, Inf) / norm(b, Inf))
        @assert all(e -> isfinite(e) && e <= 1e-10, errors) (n,scale,sample,errors)
        maxerr = max(maxerr, maximum(errors))
        pairs += 1
    end
    println(strip(read(`$binary --version`, String)), " / Julia ", VERSION)
    @printf("PASS %d inverses and %d solves, maximum relative error or normalized residual %.4g\n", pairs, pairs, maxerr)
end
compare()
