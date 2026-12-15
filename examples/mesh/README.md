# Mesh convergence on a one-metre domain

Open [convergence.jmnb](convergence.jmnb) in [JMax Notebook](https://charlot-lang.dev/notebook/). Choose **Run fresh**. Every code cell solves a separate grid. Each plot shows a field with its two boundary values. The result underneath gives interval count, grid-weighted L² error and midpoint value.

Open [shared.jmnb](shared.jmnb) to compare grids in one workspace. Each group ends with four errors followed by three measured orders. This version uses the captured-loop fix in JMax 0.1.14. Earlier engines can exhaust their iteration budget in the third solve.

| Field | Equation and endpoints on 0 ≤ x ≤ 1 | Exact solution | Error at 32 intervals |
| --- | --- | --- | --- |
| Temperature | −2T″ = 20π² sin(πx), T(0) = T(1) = 20 °C | 20 + 10 sin(πx) | 0.0056822 |
| Transverse electric field | −E″ − 4E = (π² − 4) sin(πx), E(0) = E(1) = 0 V/m | sin(πx) | 0.00095596 |
| Axial speed | −0.01u″ = 0.12x(1 − x), u(0) = u(1) = 0 m/s | x − 2x³ + x⁴ | 0.00017830 |

Each study uses a three-point centered difference, 4 through 32 intervals, and a dense linear solve. Grid spacing h is the reciprocal of interval count. Compute the error as the square root of h times the sum of squared differences from the exact field. Each order is log₂ of the ratio between successive errors. An order close to two corresponds to a fourfold drop in error.

The workloads are manufactured one-dimensional steady conduction, a driven time-harmonic wave with perfect conducting end faces, and viscous fully developed channel flow. They exclude time integration, radiation boundaries, complex materials, turbulence, three-dimensional geometry and validation with instruments.

## Reproduce or change the cases

With Python 3.10 or newer, use the two commands below in this directory. The first regenerates both notebooks from the inspectable coefficients in [generate.py](generate.py). Back up any edits to the notebook files before regenerating them. Python generates source and checks outputs. JMax assembles the load vectors, solves the linear systems, plots the fields and computes the errors.

```sh
python3 generate.py
python3 check.py /path/to/jmax
```

The verifier compares every field sample with the plotted data and the exact solution, recomputes the equation residual at each interior node and requires both endpoint values. It rejects a deliberately altered endpoint. Each grid must improve on its predecessor with order between 1.9 and 2.2. The independent and shared notebooks must agree in fresh and incremental execution.
