# Reproduce the three-marker rollout

Open one notebook below in [JMax](https://charlot-lang.dev/notebook/) and choose **Run fresh**. For a native replay, run `jmax notebook paused.jmnb --fresh --json`. The first result lists forecast headroom above reserve for each report in mWh. The second lists the recorded events. Notebook edits recalculate the margins. The event table is the original trace.

| Notebook | Versioned telemetry | Meaning |
|---|---|---|
| [Reported](reported.jmnb) | [Input](reported.json) | All three markers reach version 13. A zero margin meets the simulated reserve requirement. |
| [Paused](paused.jmnb) | [Input](paused.json) | The second marker misses reserve. Both staged markers return to version 12. The third was never changed. |
| [Recovery required](recovery-required.jmnb) | [Input](recovery-required.json) | The receiver remains unavailable on B, so B's recovery is unconfirmed. |

The numbered `.mission.json` files are configuration inputs for the simulated devices, ordered by report. Download [the second step](paused-2.mission.json) and use **Open mission** in [Liquid Mission Lab](https://wiki.thermoedge.ai/liquid/). A 6.175 W load over 12 hours needs 74.1 Wh. Out of 90 Wh, this leaves 15.9 Wh, which misses the requested 24 Wh reserve by 8.1 Wh. The expected decision is a hold. [Step three](paused-3.mission.json) evaluates the previous 5 W configuration with a fresh reading.

All inputs are synthetic. Configurations run on the advisory Liquid runtime. No firmware is installed, no service is certified and no physical device is contacted. The data uses whole minutes, mW and mWh. Energy is rounded up once to a whole mWh. Reports must have increasing times, consecutive sequence numbers and the expected node and configuration version.
