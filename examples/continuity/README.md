# Paired service continuity in JMax

Open [paired.jmnb](paired.jmnb) in JMax Notebook or run the following.

```sh
jmax notebook paired.jmnb --fresh --json
python3 study.py tasks.csv > site.jmnb
jmax notebook site.jmnb --fresh --json
python3 check.py "$(command -v jmax)"
```

The example is synthetic. Build a headerless CSV from the schedule in chronological order. Include one row for every due task, including outages. Each row has three binary values.

1. The baseline delivered a verified result by the deadline.
2. The managed path delivered a verified result by the same deadline.
3. Both observations were available and comparable, including confirmed failures.

A missing task is `0,0,0`. A verified recovery against a confirmed baseline failure is `0,1,1`. If only the managed outcome is known and successful, enter `0,1,0`. The importer accepts 1 through 8,640 rows, corresponding to 30 days at five-minute intervals. It does not infer omissions or check signatures. Reconcile the source ledger first.

The first two results are verified on-time fractions of all scheduled jobs. The next three count comparable observations, improvements and regressions. The final two bound the net gain, giving each unresolved comparison a possible contribution from −1 to +1. The bounds are conservative when one side is known. Shared infrastructure or correlated outages can bias comparisons. Statistical inference needs a separate analysis at the incident level.

On 29 December 2026, JMax 0.1.33, Julia 1.13.5 and GNU Octave 11.3.0 on Apple silicon agreed within 1e-12 absolute error for all seven outputs in each of eight fixtures, including complete uncertainty, all wins, all losses and 8,640 tasks. The long synthetic case had 8,406 pairs, 740 wins and 238 losses. Its gain was bounded between 3.10 and 8.52 percentage points. The .m file is written for MATLAB and Octave. Only Octave executed that reference in this run.
