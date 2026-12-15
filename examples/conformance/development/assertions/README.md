# Check whether a failed assertion stops the calculation

The [negative input](ratio.jm) violates the function precondition. The [positive input](valid.jm) passes. Run each file separately.

```sh
jmax run ratio.jm
jmax run valid.jm
```

A correct run rejects the first file, returns a nonzero process status and displays no numeric result. The second prints 4. In [Studio](https://charlot-lang.dev/studio/), open each script in turn. Check for the error on the first run and a fresh result on the next.

The [Linux 0.1.31 recording](linux-0.1.31.txt) contains the executable digest and both outputs. The [earlier browser recording](studio-before.txt) contains the exact inputs and results for kernel `16bedb063f4ffaf7d9dd9c62af45b773431a7d773fc3b481cc185d9f0d8f4fc6`. Both returned −4 for the negative case. The browser also rejected top-level assertions at parse time. Code that used function assertions for validation needs an independent check of its inputs and prior results.
