//! A checked, deliberately closed subset of JMax notebook v1.
//! Never interpolate notebook identifiers, comments or source into Lean.
use super::sha;
use num_rational::BigRational as Q;
use num_traits::{ToPrimitive, Zero};
use serde::Deserialize;
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Book {
    schema: String,
    cells: Vec<Cell>,
}
#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Cell {
    r#type: String,
    source: String,
}

#[derive(Clone, Copy, PartialEq, Eq)]
struct Unit {
    // length, mass, time, current, temperature, and decimal scale
    dim: [i32; 6],
}
fn unit(s: &str) -> Result<Unit, String> {
    let u = match s {
        "1" => [0, 0, 0, 0, 0, 0],
        "m" => [1, 0, 0, 0, 0, 0],
        "kg" => [0, 1, 0, 0, 0, 0],
        "s" => [0, 0, 1, 0, 0, 0],
        "Hz" => [0, 0, -1, 0, 0, 0],
        "A" => [0, 0, 0, 1, 0, 0],
        "V" => [2, 1, -3, -1, 0, 0],
        "W" => [2, 1, -3, 0, 0, 0],
        "J" => [2, 1, -2, 0, 0, 0],
        "ohm" => [2, 1, -3, -2, 0, 0],
        "C" => [0, 0, 1, 1, 0, 0],
        "K" => [0, 0, 0, 0, 1, 0],
        "F" => [-2, -1, 4, 2, 0, 0],
        "H" => [2, 1, -2, -2, 0, 0],
        "W/K" => [2, 1, -3, 0, -1, 0],
        "m2" => [2, 0, 0, 0, 0, 0],
        "W/m2" => [0, 1, -3, 0, 0, 0],
        "J/K" => [2, 1, -2, 0, -1, 0],
        "N" => [1, 1, -2, 0, 0, 0],
        "Pa" => [-1, 1, -2, 0, 0, 0],
        "m/s" => [1, 0, -1, 0, 0, 0],
        _ if s.len() > 1
            && s.is_ascii()
            && matches!(
                &s[1..],
                "s" | "Hz" | "A" | "V" | "W" | "J" | "ohm" | "C" | "F" | "H" | "m"
            ) =>
        {
            let mut dim = unit(&s[1..])?.dim;
            dim[5] = match &s[..1] {
                "G" => 9,
                "M" => 6,
                "k" => 3,
                "m" => -3,
                "u" => -6,
                "n" => -9,
                "p" => -12,
                _ => return Err(format!("Unknown unit {s}")),
            };
            dim
        }
        _ => return Err(format!("Unknown unit {s}")),
    };
    Ok(Unit { dim: u })
}
fn decimal(s: &str) -> Result<Q, String> {
    let digits = s.strip_prefix('-').unwrap_or(s);
    let (a, b) = digits
        .split_once('.')
        .ok_or("Use decimal literals with a decimal point")?;
    if a.is_empty()
        || b.is_empty()
        || s.len() > 28
        || !a.bytes().chain(b.bytes()).all(|x| x.is_ascii_digit())
    {
        return Err("Invalid decimal literal".into());
    }
    let v = s
        .replace('.', "")
        .parse::<i128>()
        .map_err(|_| "Decimal too long")?;
    Ok(Q::new(v.into(), 10i128.pow(b.len() as u32).into()))
}
fn rational(x: &Q) -> String {
    format!("(({} : Rat) / {})", x.numer(), x.denom())
}

pub struct Fact {
    pub cell: usize,
    pub name: String,
    pub value: Q,
    lo: Q,
    hi: Q,
    unit: Unit,
    leaves: BTreeSet<usize>,
    pub receipt: Value,
}
impl Fact {
    pub fn scalar(&self) -> Result<f64, String> {
        self.value
            .to_f64()
            .filter(|x| x.is_finite())
            .ok_or_else(|| "Nominal value outside binary64".to_owned())
    }
    fn args(&self) -> String {
        self.leaves.iter().map(|i| format!(" x{i}")).collect()
    }
    fn call(&self) -> String {
        format!("(v{}{})", self.cell, self.args())
    }
    fn proof(&self) -> String {
        let hs = self
            .leaves
            .iter()
            .map(|i| format!(" h{i}"))
            .collect::<String>();
        format!("(p{}{}{hs})", self.cell, self.args())
    }
}
pub struct Plan {
    pub facts: Vec<Fact>,
    pub lean: String,
    pub book: String,
}

