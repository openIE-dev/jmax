# Corridor Marker and spare

**Physical qualification pending.** Use this study to plan a two-unit comparison. All 12 inspection readings are blank. All 11 installation and replacement checks are pending. A four-minute swap is a design target. There are no recorded swap times or reserve tests.

Open [marker.jmnb](./marker.jmnb) in [JMax Notebook](https://charlot-lang.dev/notebook/) and click **Run fresh**. Each table has its own CSV download. The native replay needs JMax 0.1.13 or later on your path and Python 3.10 or later. Use a new output directory to keep completed records separate from the blank templates.

```sh
jmax notebook marker.jmnb --json --fresh
python3 study.py --out review
```

The second command uses the saved reference and writes the source, raw cell results and three CSV files. With curl installed, add `--online` to recheck the [public archive](https://docs.thermoedge.ai/releases/thermoedge-hw-fabrication-pack.tar.gz) and submit the model parameters in [reference.json](./reference.json) to the ThermoEdge CAD service. With a previously downloaded archive, use `--archive PATH` for a local geometry check. Run `python3 test_study.py PATH` to exercise four rejection cases.

## What the outputs mean

- [Inspection form](./inspection.csv) compares a digital sign-back housing with a primary and a spare. The archive and STL hashes, triangle count and bounds identify the release. All nominal profiles come from the measured mesh. A matching number cannot certify physical fit.
- [Planning bill of materials](./bom.csv) counts eight modeled assemblies for each unit. The housing is the released design. The other assemblies are model entries. Procurement part numbers, fasteners, storage capacity, sealing and the installation procedure still need owner approval.
- [Installation checklist](./installation.csv) covers the primary and spare, the approved fixture, replacement, recovery and evidence recording. Preserve the original [qualification record](https://wiki.thermoedge.ai/qualification/) for each attempt.
- A 0.35 W base allowance plus 5.5 W compute, 0.085 W weather and 0.240 W radar gives 6.175 W, consistent with the CAD service's 6.18 W display. The 148.2 Wh result assumes one continuously active unit for 24 hours and one cold spare. It excludes energy production and storage losses. No autonomy conclusion follows.

The calculation uses the default marker configuration at 25 °C. The [saved reference](./reference.json) includes the model receipt and assembly list. If the release changes, inspect the new geometry and model before replacing any reference values.
