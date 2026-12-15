read_station <- function(file) read.csv(file, colClasses=c(station="character"), na.strings="", stringsAsFactors=FALSE)
d <- read_station("readings.csv")
stations <- read_station("stations.csv")
stopifnot(!anyDuplicated(stations$station))
d$day <- as.Date(d$day,format="%Y-%m-%d")
stopifnot(!anyNA(d$day))
d$band <- factor(d$band, levels=c("mid","low","high"), ordered=TRUE)
joined <- merge(d,stations,by="station",all.x=TRUE,sort=FALSE)
joined <- joined[order(joined$sample),]
stopifnot(identical(joined$station,d$station),sum(is.na(joined$label))==1)
cat(R.version.string,"\n",sep="")
cat(paste(c("levels", levels(d$band)),collapse=" "),"\n",sep="")
cat(paste(c("days",as.integer(d$day - min(d$day))),collapse=" "),"\n",sep="")
write.table(joined, file="", sep=",", row.names=FALSE, quote=FALSE, na="NA")
# Right-aligned windows include the current row and the preceding row in
# the same station, with stable sample ordering for equal calendar days.
ordered <- joined[order(joined$station,joined$day,joined$sample),]
ordered$window <- ave(ordered$mw,ordered$station,FUN=function(x) {
  vapply(seq_along(x), function(i) mean(x[max(i-1,1):i],na.rm=TRUE), numeric(1))
})
write.table(ordered[,c("sample","station","window")],file="",sep=",",row.names=FALSE,quote=FALSE,na="NA")
# Absent combinations and combinations with only missing samples stay missing.
p <- with(d,tapply(mw,list(station,band),mean,na.rm=TRUE))
write.table(p,file="",sep=",",row.names=TRUE,col.names=NA,quote=FALSE,na="NA")
