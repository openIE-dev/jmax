# Synthetic power measurements in mW. Timestamps are Unix seconds.
library(nlme)
emit <- function(name,x) cat(name,"\t",paste(sprintf("%.17g",as.numeric(x)),collapse=","),"\n",sep="")
cat(R.version.string,"\n",sep="")
cat("nlme ",as.character(packageVersion("nlme")),"\n",sep="")
data <- read.csv("receiver.csv",na.strings="NA")
stopifnot(all(diff(data$time)>0))
# Three expanding windows. The forecast function receives no future values.
predict_window <- function(train,future,k,level,half_life) {
  train <- train[!is.na(train$mw),]
  origin <- min(train$time)
  hours <- (train$time-origin)/3600
  ahead <- (future-origin)/3600
  design <- function(t) {
    m <- cbind(trend=t/24)
    for (i in seq_len(k)) m <- cbind(m,sin(2*pi*i*t/24),cos(2*pi*i*t/24))
    colnames(m) <- paste0("x",seq_len(ncol(m)))
    cbind(intercept=1,m)
  }
  x <- design(hours)
  z <- design(ahead)
  rho <- 2^(-1/half_life)
  frame <- data.frame(mw=train$mw,hours,x)
  fit <- gls(reformulate(colnames(x),response="mw",intercept=FALSE),data=frame,
             correlation=corCAR1(rho,form=~hours,fixed=TRUE),method="REML")
  # Direct dense covariance solve, including coefficient estimation uncertainty.
  K <- rho^abs(outer(hours,hours,"-"))
  B <- rho^abs(outer(ahead,hours,"-"))
  W <- t(solve(K,t(B)))
  G <- z - W %*% x
  pred <- G %*% coef(fit) + W %*% train$mw
  V <- fit$sigma^2*(rho^abs(outer(ahead,ahead,"-"))-W%*%t(B)) + G%*%vcov(fit)%*%t(G)
  se <- sqrt(diag(V))
  margin <- qt(1-(1-level)/2,nrow(x)-ncol(x))*se
  list(n=nrow(x),beta=coef(fit),sigma=fit$sigma,mean=pred,se=se,lower=pred-margin,upper=pred+margin)
}
for(i in 1:3){
  cut <- c(50,67,84)[i]
  held <- data[cut+1:6,]
  stopifnot(!anyNA(held))
  pred <- predict_window(data[1:cut,],held$time,c(1,2,2)[i],c(.9,.95,.99)[i],c(2,2,4)[i])
  for(key in names(pred))emit(paste0(i,".",key),pred[[key]])
  error <- held$mw-pred$mean
  emit(paste0(i,".scores"),c(mean(abs(error)),sqrt(mean(error^2)),mean(held$mw>=pred$lower & held$mw<=pred$upper)))
}
