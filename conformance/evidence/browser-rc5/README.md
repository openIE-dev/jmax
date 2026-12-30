# Temporary workspaces and offline workflow replay

[Temporary Studio](https://charlot-lang.dev/temporary/studio/) · [Temporary Notebook](https://charlot-lang.dev/temporary/notebook/) · [Playground](https://charlot-lang.dev/playground/) · [Signed checksums](SHA256SUMS) · [Signature](SHA256SUMS.sig)

## Browser checks

The [selected test results](browser.log) cover temporary project storage, reload, independent tabs, explicit export, cancellation and recovery at 390 and 1350 CSS pixels in Chromium. The [workspace tests](temporary.mjs) and [module checks](budget.mjs) are snapshots from the site test suite. The module checks run under Node with the distributed WebAssembly bytes.

In temporary mode the project stays in that document's memory. Reloading clears it. Downloaded copies remain on disk. Other same-origin code, browser history, extensions and operating-system storage fall outside this guarantee. Keep secrets out of examples. Use a separate profile for a stronger boundary.

The [memory guard](budget-v1.js) caps each current kernel instance at 4096 WebAssembly pages (256 MiB) and checks report length before parsing. The 48 Mi-character report limit accommodates the million-sample chart. It cannot bound JavaScript heap use, simultaneous tabs or memory already used to construct a result. A changed module layout needs review. The hosted kernel and the CPU preview have different version histories.

## Reproduce the CPU run

Use Linux x86-64 with Docker, a local Lean 4.36.0 toolchain and the six files listed in [inputs.sha256](inputs.sha256). From the public repository root, prepare an empty directory while connected.

```sh
set -eu
mkdir -p inputs
base=https://github.com/openIE-dev/jmax/releases/download
for tag in v0.1.33 notebook-0.1.34-rc.5 pkg-v0.2.0 sdk-v0.1.0 qualification-0.1.34-rc.5 projects-0.1.34-rc.5
do
  case "$tag" in
    v0*) file=jmax-0.1.33-x86_64-unknown-linux-gnu.tar.gz ;;
    notebook*) file=jmax-0.1.34-rc.5-x86_64-unknown-linux-gnu.tar ;;
    pkg*) file=jmax-pkg-0.2.0-linux-x86_64.tar.gz ;;
    sdk*) file=jmax-sdk-0.1.0-linux-x86_64.tar.gz ;;
    qualification*) file=jmax-study-kit-0.1.34-rc.5-linux-x86_64.tar ;;
    projects*) file=projects.zip ;;
  esac
  curl -fLsS "$base/$tag/$file" -o "inputs/$file"
done
docker pull python@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
```

Run `bash examples/conformance/browser-rc5/replay.sh inputs`. Set `LEAN_ROOT` to the directory containing `bin/lean` if using a custom installation. The unprivileged container checks the hashes, has no network, uses a read-only root and has up to 2 CPUs, 2 GiB RAM and 128 processes. It writes only to temporary storage.

The [Linux log](linux.log) includes upgrade and rollback, 141 manual commands, a CLI reference comparison, the study kit, permissions, project replay, example outputs and limit checks. The controls exercise the study materials without participants. Full tutorial coverage, commercial references, other platform and accessibility checks, and independent reproduction of the entire release remain open. This evidence adds no acceptance credit.
