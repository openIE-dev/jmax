# Two moderated sessions

Both sessions await participants. The control files exercise the review procedure. They never count as participation. Copy the blank observer sheets outside this repository and keep participant files private.

| Session | Recruit | Share only | Observe in sequence |
|---|---|---|---|
| W02 | Scientist who has never used JMax | [Task](scientist/TASK.md) and [raw CSV](scientist/readings.csv) | Identify exclusions, calculate, interpret, save, reopen |
| W03 | Engineer who has not seen the worked design | [Marker task](engineer/TASK.md) | Rebuild, freeze, compare, explain, revise |

Allow 45 minutes per session. Obtain permission before recording any observation. Use a participant code. Start with a blank notebook and ask the participant to work aloud. Do not show reference output or steer the calculation. Record elapsed time and pauses per step. Mark each step completed independently, completed with help, blocked or skipped. Record the first point of confusion and any assistance. Keep the first submission and any revision separate. End by asking what they would change and what they would trust in the result.

## Private reviewer checklist

Read the source before running a participant notebook. Use an isolated offline workspace. Replace the fixture path in the relevant command with the reviewed first submission. Keep the output, including any failure, with the corresponding blank sheet after filling it in.

```sh
python3 observer/check.py "$JMAX" observer/control.jmnb
python3 ../engineer-v1/review.py "$JMAX" ../engineer-v1/reference.jmnb
```

For W02 confirm the report reproduces the raw observations, handles both bad rows, uses sample standard deviations, states units and sign, acknowledges limitations and survives a fresh rerun. For W03 check the spectrum and power derivations and compare all eleven numbers. Have the engineer explain the delivery ceiling and the retry tradeoff. Use the [engineering rubric](../engineer-v1/README.md). A numerical match alone leaves both criteria pending.