fn operation(a: &Fact, b: &Fact, op: &str) -> Result<(Q, Q, Q, Unit, String), String> {
    let mut u = a.unit;
    let ha = a.proof();
    let hb = b.proof();
    let (lo, hi, v, proof) = match op {
        "+" | "-" if a.unit != b.unit => return Err("Incompatible units or SI prefixes".into()),
        "+" => (
            &a.lo + &b.lo,
            &a.hi + &b.hi,
            &a.value + &b.value,
            format!("widen (plusB {ha} {hb}) (by decide +kernel) (by decide +kernel)"),
        ),
        "-" => (
            &a.lo - &b.hi,
            &a.hi - &b.lo,
            &a.value - &b.value,
            format!("widen (minusB {ha} {hb}) (by decide +kernel) (by decide +kernel)"),
        ),
        "*" | "/" => {
            let divide = op == "/";
            if divide && b.lo <= Q::zero() && b.hi >= Q::zero() {
                return Err("Denominator interval includes zero".into());
            }
            for (x, y) in u.dim.iter_mut().zip(b.unit.dim) {
                *x += if divide { -y } else { y }
            }
            let (l, r, v, right) = if divide {
                (
                    b.hi.recip(),
                    b.lo.recip(),
                    &a.value / &b.value,
                    format!("(inverseB {hb} (by decide +kernel))"),
                )
            } else {
                (b.lo.clone(), b.hi.clone(), &a.value * &b.value, hb)
            };
            let mut endpoints = [&a.lo * &l, &a.lo * &r, &a.hi * &l, &a.hi * &r];
            endpoints.sort();
            let proof = format!(
                "timesB {ha} {right}{}",
                " (by unfold Box; decide +kernel)".repeat(4)
            );
            (endpoints[0].clone(), endpoints[3].clone(), v, proof)
        }
        _ => return Err("Choose +, -, * or /".into()),
    };
    Ok((lo, hi, v, u, proof))
}

