//! Build and replay proof notebooks. A stored report is never a verification input to Lean.
mod model;
use model::Plan;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{
    collections::BTreeMap,
    env, fs,
    io::{self, Read},
    path::Path,
    process::{self, Command, Stdio},
    time::Duration,
};
use wait_timeout::ChildExt;

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
fn sha(b: &[u8]) -> String {
    format!("{:x}", Sha256::digest(b))
}
fn read(file: &Path, limit: usize) -> Result<Vec<u8>> {
    let f = fs::File::open(file)?;
    if !f.metadata()?.is_file() {
        return Err("Expected a regular file".into());
    }
    let mut buf = vec![];
    f.take(limit as u64 + 1).read_to_end(&mut buf)?;
    if buf.len() > limit {
        return Err("Input exceeds size limit".into());
    }
    Ok(buf)
}
fn hash_file(file: &Path) -> Result<String> {
    let mut hash = Sha256::new();
    io::copy(&mut fs::File::open(file)?, &mut hash)?;
    Ok(format!("{:x}", hash.finalize()))
}
fn call(tool: &Path, dir: &Path, args: &[&str]) -> Result<String> {
    let path = dir.join("stdout");
    let err = dir.join("stderr");
    let mut child = Command::new(tool)
        .args(args)
        .current_dir(dir)
        .env_remove("LEAN_PATH")
        .env_remove("LEAN_SRC_PATH")
        .stdout(fs::File::create(&path)?)
        .stderr(fs::File::create(&err)?)
        .stdin(Stdio::null())
        .spawn()?;
    let Some(status) = child.wait_timeout(Duration::from_secs(45))? else {
        let _ = child.kill();
        child.wait()?;
        return Err(format!("{} timed out", tool.display()).into());
    };
    let text = String::from_utf8(read(&path, 8 << 20)?)?;
    let diagnostics = String::from_utf8_lossy(&read(&err, 65536)?).into_owned();
    if !status.success() || !diagnostics.trim().is_empty() {
        let msg = (diagnostics + &text).chars().take(500).collect::<String>();
        return Err(format!("{} failed ({status}) {msg}", tool.display()).into());
    }
    Ok(text)
}
fn changes(current: &Plan, stored: &Plan) -> Value {
    let mut old: BTreeMap<_, _> = stored
        .facts
        .iter()
        .map(|f| (&f.name, &f.receipt["fingerprint"]))
        .collect();
    let mut stale = vec![];
    let mut unchanged = vec![];
    for f in &current.facts {
        if old.remove(&f.name) == Some(&f.receipt["fingerprint"]) {
            unchanged.push(&f.name)
        } else {
            stale.push(&f.name)
        }
    }
    json!({"status":"stale","invalidated":stale,"same_dependencies":unchanged,"removed":old.keys().collect::<Vec<_>>()})
}
fn check(plan: &Plan, dir: &Path, jmax: &Path, lean: &Path) -> Result<Value> {
    let cli_version = call(jmax, dir, &["--version"])?;
    let lean_version = call(lean, dir, &["--version"])?;
    if cli_version.trim().is_empty() || !lean_version.starts_with("Lean (version 4.") {
        return Err("Expected JMax and Lean 4".into());
    }
    let run = call(jmax, dir, &["notebook", "study.jmnb", "--fresh", "--json"])?;
    let rows = run
        .lines()
        .map(serde_json::from_str)
        .collect::<std::result::Result<Vec<Value>, _>>()?;
    if rows.len() != plan.facts.len() {
        return Err("Unexpected number of results".into());
    }
    let mut cells = Vec::new();
    for (row, f) in rows.iter().zip(&plan.facts) {
        let v = row["result"]["numeric"]
            .as_f64()
            .ok_or("Missing scalar result")?;
        let nominal = f.scalar()?;
        if row["cell"] != f.cell
            || row["independent"] != false
            || row["ok"] != true
            || !v.is_finite()
            || (nominal - v).abs() > 1e-12 * nominal.abs().max(1.)
        {
            return Err(format!("JMax mismatch at cell {}", f.cell).into());
        }
        let mut entry = f.receipt.clone();
        entry["observed"] = json!(v);
        cells.push(entry);
    }
    let output = call(lean, dir, &["Bounds.lean"])?;
    let expected: Vec<_> = plan
        .lean
        .lines()
        .filter_map(|l| l.strip_prefix("#print axioms "))
        .collect();
    if output.lines().count() != expected.len() {
        return Err("Incomplete or unexpected Lean diagnostics".into());
    }
    for (name, line) in expected.iter().zip(output.lines()) {
        let prefix = format!("'{name}' depends on axioms: [");
        if line == format!("'{name}' does not depend on any axioms") {
            continue;
        }
        let deps = line
            .strip_prefix(&prefix)
            .and_then(|t| t.strip_suffix(']'))
            .ok_or("Missing named theorem")?;
        if !deps
            .split(", ")
            .all(|axiom| matches!(axiom, "propext" | "Classical.choice" | "Quot.sound"))
        {
            return Err(format!("Unexpected axiom in {name}").into());
        }
    }
    fs::write(dir.join("axioms.txt"), &output)?;
    Ok(
        json!({"schema":"jmax.notebook.certificate.v1","source_sha256":plan.book,
        "lean_sha256":sha(plan.lean.as_bytes()),"axioms_sha256":sha(output.as_bytes()),
        "prover":{"version":lean_version.trim(),"binary":hash_file(lean)?,"exit":0,"theorems":expected},
        "engine":{"version":cli_version.trim(),"binary":hash_file(jmax)?,"exit":0,"fresh":true},
        "profile":env!("CARGO_PKG_VERSION"),"cells":cells}),
    )
}

