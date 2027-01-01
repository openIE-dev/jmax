options(digits=17)
cat(R.version.string,"\n",sep="")
m <- as.matrix(read.table("inputs.tsv",sep="\t",header=FALSE))
for (i in seq_len(nrow(m))) {
    task <- m[i,1]
    n <- m[i,3]
    a <- m[i,4]
    b <- m[i,5]
    k <- seq_len(n)
    result <- switch(as.integer(task),
        sum(a*sin(k*b))/60,
        2*mean(sin(k*a)*sin(k*a+b)),
        mean(1-(k*a)^b),
        sum((k*a-b)^2)/(n-1))
    cat(sprintf("%d\t%d\t%.17g\n",task,m[i,2],result))
}
