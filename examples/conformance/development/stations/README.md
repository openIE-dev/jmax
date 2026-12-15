# Station telemetry and R

This historical comparison records the starting point for E02 in JMax 0.1.20. See the [complete 0.1.21 station study](../../../stations/) for the current example. The eight illustrative readings use three zero-padded station identifiers. They include one missing measurement, one unmatched station, a leap day and a duplicate timestamp. The station lookup also has an unused row. The factor order is mid, low, high. High has no readings.

Run these commands from this folder with R 4.5.2, Python 3.11+ and JMax 0.1.20.

```sh
Rscript --vanilla reference.R > rerun.txt
diff -u reference.txt rerun.txt
python3 probe.py "$(command -v jmax)"
```

The [native run](join.log) compared all six columns of a left join with [base R](reference.txt). It checked row order, numeric values, three-character identifiers, null positions, null counts and JMax column kinds. Dates and band names were text in JMax. The comparison covered their displayed values only.

The remaining acceptance checks at that time were as follows.

- Preserve the declared order and unused level of the factor through a join and a pivot.
- Parse and validate calendar dates. Verify offsets across February 29 and reject impossible dates.
- Partition by station and sort by date, breaking ties by sample number. A trailing window includes at most two rows and ignores missing power. The first sample of a station must never include the last reading of another station.
- Pivot the mean power by station and band. Preserve missing cells for absent combinations and for groups with no observed power. Confirm station 001 has mean 22/3 for mid and a missing low value. Keep the entirely missing high column.

Only R produced the window and pivot results in this historical run. The 0.1.20 probe earns no E02 credit.
