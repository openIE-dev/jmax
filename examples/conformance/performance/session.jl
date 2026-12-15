for line in eachline(stdin)
    println(Core.eval(Main, Meta.parse(line)))
    flush(stdout)
end
