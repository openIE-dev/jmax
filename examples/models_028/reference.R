# Simulated receiver deployments. No field data or treatment effects are implied.
library(survival)
library(nlme)
cat(R.version.string,"\n",sep="")
for (p in c("survival","nlme")) cat(p," ",as.character(packageVersion(p)),"\n",sep="")
emit <- function(key,v) cat(key,"\t",paste(sprintf("%.17g",as.numeric(v)),collapse=","),"\n",sep="")

# Outages are observed events. One time has two failures and a censoring.
days <- c(2,3,3,3,5,6,8,9,10,11,14,16)
outage <- c(1,1,0,1,0,1,0,1,1,0,1,0)
km <- survfit(Surv(days,outage) ~ 1, conf.type="log-log", conf.int=0.95)
for (k in c("time","n.risk","n.event","n.censor","surv","lower","upper"))
  emit(paste0("km.",k),km[[k]])
emit("km.se",summary(km,censored=TRUE)$std.err)
emit("km.median",unname(quantile(km,probs=0.5,conf.int=FALSE)))

# Repeated power measurements, random intercept per site and common load slope.
site <- factor(rep(LETTERS[1:6],c(4,3,4,4,3,5)))
load <- c(0,1,2,3, 0,1,3, 0,1,2,3, 0,1,2,3, 0,2,3, 0,1,2,3,4)
mw <- c(8.2,9.1,10.9,11.8, 11.2,12.1,15.1, 9.5,10.5,12.4,13.2,
        12.3,13.5,14.2,16.1, 7.3,10.5,11.1, 10.2,11.9,12.9,14.6,15.2)
fit <- lme(mw ~ load, random=~1|site, data=data.frame(site,load,mw), method="REML")
emit("mixed.beta",fixef(fit))
emit("mixed.se",sqrt(diag(vcov(fit))))
emit("mixed.variance",c(as.numeric(getVarCov(fit)),fit$sigma^2))
emit("mixed.site",ranef(fit)[,1])
emit("mixed.residual",residuals(fit,type="response"))
emit("mixed.logLik",logLik(fit))
emit("mixed.icc",as.numeric(getVarCov(fit))/sum(c(as.numeric(getVarCov(fit)),fit$sigma^2)))

# Posterior for successful transmissions and a prior sensitivity check.
for (prior in c(0.5,1,5)) {
  a <- 36+prior
  b <- 4+prior
  k <- 0:10
  pred <- exp(lchoose(10,k)+lbeta(k+a,10-k+b)-lbeta(a,b))
  stopifnot(abs(sum(pred)-1)<1e-12)
  emit(paste0("bayes.",prior),c(a,b,a/(a+b),sqrt(a*b/((a+b)^2*(a+b+1))),
                              qbeta(c(.025,.975),a,b),pbeta(.9,a,b,lower.tail=FALSE),pred))
}
