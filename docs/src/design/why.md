# Why JMax

> Write the math. See the result.

Scientific computing fractured into a stack you assemble before you can begin:
a language, a numerics library, a plotting library, an autodiff package, an
optimizer, a dataframe, a unit system — each a separate install, each with its
own conventions, none of them aware of the others. JMax collapses that stack
into one binary where the pieces already fit.

## Three ideas

**Matrices are values.** A matrix, a vector, a symbolic expression, a
dataframe — these are first-class values with the operators mathematics already
gives them. `A \ b` solves a system; `*` multiplies matrices; `'` transposes;
`d/dx` differentiates. There is no array library to import because arrays are
the language.

**Plots are statements.** Visualization isn't a bolted-on package with its own
object model. `plot line xs, ys` is a statement, the same way `let` is. One
Scene IR drives publication SVG, native-GPU rendering, and an interactive
WebGPU canvas — line, scatter, bar, histogram, density, heatmap, boxplot,
violin, contour, polar, parallel-coordinates, 3-D scatter, and 3-D surface, plus
PCA / t-SNE / UMAP projections.

**Energy is a first-class observable.** Every solve reports a receipt carrying
the exact FLOP count of the work it did. Run it with `--measure-energy` and the
joules are read from the machine's own energy counters, minus an idle baseline,
so what you get is the cost the computation actually caused.

That distinction is the point. Pricing operations at a single modelled constant
is off by orders of magnitude, because energy tracks the memory traffic around
the arithmetic rather than the arithmetic itself: dense matrix multiply runs
near 180 pJ per FLOP on the same machine where a sparse solve runs into the
tens of thousands. A receipt that measures says something a receipt that
estimates cannot. The same code runs on CPU, Apple-silicon Metal, or WebGPU,
and reports what it cost.

## What that buys you

- **113 built-in functions** across 15 domains — linear algebra, statistics,
  signal processing, ML primitives, symbolic math, calculus & autodiff,
  optimization, ODEs, hypothesis tests, dataframes, units, and plotting —
  with nothing else to install.
- **Exact where it can be.** Symbolic differentiation, integration, and
  simplification (equality-saturation e-graph); identities you can `verify`
  into a Lean 4 theorem.
- **The same code everywhere.** `.jmax` runs on the CLI, embeds as a Rust
  library, and runs in the browser compiled to WebAssembly — try it at
  [play.charlot-lang.dev](https://play.charlot-lang.dev).
- **Pure Rust.** No Python, no C++ shared libraries, no LAPACK or BLAS to
  install. One binary.

## Position in the openIE-dev ecosystem

JMax is the scientific-computing surface. See [How it fits](./ecosystem.md) for
the full family — flowG (the substrate), Lux and Joule (sibling languages), and
JouleDB (metered persistence).
