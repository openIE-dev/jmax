stream <- file("stdin", "r")
repeat {
    line <- readLines(stream, n=1, warn=FALSE)
    if (!length(line)) break
    result <- eval(parse(text=line))
    cat(sprintf("%.17g\n", result))
    flush(stdout())
}
close(stream)
