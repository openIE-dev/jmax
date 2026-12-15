# Replay a calibrated I/Q capture

Download [two-tone.jsonl](./two-tone.jsonl). In [Studio](https://charlot-lang.dev/studio/) choose **I/Q monitor → Open capture** and select the file. On a phone, open Files first. Replay the capture and move the slider across frame 10 to frame 13. The sequence jumps by three, so two missing frames account for 512 missing complex samples.

At 4096 complex samples per second the 256 bins are 16 Hz apart. Look for −128 Hz near −6.02 dB and +432 Hz near −21.94 dB relative to 1 V. Try setting the skew to zero to see an image tone appear. Restore 10° and apply before exporting the CSV. Save capture preserves the counts and calibration. Plot in editor creates an editable spectrum snapshot.

Regenerate with `python3 simulate.py > two-tone.jsonl`. For a serial test fixture, `python3 simulate.py --stream` writes paced integer counts to standard output. It opens no ports. Forward this output through your serial bridge at 921600 baud. Select Serial receiver in Studio, set the same baud rate and start the receiver before starting your source. Apply offsets 4 and −3 counts, gains 0.02 and 0.012 V/count and skew 10°. Integer conversion adds quantization error. Use the file for the floating-point reference.

The [format and measurement notes](https://openie-dev.github.io/jmax/reference/parity.html#stream-complex-samples) explain display timing and capture limits. The supplied data is synthetic.

## Repeat the browser check

In a temporary copy of this folder with Python 3 and Node installed, run the following commands. The check visits the public Studio and loads both files locally at 390 and 1350 pixels. It compares the two exported tone levels with direct sums on the calibrated, windowed samples. The finite window causes small differences from nominal tone levels.

```sh
npm install --no-save playwright@1.65.2
npx playwright install chromium
python3 simulate.py --stream > serial.jsonl
node check.mjs
```
