source("reference.R")
writeLines(sprintf("%.17g",rowMeans(matrix(delta[as.matrix(samples[,-1])],nrow=nrow(samples)))),"replicates.txt")
