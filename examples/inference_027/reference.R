# Base R numerical controls. Synthetic paired receiver measurements in mW.
baseline <- c(10,12,11,13,9,20,12,9,14,10,15,12)
candidate <- c(8,11,14,10,10,15,10,8,10,12,13,11)
delta <- baseline - candidate
emit <- function(key, values) cat(key,"\t",paste(sprintf("%.17g", as.numeric(values)),collapse=","),"\n",sep="")
cat(R.version.string,"\n",sep="")
paired <- t.test(baseline,candidate,paired=TRUE)
welch <- t.test(baseline,candidate)
for (key in c("paired","welch")) {
    t <- get(key)
    emit(key,c(t$statistic,t$parameter,t$p.value,t$conf.int))
}
w <- wilcox.test(delta,exact=FALSE,correct=FALSE)
emit("signed_rank",c(w$statistic,w$p.value))
ex <- binom.test(8,11,p=.35)
emit("binomial",c(ex$p.value,ex$conf.int))
emit("fisher",fisher.test(matrix(c(1,9,11,3),nrow=2,byrow=TRUE))$p.value)
chi <- chisq.test(c(25,35,40),p=c(.2,.5,.3))
emit("pearson",c(chi$statistic,chi$parameter,chi$p.value))
p <- c(.02,.045,.001,.02,.9,1,0)
for (method in c("bonferroni","holm","BH","BY")) emit(method,p.adjust(p,method=method))
emit("cohen_dz",mean(delta)/sd(delta))
pooled <- sqrt((var(baseline)+var(candidate))/2)
emit("cohen_d",(mean(baseline)-mean(candidate))/pooled)
for (n in c(8,20,80)) {
    for (type in c("paired","two.sample")) {
        result <- power.t.test(n=n,delta=.65,sd=1,sig.level=.05,type=type,
                               alternative="two.sided",strict=TRUE)
        emit(paste("power",type,n,sep="_"),result$power)
    }
}
samples <- read.table("indices.txt",header=FALSE,colClasses="integer")
stopifnot(ncol(samples)==13,nrow(samples)==8192)
for (seed in c(20261215,19)) {
    idx <- as.matrix(samples[samples[,1]==seed,-1])
    stopifnot(nrow(idx)==4096,all(idx>=1 & idx<=length(delta)))
    means <- rowMeans(matrix(delta[idx],nrow=nrow(idx)))
    bounds <- quantile(means,probs=c(.025,.975),type=7)
    emit(paste0("percentile_",seed),c(mean(delta),bounds,means[1:4]))
}
