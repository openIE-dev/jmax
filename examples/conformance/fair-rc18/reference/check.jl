using Printf
function run()
    println("Julia ", VERSION)
    for line in eachline("inputs.tsv")
        vals = split(line)
        task, edit, n = parse.(Int,vals[1:3])
        a,b = parse.(Float64,vals[4:5])
        y = if task==1
            sum(k->a*sin(k*b),1:n)/60
        elseif task==2
            2*sum(k->sin(k*a)*sin(k*a+b),1:n)/n
        elseif task==3
            sum(k->1-(k*a)^Int(b),1:n)/n
        elseif task==4
            sum(k->(k*a-b)^2,1:n)/(n-1)
        else
            error("Unknown task")
        end
        @printf("%d\t%d\t%.17g\n",task,edit,y)
    end
end
run()
