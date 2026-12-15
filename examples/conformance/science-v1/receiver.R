codes = c(2,5,3,6,4,2,1,3)
watts = .25 + .5*codes + .0625*codes^2
filtered = as.numeric(filter(c(0,0,watts),c(.5,.25,.25),sides=1))[-(1:2)]
smooth = as.numeric(filter(filtered, rep(1/3,3),sides=1))[-(1:2)]
ref = c(2,3.5,4,4.5,3,2.5)
cat(R.version.string,"\n",sep="")
cat(sprintf("%.17g",c(sum(watts)/4,quantile(smooth,.9,type=7),var(smooth),cov(smooth,ref),cor(smooth,ref))),sep="\n")
