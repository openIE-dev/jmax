# Check whether a failed assertion stops the calculation

The [negative input](ratio.jm) violates the function precondition. The [positive input](valid.jm) passes. Run each file separately.

```sh
jmax run ratio.jm
jmax run valid.jm
```

A correct run rejects the first file, returns a nonzero process status and displays no numeric result. The second prints 4. In [Studio](https://charlot-lang.dev/studio/), open each script in turn. Check for the error on the first run and a fresh result on the next.

The [Linux 0.1.31 recording](linux-0.1.31.txt) contains the executable digest and both outputs. The [earlier browser recording](studio-before.txt) contains the exact inputs and results for kernel `16bedb063f4ffaf7d9dd9c62af45b773431a7d773fc3b481cc185d9f0d8f4fc6`. Both returned −4 for the negative case. The browser also rejected top-level assertions at parse time. Code that used function assertions for validation needs an independent check of its inputs and prior results.

## Corrected execution

The [recorded checks](observed.txt) cover Studio and the Linux executable built from the listed Rust revision. Existing 0.1.31 installers do not contain this change. The failed check reports the function, line, column and message. It stops a script even if the caller discards the return value. The next valid script runs normally. These diagnostics give the assertion site. A complete stack trace and recovery through a user-defined handler remain pending.

For the [live Studio check](studio.mjs), install Playwright 1.65.2 and its Chromium browser, then run `node studio.mjs` in this directory. The test uploads both files in a fresh session at phone and desktop widths.

To replay the tested browser kernel, work in this directory, download the pair below and verify the SHA-256 digests before running `node assertions.mjs`.

```sh
curl -fsSLo kernel.mjs https://charlot-lang.dev/wasm/jmax_wasm.c919ea7c3333.js
curl -fsSLo jmax_wasm_bg.wasm https://charlot-lang.dev/wasm/jmax_wasm_bg.4ada01817a63.wasm
shasum -a 256 kernel.mjs jmax_wasm_bg.wasm
```

```text
c919ea7c3333e62145584658b831b75f7eb1a536c8cce6740109008a354a534d  kernel.mjs
4ada01817a6390d5b4b5cc22192df879d99caba259e038e24ffb5d0a71bbd9a6  jmax_wasm_bg.wasm
```
