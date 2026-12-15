# Tutorial

Solve a linear system, check a gradient and fit a model using the
[native command line](../install.md). The [browser playground](https://charlot-lang.dev/playground/)
accepts numerical scripts. Run the shell commands in a terminal.
Use an empty directory for the files in this tutorial.

## 1. Evaluate an expression

JMax is math-native: matrices, vectors, and scalars are first-class values, and
the operators mean what they do in mathematics.

```bash
jmax eval "[[2,1],[1,3]] \ [5,10]"
# → [1, 3]      (solves the linear system A x = b)
```

`\` is the solve operator, `*` multiplies matrices, and `'` transposes. No
imports, no setup.

## 2. Write a program

Save the following program as `model.jmax`. The last expression is the result.

```jmax
fn main() -> float:
  let A = [[2.0, 1.0], [1.0, 3.0]]
  let b = [5.0, 10.0]
  let x = A \ b
  let eigenvalues = eig(A)
  det(A)
```

```bash
jmax run model.jmax
# → 5.0      (determinant)
```

## 3. Differentiate and optimize — exactly

JMax does both *symbolic* calculus and *automatic* differentiation, and feeds
them into solvers.

```bash
jmax eval "integrate(x^2, x)"           # → x^3/3   (symbolic)
jmax grad "x^2*y + sin(x)" 1.3 0.7      # reverse-mode AD gradient
jmax minimize "(1-x)^2 + 100*(y-x^2)^2" -1.2 1 --newton   # Rosenbrock → (1, 1)
```

## 4. Fit data and plot

Save this as `signal.jmax`. The comprehension generates one amplitude for every time sample.

```jmax
fn main():
  let xs = linspace(0.0, 10.0, 100)
  let ys = [sin(x) * exp(-0.1 * x) for x in xs]
  plot line xs, ys, title="damped sine", xlabel="t", ylabel="amplitude"
```

```bash
jmax plot signal.jmax     # writes plot_0.svg
```

Open `plot_0.svg` and check the title and both axis labels.
For the fit, save the following synthetic samples as `fit.csv`.
The first column is time and the second is the observed value. Use no header.

```csv
0,2
1,2.568050833375483
2,3.2974425414002564
3,4.23400003322535
4,5.43656365691809
```

Fit the exponential and check that `a` is close to 2 and `b` is close to 0.25.

```bash
jmax fit "a*exp(b*x)" fit.csv --p0 1,0   # Levenberg–Marquardt, AD Jacobian
```

## 5. Inspect an energy receipt

```sh
jmax heat --nx 700 --ny 700 --left 100 --right 0 --measure-energy
```

Check the label beside the joules. A valid hardware reading is marked `(measured)`. If the solve finishes too quickly or no supported counters are available, JMax keeps the `(est.)` value. See [Measuring energy](../reference/simulation.md#measuring-energy).

## Where to go next

- The full **[built-in function reference](../reference/builtins.md)**.
- The **[`jmax` command line](../reference/cli.md)** — every subcommand.
- The **[cookbook](../cookbook/index.md)** — task-oriented recipes.
- Runnable code in [`examples/`](https://github.com/openIE-dev/jmax/tree/main/examples).
