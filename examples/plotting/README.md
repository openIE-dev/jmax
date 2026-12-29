# Plotting

`plot` is a statement in JMax. One Scene IR drives SVG, native-GPU, and
interactive WebGPU output. `plot.jm` writes an SVG line chart.

```bash
jmax run examples/plotting/plot.jm
```

The nine samples use their positions as x coordinates. This form works on stable 0.1.33 and preview 0.1.34-rc.5. The stable renderer concatenates two input vectors and uses a generic title. Use the preview for explicit x coordinates and axis labels.

JMax plots `line`, `scatter`, `bar`, `histogram`, `density`, `heatmap`,
`boxplot`, `violin`, `contour`, `polar`, `stem`, 3-D `scatter`, and 3-D
`surface`. See the [visualization reference](https://openie-dev.github.io/jmax/reference/builtins.html).
