# Rebuild a remote marker design

Use a blank JMax notebook. This is a synthetic engineering exercise. Start a timer when you first read this page. Record tool version, machine, elapsed minutes, help used and any failed steps. Do not open the reference notebook or the checker until you have frozen your submission.

A remote sensor sends one 192-byte report every 60 seconds. A lab waveform represents a one-second sample from its receiver front end. Take 256 equally spaced voltage samples at 256 Hz, starting at zero, with no duplicate endpoint. The instantaneous voltage is

    0.4 sin(2π · 17 t) + 0.2 cos(2π · 41 t)

The test load is a pure 50 Ω resistor. Use the unnormalized FFT to recover the two positive-frequency peak amplitudes in volts. Estimate mean load power in milliwatts from the time samples. Check against the spectral estimate. Keep this test load separate from the terminal supply.

Assume 5% of reporting windows are blocked for the entire minute. In an open window each attempt succeeds independently with probability 0.8. The device does not know which windows are blocked. Every attempt costs 0.1 J including reception of a reliable immediate acknowledgement when delivered. Stop after the first success. Budget 0.04 J of fixed electronics energy per window. Each attempt fits within the deadline. Ignore all other loads.

Compare one attempt with up to three attempts. Count all offered reports. Compute both delivery probabilities, expected attempts under the retry policy, expected supply energy per offered report for both policies and long-run joules per on-time delivery for both policies. Include energy spent on complete failures. Compute the long-run delivered payload bits per joule with retries.

Save one code cell as the last cell in a .jmnb file. Return a numeric vector in this order.

1. Peak amplitude at 17 Hz, then at 41 Hz
2. Mean load power, in mW
3. Delivery probability with one attempt, then up to three
4. Expected number of attempts with retries
5. Supply joules per offer, one attempt then retries
6. Supply joules per timely delivery, one attempt then retries
7. Delivered payload bits per supply joule with retries

Freeze the notebook. Have the observer compare it with the independent reference. Record any discrepancies before fixing them. Explain which design you would use if 93% delivery is required, whether either can reach 99%, and how a failed acknowledgement would change the model. Distinguish load power from energy drawn from the supply.
