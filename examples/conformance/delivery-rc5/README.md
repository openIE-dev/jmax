# Offline installer and recovery kit · 0.1.34-rc.5

Use Python 3.11 or newer on Linux x86-64 with glibc 2.39 or newer, or on Apple silicon macOS. The Mac executables have ad hoc signatures and lack notarization. If macOS blocks them, keep security settings intact and use the browser edition.

After checking the signed release checksums and extracting into a fresh directory, open the jmax-recovery folder. Run these commands from there.

* Install the preview with `python3 -B activate.py install`.
* Check the selected binary without executing it with `python3 -B activate.py status`.
* Run `"$HOME/.local/share/jmax-preview/jmax" --version`.
* Switch the preview slot back to 0.1.33 with `python3 -B activate.py rollback`. Repeat install to switch forward again.

Keep the extracted kit for offline recovery. The commands leave any installation in ~/.local/bin alone. To deactivate, remove only the jmax symlink in ~/.local/share/jmax-preview. The version directories remain available. The matrix lists the archive and executable digests, command changes and tool schemas. Compared with 0.1.33, the preview adds MCP permission options and rejects malformed numerical input and multiply linked input snapshots.

To reproduce both tar files in the public source tree, put the two stable tar.gz archives and both native preview tar archives in inputs/. Run `python3 -B examples/conformance/delivery-rc5/build.py inputs out`. The build checks all four input hashes before packaging each pair. To exercise installation and rollback in a disposable home, run `python3 -B examples/conformance/delivery-rc5/check.py out` on each native target.
