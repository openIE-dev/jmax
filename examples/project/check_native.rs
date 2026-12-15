// Place this file and the study inputs in crates/jmax-flowg/examples/station/.
// Rename this file to main.rs and run cargo run -p jmax-flowg --example station.
use jmax_flowg::diagram::project::evaluate;
use serde_json::Value;

fn compare(source: &str, reference: &str) -> Value {
    let result: Value = serde_json::from_str(&evaluate(source, "run").unwrap()).unwrap();
    let samples = result["time"].as_array().unwrap();
    assert_eq!(samples.len(), 241);
    let mut rows = reference.lines();
    assert_eq!(rows.next(), Some("time_s,b4,b5"));
    for (i, t) in samples.iter().enumerate() {
        let row = rows
            .next()
            .unwrap()
            .split(',')
            .map(|v| v.parse::<f64>().unwrap())
            .collect::<Vec<_>>();
        assert_eq!(row.len(), 3);
        for (actual, expected) in [t, &result["scopes"]["b4"][i], &result["scopes"]["b5"][i]]
            .into_iter()
            .zip(row)
        {
            assert!((actual.as_f64().unwrap() - expected).abs() < 1e-11);
        }
    }
    assert!(rows.next().is_none());
    result
}

fn main() {
    let script = include_str!("station.jmds");
    let project = include_str!("station.jmdp");
    assert_eq!(
        evaluate(script, "project").unwrap(),
        evaluate(project, "project").unwrap()
    );
    assert_eq!(evaluate(project, "script").unwrap(), script);
    let day = compare(script, include_str!("overcast.csv"));
    assert_eq!(day, compare(project, include_str!("overcast.csv")));
    let e = &day["events"][0];
    assert_eq!(day["events"].as_array().unwrap().len(), 1);
    assert_eq!(e["time"], 15.0);
    assert_eq!(e["block"], "b1");
    assert_eq!(e["kind"], "step");
    assert_eq!(e["after"], 48.0);
    compare(
        &script.replace("\"b1.value\":48.0", "\"b1.value\":72.0"),
        include_str!("edited.csv"),
    );
    let mut doc: Value = serde_json::from_str(project).unwrap();
    doc["current"]["active"] = "".into();
    compare(&doc.to_string(), include_str!("base.csv"));
    doc["current"] = doc["versions"][0]["state"].clone();
    compare(&doc.to_string(), include_str!("pilot.csv"));
    println!(
        "PASS native {} project and script, 4 cases x 241 samples, 2 scopes, 1 switch",
        std::env::consts::ARCH
    );
}
