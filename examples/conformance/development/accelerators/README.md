# Packet delivery across CPU, Metal, WebGPU and CUDA

[Run the browser lab](https://openie-dev.github.io/jmax/reference/accelerators.html) with a bundled seed or a local JSON file. The lab runs in a worker and keeps the training data on your device. Select CPU to use WebAssembly. Download a report and inspect `execution` to see the backend, adapter, precision and batch count. The browser build is separate from the stable CLI.

## Recheck the published results

From this directory in a checkout of the public repository, use Python 3.10 or later. This check needs neither an accelerator nor additional packages.

```sh
python3 check.py ../../../../conformance/evidence/accelerators-0.1.0/{cpu,metal,cuda,browser}.json
```

Use the [independent Autograd generator](../neural/) to reproduce the inputs and expected results. Each seed has 128 training, 48 validation and 64 test examples. The model uses signal margin, energy reserve and load to predict message delivery. It scores seven candidate temperatures on the validation split alone. The live checks flip the test labels and require unchanged training losses, weights, choice of temperature and validation scores, with a changed test Brier score.

Every backend must reproduce 300 reference values and 21 numerical derivatives per seed. Absolute tolerances for the reference are 1e-9 for CPU including WebAssembly and 1e-5 for GPU. Central differences allow 1e-8 and 1e-5 respectively. Accuracy and the chosen temperature must match exactly. GPU kernels emit per-row f32 logits and gradients. The shared Rust trainer reduces them in input order using f64. The checks include 33 training passes for 32 updates plus validation and test.

The boundary study uses 65,536 balanced training rows and checks zero weights, loss of log(2) and probabilities of 0.5. Separate cases exceed 65,536 rows per split, 256 parameters, 4,194,304 batch output values, 100 million training work units or 8 MiB of input. Work equals training rows times parameter count times (epochs + 1). Each batch output value occupies four bytes on the device. The 16 MiB output bound excludes input, staging copies, host memory and runtime overhead.

## Repeat with hardware

Use a separate working directory for each experiment. The browser check uses Python Playwright 1.60.0 and Google Chrome on an Apple GPU. It requires a hardware adapter and exercises download, custom input, errors, cancellation, explicit device selection and automatic fallback with WebGPU disabled.

```sh
python3 browser.py https://openie-dev.github.io/jmax/reference/accelerators.html
```

For a local lab, supply a directory named `site` containing `accelerators.html` and `compute/` and omit the URL. The test writes results and screenshots to `results/`. The hardware run recorded here used the local copy whose bytes are listed in the manifest.

For native runs, the following commands require the corresponding experimental builds identified by SHA-256 in the saved reports. The CPU-only build rejects explicit GPU and CUDA requests. The Metal build uses the native GPU backend. The CUDA-only build targets SM 110 and tests the CPU fallback by hiding the device from a fresh process. Each accelerated build also runs its own CPU control.

```sh
python3 native.py /path/to/cpu/jmax cpu cpu.json
python3 native.py /path/to/metal/jmax metal metal.json
python3 native.py /path/to/cuda/jmax cuda cuda.json
```

The [saved reports](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/accelerators-0.1.0) establish agreement for two synthetic datasets on the listed devices. No satellite operator data, field measurements or comparative speed claims are involved.
