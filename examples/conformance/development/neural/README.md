# Neural receiver controls

G05 remains open. These synthetic binary classifiers provide independent floating-point reference results for a future JMax CPU and GPU comparison. The binary target represents successful delivery. The input features model signal margin, supply reserve and channel load.

Recreate the four JSON files with Python 3.12, NumPy 2.2.4 and Autograd 1.8.0. Work in a separate directory because the script writes the input and reference files.

```sh
OPENBLAS_NUM_THREADS=1 python reference.py
```

For each of seeds 719 and 20261215, the generator supplies explicit weights and three disjoint data partitions. Each hidden neuron consumes three weights and a bias. The last five parameters are the four output weights and the output bias. The hidden layer uses tanh. The objective is mean binary cross-entropy on the logits.

1. On the 128 training examples, differentiate every initial weight and bias. Compare with central differences at step 1e−5. Run 32 full-batch gradient updates with learning rate 0.6. Record every loss, the final weights and gradients.
2. Evaluate seven temperatures on the 48 validation examples. Choose the first minimum of validation negative log likelihood. Leave the test labels out of this selection.
3. Evaluate the 64 held-out examples at temperature 1 and at the selected temperature. Record probabilities, negative log likelihood, Brier score, accuracy and expected calibration error. The ten equal-width reliability bins contain count, sum of predicted probabilities and observed positives. Assign the right endpoint 1 to the last bin.
4. Compare CPU and accelerated computations against these results and against each other. Identify the physical adapter and execution backend. CPU fallback cannot demonstrate acceleration. Check failure handling and split isolation separately.
