# Hello, JMax

The smallest useful program: solve a linear system, look at the matrix's
spectrum, and return its determinant.

```jmax
fn main() -> float:
  let A = [[2.0, 1.0], [1.0, 3.0]]
  let b = [5.0, 10.0]
  let x = A \ b            # solve A x = b  → [1, 3]
  let eigenvalues = eig(A) # symmetric eigenvalues
  det(A)                   # the program's result → 5.0
```

Save the code as `hello.jmax`. In the same directory run the following command.

```bash
jmax run hello.jmax
# → 5.0
```

You can also evaluate the determinant directly.

```bash
jmax eval "det([[2,1],[1,3]])"   # → 5
```

For an interactive session, open the REPL. Enter `det([[2,1],[1,3]])` and send an end-of-file character to finish.

```bash
jmax
```

No imports, no project scaffold, no numerics package to install — `A \ b` and
`eig` and `det` are part of the language.

**Prefer not to install?** The same program runs in your browser at
[play.charlot-lang.dev](https://play.charlot-lang.dev).

For the full walkthrough — calculus, optimization, fitting, and plotting — see
[the tutorial](./tutorial/index.md). The complete example sources are in
[`examples/`](https://github.com/openIE-dev/jmax/tree/main/examples).
