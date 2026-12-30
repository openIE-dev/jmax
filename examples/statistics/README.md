# Statistics

From the repository root, fit a straight line to five observations.

```bash
jmax run examples/statistics/stats.jm
```

The result contains the intercept (0.05), slope (1.99) and coefficient of determination (about 0.9973). To compare three groups, use the included synthetic measurements. Each file holds one observation per line.

```bash
cd examples/statistics
jmax stats g1.txt
jmax ttest g1.txt g2.txt
jmax anova g1.txt g2.txt g3.txt
```

The first group has mean 3 and sample standard deviation about 1.58. Welch’s test compares the first two means and gives t = −2 with 8 degrees of freedom. The one-way ANOVA compares all three means and gives F = 8 with 2 and 12 degrees of freedom.
