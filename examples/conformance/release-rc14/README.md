# Preview 14 replay

Run `python3 -B equivalence.py PREVIOUS CANDIDATE` and `python3 -B accept.py CANDIDATE RESULTS` from a full checkout. Use the native rc.13 and rc.14 executables for your host. The latter driver uses the previous entry and protocol fixtures with an updated version expectation. The installer and release assets must pass the signature checks in the installation guide.

For the launcher replay, copy install.py, guard.py and ../release-rc13/entry_cases.json to a clean directory and run `python3 -B guard.py ARCHIVE` there. For the activation and rollback drivers use a build directory with the signed download files, a stable directory with the matching 0.1.33 archive and the current docs/src/install.md. The public download check takes the same inputs under build and stable, with the companion scripts in the working directory.

Use disposable checkouts for the individual documentation replays. Some use historical kernels, local reference environments or signed earlier packages. A successful example checks its recorded scope only. Review individual results, including skips and failures.

## Optional Linux placement

For repeated interactive jobs, place placement.py beside the verified install.py from preview 14. Run `python3 -I placement.py --stream -- session --json`. The launcher samples four 250 ms intervals and pins the process to the eligible CPU with the lowest worst combined sibling load. It preserves a single CPU assignment without waiting. It then runs the signed installer’s isolated entry point with the selected arguments. Use the ordinary installer for one-shot calculations to avoid the one-second sampling cost.

For timing measurements, run the existing browser-rc13/interactive.py with the two executables and the performance directory. Use CPU 9, CPU 8 and the output of placement.py with no arguments as JMAX_BENCH_CPU. For comparison with the older placement policy run the earlier browser-rc13/placement.py in a separate output directory. The tail.py driver requires the performance directory in its working directory. Keep each JSON report, including misses.
