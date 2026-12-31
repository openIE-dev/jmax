# Preview 14 replay

Run `python3 -B equivalence.py PREVIOUS CANDIDATE` and `python3 -B accept.py CANDIDATE RESULTS` from a full checkout. Use the native rc.13 and rc.14 executables for your host. The latter driver uses the previous entry and protocol fixtures with an updated version expectation. The installer and release assets must pass the signature checks in the installation guide.

For the launcher replay, copy install.py, guard.py and ../release-rc13/entry_cases.json to a clean directory and run `python3 -B guard.py ARCHIVE` there. For the activation and rollback drivers use a build directory with the signed download files, a stable directory with the matching 0.1.33 archive and the current docs/src/install.md. The public download check takes the same inputs under build and stable, with the companion scripts in the working directory.

Use disposable checkouts for the individual documentation replays. Some use historical kernels, local reference environments or signed earlier packages. A successful example checks its recorded scope only. Review individual results, including skips and failures.
