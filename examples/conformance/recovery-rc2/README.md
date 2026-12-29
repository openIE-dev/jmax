# Replay the historical correctness incidents

[Evidence and decisions](../../../conformance/evidence/recovery-rc2/README.md) · [Live Studio](https://charlot-lang.dev/studio/)

Use a trusted JMax executable. The native driver installs it in a new temporary directory with an empty home and runs 14 checks. It exercises both script execution and notebook execution for the original assertion, assignment and four loop fixtures. The exported notebook API also checks clamping, rank, singular values and the pseudoinverse for a proportional 2 by 3 matrix at scales 1 and 1e−100.

```sh
python3 -B regress.py "$JMAX" > native.json
python3 -B regress.py --inputs > inputs.json
node replay.mjs > browser.json
python3 -B regress.py --browser browser.json
```

The browser run needs Node, Playwright with Chromium and a connection to charlot-lang.dev. It loads the named production WebAssembly artifact and checks its digest. The comparison uses relative tolerance 1e−12 and no absolute floor so that an all-zero result cannot pass at small scales. A failed assertion must terminate without publishing a numeric result. A subsequent well-formed calculation must succeed.

## Recover a saved installation

In Studio, open settings with Alt+Shift+0 and select **Save offline**. This stores the public application and a verified recovery copy. Projects remain separate. When a saved asset is missing or damaged, reopening Studio offline loads the recovery copy. Reconnect, open settings and save again to repair the primary. **Remove copy** deletes the two saved application copies and keeps the local project. Export important projects separately. Clearing all browser storage removes both copies.

The automated browser exercise ran in new disposable profiles on the candidate and the production site. It removed a cached module, reloaded offline, verified the recovery label, retained source and answer 63, restored online, repeated with deliberately invalid module bytes, repaired, and verified the primary offline again. It also checked a renderer crash, restart and removal. The fallback uses the previous production Studio shell with the same tested rc.2 numerical kernel. It never downgrades the math engine.
