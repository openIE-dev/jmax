# Matrix study

Run with JMax 0.1.17. In [Studio](https://charlot-lang.dev/studio/) select **Sparse grid** or **Matrix factors** under Files. Open the Data tab in Figures and choose a variable. Inspect individual entries, export the table as CSV, or save the full record as JSON. [Read the guide](https://openie-dev.github.io/jmax/reference/matrix.html) for algorithm choices and limits.

From the repository root, run the same two scripts and check the release against the pinned reference.

```sh
jmax run examples/matrix/grid.jm
jmax run examples/matrix/factors.jm
python3 examples/matrix/verify.py "$(command -v jmax)" --save results.json
```

On Windows, pass the full path to jmax.exe with Python 3.11 or later. No third-party Python packages are needed. The verifier runs 14 cases through fresh and normal notebook execution, checks the script commands and rejects 12 invalid expressions. It compares solutions and condition numbers with Julia, checks orthogonality, reconstructs the original matrices and recomputes residuals. The numeric comparison uses a tolerance of 1e-11 times the larger of one and the reference magnitude. The two Krylov convergence checks use the actual stopping thresholds.

To regenerate reference.csv with Julia 1.11.9, run `julia --startup-file=no examples/matrix/reference.jl` and compare the numbers with the checked-in file. The reference uses Julia's standard LinearAlgebra and SparseArrays libraries. The conductance network and all values are synthetic.
