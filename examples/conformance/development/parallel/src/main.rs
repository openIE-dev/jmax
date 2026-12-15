//! Parallel, seeded jobs for trusted JMax notebooks. Use one coordinator per directory.
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::{
    env, fs,
    io::{self, Write},
    path::{Path, PathBuf},
    process::{self, Command},
    sync::atomic::{AtomicUsize, Ordering},
    thread,
};

type Result<T> = std::result::Result<T, Box<dyn std::error::Error + Send + Sync>>;
fn sha(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}

fn atomic(path: &Path, bytes: &[u8]) -> Result<()> {
    let temp = path.with_extension(format!("{}.tmp", process::id()));
    let mut file = fs::File::create(&temp)?;
    file.write_all(bytes)?;
    file.sync_all()?;
    drop(file);
    fs::rename(temp, path)?;
    #[cfg(unix)]
    fs::File::open(path.parent().unwrap())?.sync_all()?;
    Ok(())
}

struct Batch {
    exe: PathBuf,
    template: String,
    key: String,
    dir: PathBuf,
    start: u32,
    count: usize,
    completed: AtomicUsize,
    reused: AtomicUsize,
}

impl Batch {
    fn seed(&self, i: usize) -> u32 {
        self.start + i as u32
    }
    fn path(&self, i: usize) -> PathBuf {
        self.dir.join(format!("{i:06}.json"))
    }
    fn recover(&self, i: usize) -> Option<f64> {
        let row: Value = serde_json::from_slice(&fs::read(self.path(i)).ok()?).ok()?;
        let v = row["record"]["value"].as_f64()?;
        let expected = json!({"batch":self.key,"index":i,"seed":self.seed(i),"value":v});
        if row["record"] != expected || row["sha256"] != sha(expected.to_string().as_bytes()) {
            return None;
        }
        Some(v)
    }
    fn work(&self, i: usize) -> Result<()> {
        if self.recover(i).is_some() {
            self.reused.fetch_add(1, Ordering::Relaxed);
            return Ok(());
        }
        let seed = self.seed(i);
        // One SplitMix64 draw per job, mapped to a 24-bit integer.
        let mut z = u64::from(seed).wrapping_add(0x9e3779b97f4a7c15);
        z = (z ^ (z >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94d049bb133111eb);
        let sample = (z ^ (z >> 31)) >> 40;
        let src = self
            .template
            .replace("{{seed}}", &seed.to_string())
            .replace("{{sample}}", &sample.to_string());
        let path = self.dir.join(format!("{i:06}.jmnb"));
        atomic(&path, src.as_bytes())?;
        let output = Command::new(&self.exe)
            .arg("notebook")
            .arg(&path)
            .args(["--fresh", "--json"])
            .output()?;
        if !output.status.success() {
            return Err(format!("JMax failed for job {i}").into());
        }
        let mut result = None;
        for line in std::str::from_utf8(&output.stdout)?.lines() {
            let r: Value = serde_json::from_str(line)?;
            if r["ok"] != true {
                return Err(format!("Cell failed in job {i}").into());
            }
            result = r["result"]["numeric"].as_f64();
        }
        let value = result.ok_or("Notebook must end with one finite scalar")?;
        let record = json!({"batch":self.key,"index":i,"seed":self.seed(i),"value":value});
        let checked = json!({"sha256":sha(record.to_string().as_bytes()),"record":record});
        atomic(&self.path(i), checked.to_string().as_bytes())?;
        self.completed.fetch_add(1, Ordering::Relaxed);
        Ok(())
    }
}

fn run() -> Result<()> {
    let argv: Vec<_> = env::args().skip(1).collect();
    let [engine, notebook, start, count, workers, dir] = argv.as_slice() else {
        return Err("Usage: jmax-batch JMAX TEMPLATE FIRST_SEED COUNT WORKERS DIRECTORY".into());
    };
    let (start, count, workers) = (
        start.parse::<u32>()?,
        count.parse::<usize>()?,
        workers.parse::<usize>()?,
    );
    if !(1..=100000).contains(&count)
        || !(1..=32).contains(&workers)
        || start.checked_add(count as u32 - 1).is_none()
    {
        return Err("Invalid seed range or worker count".into());
    }
    let exe = fs::canonicalize(engine)?;
    let template = fs::read_to_string(notebook)?;
    if !template.contains("{{seed}}") {
        return Err("Missing {{seed}} placeholder".into());
    }
    let _: Value = serde_json::from_str(&template)?;
    let manifest = json!({"schema":"jmax.batch.v1","engine":sha(&fs::read(&exe)?),"template":sha(template.as_bytes()),"start":start,"count":count});
    let key = sha(manifest.to_string().as_bytes());
    let batch = Batch {
        exe,
        template,
        key,
        start,
        count,
        dir: PathBuf::from(dir),
        completed: 0.into(),
        reused: 0.into(),
    };
    fs::create_dir_all(&batch.dir)?;
    let metadata = batch.dir.join("manifest.json");
    match fs::read(&metadata) {
        Ok(b) if b != manifest.to_string().as_bytes() => {
            return Err("Different batch. Choose a fresh directory.".into())
        }
        Err(e) if e.kind() == io::ErrorKind::NotFound => {
            atomic(&metadata, manifest.to_string().as_bytes())?
        }
        Err(e) => return Err(e.into()),
        _ => {}
    }
    let stop = batch.dir.join("CANCEL");
    let next = AtomicUsize::new(0);
    thread::scope(|pool| -> Result<()> {
        let mut jobs = vec![];
        for _ in 0..workers.min(count) {
            jobs.push(pool.spawn(|| -> Result<()> {
                while !stop.try_exists()? {
                    let i = next.fetch_add(1, Ordering::Relaxed);
                    if i >= batch.count {
                        break;
                    }
                    batch.work(i)?;
                }
                Ok(())
            }));
        }
        for j in jobs {
            j.join().map_err(|_| "Worker failed")??
        }
        Ok(())
    })?;
    eprintln!(
        "computed={} reused={}",
        batch.completed.load(Ordering::Relaxed),
        batch.reused.load(Ordering::Relaxed)
    );
    if stop.try_exists()? {
        return Err("Cancelled at job boundary. Remove CANCEL to resume.".into());
    }
    // Reduce by input index, independently of worker scheduling. Neumaier
    // compensation retains small contributions after cancellation.
    let (mut sum, mut comp) = (0.0f64, 0.0f64);
    let mut hash = Sha256::new();
    for i in 0..count {
        let x = batch.recover(i).ok_or("Invalid checkpoint")?;
        hash.update(x.to_bits().to_be_bytes());
        let t = sum + x;
        comp += if sum.abs() >= x.abs() {
            (sum - t) + x
        } else {
            (x - t) + sum
        };
        sum = t;
    }
    let total = sum + comp;
    if !total.is_finite() {
        return Err("Nonfinite reduction".into());
    }
    println!(
        "{}",
        json!({"batch":batch.key,"outputs":format!("{:x}",hash.finalize()),"count":count,"sum":total,"mean":total/count as f64})
    );
    Ok(())
}
fn main() {
    if let Err(e) = run() {
        eprintln!("{e}");
        process::exit(1)
    }
}
