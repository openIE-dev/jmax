# Solar station, from diagram to script

Open [Studio](https://charlot-lang.dev/studio/) → **Block model** → **New…** → **Solar station · Project**. Or choose **Open** and load the [project](station.jmdp) or [model script](station.jmds). All three routes start with the same 60-second study. The model simulates a power input to a converter and a store with 360 J of initial energy.

## Follow one change through the study

1. Choose **Project → Subsystems**. Select **Harvester** inside **Station**. Two wires carry converter output across the subsystem boundary to the store and the power scope. Select **Show on canvas** to highlight the panel and converter. Clear the highlight with the path beside the zoom controls.
2. With **Overcast** selected, the panel steps to 48 W at 15 s. Click **Run**. The final battery reading is 0.592 Wh. Switch to **Base values** and check the earlier 120 W step. The overcast settings remain intact.
3. Return to **Overcast** and open **Project → Script**. In the first `parameters` line, change `"b1.value":48.0` to `"b1.value":72.0`. Choose **Run script**. The reading rises to 0.838 Wh. Select the panel to inspect the new value.
4. Select **Project → Versions → Commissioning → Restore**. Run again. This design uses a single subsystem, a 75% converter and no overcast preset. The final reading is 1.35 Wh. Undo restores your working project.
5. Use **Save** to keep the project and **Project → Script → Download script** for its text representation. The script editor is a draft. Apply or download edits before leaving the tab. **CSV** and **Events CSV** export the numerical results separately.

| Case | Input | Converter | Final energy | Export |
|---|---:|---:|---:|---|
| Commissioning | 120 W from 10 s | 75% | 1.350 Wh | [pilot.csv](pilot.csv) |
| Base | 120 W from 10 s | 82% | 1.46667 Wh | [base.csv](base.csv) |
| Overcast | 48 W from 15 s | 82% | 0.592 Wh | [overcast.csv](overcast.csv) · [events](events.csv) |
| Edited | 72 W from 15 s | 82% | 0.838 Wh | [edited.csv](edited.csv) |

For a step of P watts at time T and efficiency η, the analytic solution is `(360 + η × P × max(0, t − T)) / 3600` Wh. Run `python3 check.py` for an independent check of the graph, version, transition and all 241 samples per case. The absolute tolerance is 1e−11 for the numeric columns. This ideal conversion example omits leakage, saturation, temperature and battery chemistry.

## Run without Studio

From a copy of this folder with Node 22 or later, run the following commands. The installer verifies both engine files against [the tested hashes](engine.json). It copies missing files from the bundled runtime and refuses a different build. No network access is needed. This historical runtime is for reproducing the supplied station study. Use current Studio for new projects.

```sh
node install.mjs
node check.mjs
node run.mjs station.jmds
node run.mjs station.jmdp events
node run.mjs station.jmds scopes --version Commissioning
node run.mjs station.jmdp scopes --set ''
node run.mjs station.jmdp script > copy.jmds
node run.mjs copy.jmds project > copy.jmdp
node run.mjs copy.jmdp graph > selected.jmdg
```

The runner uses the Rust model compiler through WebAssembly. A model script is a bounded sequence of model declarations with a `run` command. Use the block model editor or this runner for `.jmds` files. The native 0.1.16 `jmax run` command accepts a different language. The [Rust study](check_native.rs) is for source builds of jmax-flowg with project support.

## Build a project of your own

Choose a parent branch, check the blocks and enter a name. **Create child** makes a new subsystem. **Move selected here** changes membership. Use the parent menu to move a whole branch. **Copy branch** uses the name field, duplicates nested children, numeric overrides and internal wires, and retains incoming drivers. Reconnect external destinations explicitly. A copy is independent. **Ungroup** moves members and children one level up.

Capture a named set under **Parameters** to make a numeric snapshot. New blocks inherit base settings until overridden. Parameter sets cover source levels, gains, initial states, step times, sample clocks and relay thresholds. Labels, units, layout and wiring are shared. Versions preserve these shared settings along with the active set and all other presets. Restoring a version keeps the version list.

## Model script reference

The first line is `jmax-model 1`. Blank lines and lines beginning with `#` are ignored. Write the working model first. Append each snapshot as `version "Name"` followed by a full model body. Only the working model is simulated. Loading a project checks all versions, including inactive sets.

| Command | Meaning |
|---|---|
| `model "Name"` | Begin the model with a JSON string. |
| `time 60 240` | Set the stop time in seconds and number of output intervals. |
| `system s2 s1 "Harvester"` | Define subsystem s2 under s1. The outermost parent is `root`. |
| `gain b2 s2 {"factor":"1","label":"Converter","unit":"W","value":0.82,"x":232,"y":48}` | Declare a block, its stable ID, owner and JSON fields. Other kinds are source, step, difference, integrator, hold, relay and scope. |
| `wire b1 b2.a` | Connect the output of b1 to input a of b2. A difference block also has input b. |
| `parameters {"name":"Shade","values":{"b1.value":48}}` | Override selected numeric fields by ID. |
| `use "Shade"` | Choose a preset. Use `""` for the base graph. |
| `run` | End the model body. |

The compiler flattens the selected graph before solving. Subsystems have globally unique block IDs. Crossing wires determine the boundary ports. A subsystem does not introduce a delay or its own solver. Use up to 32 subsystems, eight nesting levels, 16 parameter sets and eight saved versions. A project or script is limited to 1 MiB. Each graph retains the 64-block and 128-wire limits.
