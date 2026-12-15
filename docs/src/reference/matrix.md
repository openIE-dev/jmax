# Solve and inspect a sparse network

A five-node conductance network needs five node voltages. Build its sparse matrix from individual contributions, solve for voltage and check whether the calculated currents reproduce the input. The [study files](https://github.com/openIE-dev/jmax/tree/main/examples/matrix) run as JMax 0.1.17 scripts and in the browser.

## Inspect the calculation

In [Studio](https://charlot-lang.dev/studio/), choose **Files → Sparse grid**. On a phone, open **Figures → Data**. The variable picker shows each stage.

| Choose | What to check |
|---|---|
| grid | Two contributions to row 0, column 0 add to 4 S. Fourteen entries become thirteen stored positions. The diagonal is positive and neighboring nodes have negative entries. |
| factors | Inspect L, U and the permutation. The 1-norm condition number is approximately 3.47619. |
| limited | The first solve stops after one iteration. Its residual exceeds the threshold. |
| solved | Jacobi-preconditioned conjugate gradients converge in four iterations. The threshold is approximately 2.45 × 10⁻¹⁰ A. |
| volts | The five voltages are approximately 0.29524, 0.18095, 0.60952, 0.25714 and 0.41905 V. |
| recovered | Multiplying by the conductance matrix recovers 1, 0, 2, 0 and 1 A within rounding error. |

The download arrow exports all entries of the selected table, including rows beyond the current page. **JSON** preserves the entire record, including factors, solver status or warnings. Colors show sign and magnitude. The table retains individual coordinates where points overlap in the plot.

## Build a matrix

```text
let a = sparse([0,0,1,1], [0,1,0,1], [4.0,1.0,1.0,3.0], 2, 2)
let rhs = [9.0,5.0]
let result = krylov(a,rhs,"cg","jacobi",1e-10,0.0,25)
let check = spmv(a,result.x)
result
```

Use **zero-based** row and column indices. The final arguments are row count and column count. Coordinate arrays must have equal lengths. Duplicate positions add. A CSR record exposes `rows`, `cols`, `nnz`, `indptr`, `indices` and `values`. The offsets in `indptr` delimit each row in the last two arrays. Use `spmv(a,x)` for rectangular matrices as well as square ones.

## Choose a solve

| Function | Contract |
|---|---|
| `splu(a)` | Pivoted LU. Inspect `lower`, `upper` and `permutation`. Original row i moves to row permutation[i] of the product LU. |
| `spsolve(a,b,"lu")` | Direct solve with partial pivoting. |
| `spsolve(a,b,"ldlt")` | Symmetric positive definite system. Factorization rejects nonpositive pivots. |
| `krylov(a,b,method,preconditioner,rtol,atol,max_iters)` | Iterative solve from zero. Select `"cg"` for symmetric positive definite matrices or `"bicgstab"` and `"gmres"` for general systems. GMRES restarts after at most 30 steps. |

Choose `"identity"`, `"jacobi"` or `"ilu0"`. Jacobi requires a usable inverse diagonal. Incomplete LU requires a diagonal and is restricted to the two general solvers. Conjugate gradients require a symmetric positive definite matrix. For systems larger than 512 rows, the caller must establish positive definiteness. A nonpositive curvature encountered during iteration stops the solve.

Always check `converged` before using `x`. The report recomputes the Euclidean norm of b − Ax and compares it with `atol + rtol × norm(b)`. Direct solves use a relative target of 1e-10. With zero right-hand side the relative field reports the absolute residual. An iteration limit or excess residual returns the candidate and a reason. Invalid input, factorization failures and numerical breakdowns produce errors.

## Read the warning

Choose **Matrix factors** and inspect `diagnostic`. Its diagonal entries differ by a factor of 10¹². A small residual can coexist with a large solution error. For direct solves the condition check uses the matrix 1-norm and inverse columns obtained by solving for unit vectors. Through 128 rows it checks every column. For 129–512 rows it uses 16 columns and reports a lower bound. The iterative path checks the ratio of largest to smallest absolute row sums. Both paths warn at 10¹⁰. Neither a lower bound nor a missing warning establishes numerical stability.

## Dense factors and limits

`qr(a)` returns full-height R and `qr_q(a)` returns square Q. Factor signs can differ between implementations. Compare QR with A and QᵀQ with the identity. `chol(a)` and `cholesky(a)` return the lower factor of an exactly symmetric, positive definite input. `cond(a)` returns the 2-norm condition number and rejects a numerically singular matrix.

Script matrices accept finite real values. Sparse dimensions are limited to 16,384 and coordinate inputs to 131,072 entries. Direct factorization is limited to 512 rows. Iterative calls accept 1–100,000 steps subject to a work bound. Dense factors require rows × columns × min(rows, columns) ≤ 100 million. Full Q is limited to 1,024 rows. Use smaller inputs if browser memory or time limits apply.
