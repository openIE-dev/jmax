x <- readRDS("signals.rds")
shapes <- list(gain=c(2,3),power=c(3,2,4),sweep=c(2,1,5),cube=c(2,3,1,4))
stopifnot(setequal(names(x), names(shapes)))
for (key in names(shapes)) {
  d <- shapes[[key]]
  a <- x[[key]]
  stopifnot(is.double(a), all(dim(a)==d),length(dim(a))==length(d))
  coords <- arrayInd(seq_along(a),d) - 1
  reference <- (coords %*% (10^(seq_along(d)-1))) - 3.25
  stopifnot(identical(as.vector(a),as.vector(reference)))
}
cat(R.version.string,"\nPASS RDS dimensions, double storage and all values\n")
if ("--write" %in% commandArgs(trailingOnly=TRUE)) {
  saveRDS(x,"base.rds",version=3,compress=FALSE)
  save(list=names(x),envir=list2env(x),file="base.RData",version=2,compress=FALSE)
}
if (!("--write" %in% commandArgs(trailingOnly=TRUE))) {
  env <- new.env(parent=emptyenv())
  keys <- load("signals.RData", envir=env)
  stopifnot(setequal(keys,names(x)))
  for (key in keys) stopifnot(identical(x[[key]],env[[key]]))
  cat("PASS RData matches RDS by array name, type, dimensions and coordinates\n")
}
