# City weather corridor

Open [corridor.jmnb](corridor.jmnb) in [Notebook](https://charlot-lang.dev/notebook/) and choose **Run fresh**. Choose **Report** to export the study. For a native replay with numerical checks, run `python3 check.py /path/to/jmax` using Python 3.10 or newer and the JMax 0.1.13 executable.

The study uses the [modeled marker load](../marker/README.md). The panel, path losses, schedule, crew and prices are hypothetical inputs. A 24 Wh reserve leaves 1.9 Wh headroom at the modeled load. A 10% higher load reduces the margin to −5.51 Wh. One hour of equivalent sun leaves a 103.02 Wh daily deficit on the 75 W panel at that higher load.

The baseline direct route fails its assumed fade allowance at two of eight sites. The alternate placement clears all eight. The depot and local spares scenarios cost $26,503 and $32,803 respectively over three years. The local option reaches the two-interval target only with trained staff already present. Neither estimate includes a larger panel for low-sun sites. Review the interpretation after changing the input cells.

This is a design comparison. It records no measured service or deployment approval. Use the [inspection and replacement checklist](../marker/installation.csv) and [simulated rollback study](../fleet/README.md) to plan validation.

The reference calculation independently totals line items in cents, works in mW and mWh, and computes the airtime fraction using integer counts. Both fresh and incremental runs must match all 24 numeric outputs within an absolute tolerance of 1e-9 and reproduce both vectors of eight link margins exactly.
