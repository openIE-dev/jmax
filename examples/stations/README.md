# Station telemetry

[Analyze station telemetry in Studio](https://charlot-lang.dev/studio/?example=telemetry). Compare eight simulated readings across a leap day, including missing values and repeated dates. Use **Inspect variable** to follow each step. The column `mw` holds milliwatts. Station identifiers such as `001` stay text.

| Variable | What to check |
|---|---|
| `joined` | The left join keeps all eight samples. Station 003 has no label. |
| `elapsed` | February 29 is one day after February 28. March 1 is two days after it. |
| `windows` | Station 001 visits samples 3, 4, 1 and 6 in that order. The trailing means are 4, 4, 8 and 9 mW. The missing reading occupies a position in the window. |
| `marked` | The calendar flags both February 29 readings. Only mid-band rows get code 8. These joins use typed date and ordered factor keys. |
| `summary` | Station 001 averages 22/3 mW in the mid band. Its only low reading is missing. The unused high band remains visible for every station. |

To rebuild the last step interactively, inspect **joined**, choose **Pivot table**, and check the generated expression before selecting **Apply**.

```text
pivot(joined, "station", "band", "mw", "mean")
```

Download JSON to retain the types, declared levels and missing values. CSV carries the displayed columns as data and leaves missing fields empty. Importing CSV requires you to specify the date and category types again. The comparison covers calendar days, fixed row windows and ordered categories. Time zones, elapsed-time windows and preservation of type metadata across file formats remain outside this test.

## Repeat the comparison

Use JMax 0.1.21 and Python 3.11 or newer. The verifier uses the standard library. Run these commands in this folder.

```sh
jmax run stations.jm
python3 verify_stations.py "$(command -v jmax)" --save stations.json
```

The script embeds the two CSV files so Studio and native sessions receive the same input. The verifier checks that the embedded data matches those files. It runs regular and fresh notebook sessions, compares each of the five tables with the captured R output and exercises twelve invalid inputs. It checks ordering, labels and missing positions exactly, with absolute and relative tolerances of 1e-12 on numeric values.

To regenerate the independent reference with R 4.5.2, run the following commands. Other versions can change the version banner or formatting.

```sh
Rscript --vanilla reference.R > measured.txt
diff -u reference.txt measured.txt
```