fn compile(
    i: usize,
    source: &str,
    prev: &[Fact],
    names: &BTreeMap<String, usize>,
) -> Result<(Fact, String), String> {
    let lines: Vec<_> = source
        .lines()
        .map(str::trim)
        .filter(|line| !line.is_empty())
        .collect();
    let [header, body, last] = lines.as_slice() else {
        return Err("Expected annotation, let binding and final name".into());
    };
    let tokens: Vec<_> = body.split_ascii_whitespace().collect();
    let ["let", name, "=", rhs @ ..] = tokens.as_slice() else {
        return Err("Expected let name = expression".into());
    };
    if name != last
        || name.len() > 48
        || !name.as_bytes()[0].is_ascii_alphabetic()
        || !name.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_')
        || names.contains_key(*name)
    {
        return Err("Use a unique ASCII name and return it on the last line".into());
    }
    let ann: Vec<_> = header.split_ascii_whitespace().collect();
    if ann.len() < 2 || !header.is_ascii() || header.len() > 384 || header.bytes().any(|b| b < 32) {
        return Err("Invalid annotation".into());
    }
    let declared = unit(ann[1])?;
    let mut direct = vec![];
    let mut leaves = BTreeSet::new();
    let mut claim = None;
    let (lo, hi, value, expr, proof) = match (ann.as_slice(), rhs) {
        (["#@input", _, l, h, reason @ ..], [literal]) if !reason.is_empty() => {
            leaves.insert(i);
            (
                decimal(l)?,
                decimal(h)?,
                decimal(literal)?,
                format!("x{i}"),
                format!("h{i}"),
            )
        }
        (["#@derive", _] | ["#@bound", _, _, _], [left, op, right]) => {
            let resolve = |n: &str| {
                names
                    .get(n)
                    .map(|j| &prev[*j])
                    .ok_or_else(|| format!("Undefined or forward reference {n}"))
            };
            let a = resolve(left)?;
            let b = resolve(right)?;
            direct.extend([a, b]);
            leaves.extend(a.leaves.union(&b.leaves).copied());
            let (lo, hi, v, u, proof) = operation(a, b, op)?;
            if u != declared {
                return Err(format!(
                    "Expected dimension and scale {:?}, declared {:?}",
                    u.dim, declared.dim
                ));
            }
            if ann[0] == "#@bound" {
                let (l, h) = (decimal(ann[2])?, decimal(ann[3])?);
                if l > lo || h < hi {
                    return Err(format!("Claim excludes part of [{lo}, {hi}]"));
                }
                claim = Some((l, h));
            }
            (lo, hi, v, format!("{} {op} {}", a.call(), b.call()), proof)
        }
        _ => {
            return Err(
                "Expected #@input UNIT LO HI provenance, #@derive UNIT or #@bound UNIT LO HI"
                    .into(),
            )
        }
    };
    if value < lo || value > hi {
        return Err("Nominal value outside declared interval".into());
    }
    if [&lo, &hi, &value]
        .iter()
        .any(|x| x.numer().bits() > 512 || x.denom().bits() > 512)
    {
        return Err("Exact arithmetic exceeds 512 bits".into());
    }
    let mut args = String::new();
    let mut hypotheses = String::new();
    let mut assumptions = vec![];
    for leaf in &leaves {
        args.push_str(&format!(" (x{leaf} : Rat)"));
        let (l, h, origin) = if *leaf == i {
            (&lo, &hi, *header)
        } else {
            let f = prev.iter().find(|f| f.cell == *leaf).unwrap();
            (&f.lo, &f.hi, f.receipt["annotation"].as_str().unwrap())
        };
        hypotheses.push_str(&format!(
            " (h{leaf} : Box x{leaf} {} {})",
            rational(l),
            rational(h)
        ));
        assumptions.push(json!({"cell":leaf,"annotation":origin}));
    }
    let dependencies: Vec<_> = direct
        .iter()
        .map(|f| json!({"cell":f.cell,"name":f.name,"fingerprint":f.receipt["fingerprint"]}))
        .collect();
    let mut f = Fact {
        cell: i,
        name: name.to_string(),
        value,
        lo,
        hi,
        unit: declared,
        leaves,
        receipt: Value::Null,
    };
    let call = f.call();
    let mut text=format!("\ndef v{i}{args} : Rat := {expr}\ntheorem p{i}{args}{hypotheses} : Box {call} {} {} := by\n  unfold v{i}\n",rational(&f.lo),rational(&f.hi));
    if rhs.get(1) == Some(&"/") {
        text.push_str("  rw [Rat.div_def]\n")
    }
    text.push_str(&format!("  exact {proof}\n#print axioms p{i}\n"));
    if let Some((l, h)) = &claim {
        text.push_str(&format!("theorem bound{i}{args}{hypotheses} : Box {call} {} {} := by\n  exact widen {} (by decide +kernel) (by decide +kernel)\n#print axioms bound{i}\n",rational(l),rational(h),f.proof()));
    }
    // Check propagation of the dimension vector and scale independently of Rust arithmetic.
    let dim = format!("{:?}", declared.dim);
    if direct.is_empty() {
        text.push_str(&format!("def u{i} : List Int := {dim}\n"));
    } else {
        let (a, b) = (direct[0].cell, direct[1].cell);
        let (rule, premise) = match rhs[1] {
            "*" => (format!("List.zipWith (· + ·) u{a} u{b}"), String::new()),
            "/" => (format!("List.zipWith (· - ·) u{a} u{b}"), String::new()),
            _ => (format!("u{a}"), format!("u{a} = u{b} ∧ ")),
        };
        text.push_str(&format!("def u{i} : List Int := {rule}\ntheorem dim{i} : {premise}u{i} = {dim} := by decide +kernel\n#print axioms dim{i}\n"));
    }
    let mut record = json!({"cell":i,"name":name,"annotation":header,"source_sha256":sha(source.as_bytes()),
        "unit":ann[1],"dimension_and_scale":declared.dim,"nominal":f.value.to_string(),
        "interval":[f.lo.to_string(),f.hi.to_string()],"assumptions":assumptions,"dependencies":dependencies,
        "theorem":format!("p{i}"),"lean_sha256":sha(text.as_bytes()),"bound":claim.map(|(a,b)|[a.to_string(),b.to_string()])});
    record["fingerprint"] = json!(sha(record.to_string().as_bytes()));
    f.receipt = record;
    Ok((f, text))
}
pub fn plan(bytes: &[u8]) -> Result<Plan, String> {
    if bytes.len() > 262144 {
        return Err("Notebook exceeds 256 KiB".into());
    }
    let raw: Book = serde_json::from_slice(bytes).map_err(|e| e.to_string())?;
    if raw.schema != "jmax.notebook.v1" || raw.cells.len() > 64 {
        return Err("Expected JMax v1 with up to 64 cells".into());
    }
    let mut lean = include_str!("Bounds.lean").to_string();
    let mut facts = vec![];
    let mut names = BTreeMap::new();
    for (i, c) in raw.cells.iter().enumerate() {
        if c.r#type == "md" {
            continue;
        }
        if c.r#type != "code" || !c.source.is_ascii() {
            return Err(format!("Expected ASCII code at cell {}", i + 1));
        }
        let (f, s) = compile(i + 1, &c.source, &facts, &names)
            .map_err(|e| format!("Cell {}: {e}", i + 1))?;
        names.insert(f.name.clone(), facts.len());
        facts.push(f);
        lean.push_str(&s);
    }
    if facts.is_empty() {
        return Err("No calculations".into());
    }
    Ok(Plan {
        facts,
        lean,
        book: sha(bytes),
    })
}
