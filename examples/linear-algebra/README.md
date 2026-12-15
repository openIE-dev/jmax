# Check a linear solve

Run the script in [Studio](https://charlot-lang.dev/studio/) or from the repository root with JMax 0.1.16.

```sh
jmax run examples/linear-algebra/solve.jm
```

The four values are the determinant (11), the two entries of the solution (1/11 and 7/11), and the squared residual for the two equations (zero to floating-point precision). Each quantity is part of the final result so the graph evaluates it.

## Inspect factors with the native evaluator

```sh
jmax eval 'cholesky([[4.0,1.0],[1.0,3.0]])'
jmax eval 'qr([[4.0,1.0],[1.0,3.0]])'
```

Cholesky returns the lower factor with rows `[2, 0]` and `[0.5, sqrt(2.75)]`. QR returns the upper factor R. The 0.1.16 script evaluator and the browser kernel tested here reject both functions when their values are requested. See the [reference](https://openie-dev.github.io/jmax/reference/builtins.html#linear-algebra).
