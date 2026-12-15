using Statistics
codes = [2,5,3,6,4,2,1,3]
watts = [evalpoly(x,(0.25,0.5,0.0625)) for x in codes]
taps = [0.5,0.25,0.25]
filtered = [sum(taps[j]*watts[k+1-j] for j in 1:min(3,k)) for k in eachindex(watts)]
smooth = [mean(filtered[k-2:k]) for k in 3:length(filtered)]
ref = [2.,3.5,4.,4.5,3.,2.5]
println(VERSION)
foreach(println, [sum(watts)/4,quantile(smooth,0.9),var(smooth),cov(smooth,ref),cor(smooth,ref)])
