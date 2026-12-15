# Compare nominal, positional method selection with Julia 1.11 or newer.
# Use an executable built from the JMax commit that introduces typed methods.
const exe = abspath(only(ARGS))
struct Voltage
    value::Float64
end
struct Current
    value::Float64
end
power(v::Voltage, i::Current) = v.value * i.value
power(i::Current, v::Voltage) = power(v,i)
power(v::Voltage, other) = v.value
power(other, i::Current) = i.value
intersection(a::Voltage,b) = a.value
intersection(a,b::Current) = b.value
const declarations = """struct Voltage:
  value: float
struct Current:
  value: float
"""
const methods_jm = [
    "fn power(v: Voltage, i: Current) -> float:\n  v.value * i.value\n",
    "fn power(i: Current, v: Voltage) -> float:\n  power(v,i)\n",
    "fn power(v: Voltage, other: Any) -> float:\n  v.value\n",
    "fn power(other: Any, i: Current) -> float:\n  i.value\n",
]
function replay(source, reason=nothing)
    mktemp() do path, io
        write(io, source, "\n")
        close(io)
        e = IOBuffer()
        out = IOBuffer()
        process = run(pipeline(ignorestatus(`$exe run $path`),stdout=out,stderr=e))
        if isnothing(reason)
            @assert success(process) String(take!(e))
            return parse(Float64,strip(String(take!(out))))
        end
        @assert !success(process) && isempty(take!(out))
        @assert occursin(reason,String(take!(e)))
    end
end
function compare()
    n=0
    for (v, i) in [(Voltage(a),Current(b)) for a in (-4.0,0.0,3.5), b in (2.0,-1.25,0.5)]
        for group in (methods_jm,reverse(methods_jm))
            source = declarations*join(group)*"let v = Voltage($(v.value))\nlet i = Current($(i.value))\n"
            for (args,expected) in [("v,i",power(v,i)),("i,v",power(i,v)),("v,v",power(v,v)),("i,i",power(i,i))]
                @assert replay(source*"power($args)") == expected
                n += 1
            end
        end
    end
    v,i=Voltage(2.0),Current(3.0)
    @assert !applicable(power,1.0,1.0)
    @assert Base.isambiguous(which(intersection,(Voltage,Float64)),which(intersection,(Float64,Current)))
    replay(declarations*join(methods_jm)*"power(1.0,1.0)", "No matching method")
    replay(declarations*join(methods_jm[3:4])*"power(Voltage(2.0),Current(3.0))", "Ambiguous method")
    println("PASS Julia $VERSION typed dispatch $n exact results across two declaration orders, missing and ambiguous calls rejected")
end
compare()
