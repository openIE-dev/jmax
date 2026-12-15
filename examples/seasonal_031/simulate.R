# Deterministic study generator. The timestamp jumps model logging outages.
i <- 0:89
offset <- 7200*i+c(0,420,-780,300,660,-150,60)[i%%7+1]+21600*(i>=25)+28800*(i>=69)
t <- offset/86400
mw <- round(17+0.18*t+2.8*sin(2*pi*t)-1.3*cos(4*pi*t)+0.39*cos(i*7.32)+0.15*sin(i*19.88),6)
mw[c(7,14,15,29,30,47,58,62,77,83,84)] <- NA
write.csv(data.frame(time=1735689600+offset,mw=mw),"receiver.csv",quote=FALSE,row.names=FALSE)
