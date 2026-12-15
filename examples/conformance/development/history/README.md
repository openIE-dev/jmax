# Recover a shared notebook

Open [JMax Notebook](https://charlot-lang.dev/notebook/) and choose **History**. The **Marker reserve** example captures a disagreement over the expected power draw of a radio. The owner also changes the transmission time, while an editor revises the energy budget.

| Revision | Action | Reserve |
|---|---|---:|
| 1 | Start with 50 J and a 2 W load for 10 s | 30 J |
| 2 | Grant editor access | 30 J |
| 3 | Owner changes load to 3 W and duration to 12 s | 14 J |
| 4 | Accept 4 W from the editor and combine the 60 J budget with the owner's 12 s duration | 12 J |
| 5 | Revoke editor access | 12 J |
| 6 | Restore the initial sources and retain the revocation | 30 J |

## Open the signed example

Download [marker.jmh](marker.jmh). Enter the following latest revision fingerprint under **History**, then choose **Import history**. For your own study confirm the full fingerprint independently with the owner before importing. A matching fingerprint binds the file to that exact history. Anyone can start a separate project with the same title.

```text
2739f2ee1c1978776be56da15fbde37697b19943774fcd6d36920d859ef1b708
```

You are a reader of the example. Select revision **4**, open **Review source and provenance**, then choose **Verify fresh results**. The result for the last cell should be 12. Revision **6** returns 30. Replaying a revision leaves your working copy unchanged. **Load latest** replaces the working notebook and keeps the previous source under **Switch back**.

## Work with a collaborator

1. The owner opens a self-contained notebook and starts a named project under **History**. Save both the signed history and the offline engine. Keep an independent copy of the latest revision fingerprint and engine SHA-256.
2. The editor opens **History → Your public key and environment** and sends their public key to the owner. After confirming the key, the owner grants access under **Editor access** and shares the updated file and fingerprint.
3. The editor imports it, changes the notebook, reopens **History**, writes a change note and chooses **Save signed proposal**. Return the `.jmpatch` file to the owner. The owner can also edit the notebook and save signed revisions.
4. The owner saves any local edits before **Review proposal**. Compare the base, published and proposed versions of each conflict. Edits to distinct cells combine automatically. If concurrent changes involve reordered, inserted or deleted cells, choose between complete versions to avoid silently losing content. **Run and merge** checks the proposed results, evaluates the combined notebook and appends a signed revision. Review all sources before running.
5. To recover earlier work, the owner selects the revision, inspects the signed source and chooses **Restore as new revision**. Fresh replay must match the stored results. Newer history and permissions remain intact. Revoking a grant invalidates outstanding proposals from that grant. Regranting access requires a new proposal based on the new grant.

## Offline recovery

Save the engine while the project is open. From the project list **Recover archive** and **Recover engine** can also retrieve the locally saved files, including earlier environments. To recover after a site upgrade, use the matching saved engine with Node 22 or newer. Keep the trusted hash separately and verify the executable before running it. Files under a new runtime can be started as a separate project from the exported `.jmnb`. Preserve the original archive for its signatures.

For this example the pinned engine is [available here](https://charlot-lang.dev/notebook/replay-011b9fed7ce063b4b9d8.js). Save it as `jmax-replay.mjs`. The following commands use the example only.

```sh
echo '934e6f4551c4fe0060e9c9134ba0024b4bbc1457dfe4653a0bf077171008ec27  jmax-replay.mjs' | shasum -a 256 -c -
head_id=2739f2ee1c1978776be56da15fbde37697b19943774fcd6d36920d859ef1b708
node jmax-replay.mjs marker.jmh "$head_id" 4
node jmax-replay.mjs marker.jmh "$head_id" 4 --source > recovered.jmnb
node check.mjs
```

[check.mjs](check.mjs) uses the [lock file](lock.json) and Node's native crypto API to check the signature chain, permissions and parent references independently. It then uses the saved Rust WebAssembly runtime for all six result checks, verifies source recovery and rejects a changed conflict choice. The runtime includes its own loader. Replay uses no package installation or external calculation service. The result digest covers the per-cell values, variables and figures returned by the kernel, including its preview limits. It excludes transient timings, user interface state and external data. Keep data in the cells.

## Scope and limits

This is file exchange with one publishing owner. There is no shared server, simultaneous text editing or central identity directory. Signatures identify browser keys. Displayed times are owner or editor clock readings. A person with a history file can read every revision and run or copy sources. Revocation affects future publishing rights and cannot recall earlier copies. Do not share sensitive data. A stale local history cannot replace a newer saved copy. A new machine needs the latest trusted fingerprint to detect rollback.

A non-exportable private key is stored in this browser profile. Keep the profile to keep signing. Clearing site data or losing the profile can permanently end signing access for this project. History files and the offline engine let a reader recover sources and results, then start a new project with a new owner key. The UI requires secure browser storage, Web Crypto and a matching runtime. The limits are 128 history entries, 12 MB per archive, 500 cells, 1.5 million source characters and 30 seconds per fresh replay. Save a new project before reaching the history limit.

## Repeat the UI test

Copy [history.mjs](history.mjs) and [run.mjs](run.mjs) to a scratch directory on a test machine with Node 22+, Playwright 1.65.2 and Chromium. Run `node run.mjs` against the live site, or set `BASE_URL` to an HTTPS or localhost origin. The test opens three isolated profiles and a second owner tab at each viewport width. It checks conflict handling, invalid signatures, proposals signed without permission, revoked grants, competing writes, pinned history, offline recovery and source export. Each run creates new keys and timestamps. Compare outcomes across runs, and retain each signed history with its own fingerprint.
