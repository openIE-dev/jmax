# Studio keyboard and offline recovery

Open [Studio](https://charlot-lang.dev/studio/) and press Tab then Enter to move to the editor. Hold Alt and Shift with a number key to select a pane.

| Key | Destination |
|---|---|
| 0 | Workspace settings |
| 1 | Project files, starting on New script |
| 2 | Source editor |
| 3 | Calculation output |
| 4 | Figures |
| 5 | Variables |

Use Ctrl or Command with Enter to calculate and with S to download the project. Dismiss suggestions, then use Escape followed by Tab to leave the editor. Use the arrow keys on a divider to resize a pane. **Explorer → Workspace settings** includes high contrast, four editor sizes, a local engine restart and offline access.

Select **Save offline** while connected. Wait for **Ready offline**, then revisit the Studio URL without a connection. This saves a checked bundle of application files and the Rust WebAssembly engine in that browser. Project autosave uses local storage separately. **Remove copy** deletes the application cache and leaves the project in place. Storage eviction or clearing browser data can lose work. Download backups. If files are missing, reconnect and save another copy.

## Repeat K05

Use a disposable checkout with Node, Playwright 1.65.2 and Chromium on an approved test machine. Run `node run.mjs` here. To test another build, set `BASE_URL` to the site origin over HTTPS or localhost. The script creates an isolated browser context and intentionally crashes its own test tab. It does not access an existing browser profile.

The test checks the browser accessibility tree, keyboard-only editing and a downloaded project. It measures contrast on Run, the editor and output, emulates forced colors and 2× page scale, and checks pane access at 1350 × 920, 640 × 400 and 320 × 568. It executes 7 × 6 offline, saves an unexecuted edit, crashes the renderer, recovers the active project and computes 7 × 9. It also runs an offline assistant study, restarts the engine, evicts a cached binary, repairs it and removes the saved copy.

Outputs include `access.json` and screenshots for the three viewports. This evidence covers automated Chromium behavior. Spoken feedback with real assistive technology, other browser engines, whole-device failures and a full accessibility audit remain independent checks.