fn run() -> Result<bool> {
    let args: Vec<_> = env::args_os().skip(1).collect();
    let [mode, jmax, lean, book, dest] = args.as_slice() else {
        return Err("Usage: jmax-certify issue|verify JMAX LEAN BOOK.jmnb DIRECTORY".into());
    };
    let verify = mode == "verify";
    if !verify && mode != "issue" {
        return Err("Expected issue or verify".into());
    }
    let dest = Path::new(dest);
    if !verify && dest.try_exists()? {
        return Err("Choose a new output directory".into());
    }
    let bytes = read(Path::new(book), 262144)?;
    let plan = model::plan(&bytes)?;
    if verify {
        let old = read(&dest.join("study.jmnb"), 262144)?;
        if bytes != old {
            println!("{}", changes(&plan, &model::plan(&old)?));
            return Ok(false);
        }
    }
    let parent = dest
        .parent()
        .filter(|p| !p.as_os_str().is_empty())
        .unwrap_or(Path::new("."));
    let tmp = if verify {
        tempfile::tempdir()?
    } else {
        tempfile::tempdir_in(parent)?
    };
    let dir = tmp.path();
    fs::write(dir.join("study.jmnb"), &bytes)?;
    fs::write(dir.join("Bounds.lean"), &plan.lean)?;
    let result = check(
        &plan,
        dir,
        &fs::canonicalize(jmax)?,
        &fs::canonicalize(lean)?,
    )?;
    fs::remove_file(dir.join("stdout"))?;
    fs::remove_file(dir.join("stderr"))?;
    fs::write(
        dir.join("certificate.json"),
        serde_json::to_string_pretty(&result)? + "\n",
    )?;
    if verify {
        for item in ["certificate.json", "Bounds.lean", "axioms.txt"] {
            if read(&dest.join(item), 8 << 20)? != read(&dir.join(item), 8 << 20)? {
                return Err(format!("Stale or altered {item}. Issue a new bundle.").into());
            }
        }
    } else {
        if dest.try_exists()? {
            return Err("Output already exists".into());
        }
        fs::rename(dir, dest)?;
    }
    println!(
        "{}",
        json!({"status":"verified","book":plan.book,"theorems":result["prover"]["theorems"].as_array().unwrap().len(),"cells":result["cells"]})
    );
    Ok(true)
}
fn main() {
    match run() {
        Ok(true) => {}
        Ok(false) => process::exit(2),
        Err(e) => {
            eprintln!("{}", json!({"status":"unverified","reason":e.to_string()}));
            process::exit(1)
        }
    }
}
