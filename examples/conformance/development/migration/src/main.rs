// Translate a deliberately small, auditable numeric subset. No foreign runtime is called.
use serde_json::{json, Value};
use std::{collections::BTreeMap, env, fs, io::Read, path::Path, process::ExitCode};
type ErrAt = (usize, String);
type Check<T> = Result<T, ErrAt>;
fn fail<T>(position: usize, reason: &str) -> Check<T> {
    Err((position, reason.into()))
}
fn input(path: &Path) -> Check<String> {
    if !path
        .symlink_metadata()
        .is_ok_and(|m| m.is_file() && m.len() <= 65536)
    {
        return fail(1, "expected a regular UTF-8 file up to 64 KiB");
    }
    let mut s = String::new();
    fs::File::open(path)
        .and_then(|f| f.take(65537).read_to_string(&mut s))
        .map_err(|_| (1, "cannot read UTF-8".into()))?;
    if s.len() > 65536 {
        return fail(1, "file too large");
    }
    Ok(s)
}
fn ident(s: &str) -> bool {
    s.len() <= 48
        && s.starts_with(|c: char| c.is_ascii_alphabetic())
        && s.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_')
}
struct Parser<'a> {
    s: &'a str,
    i: usize,
    d: &'a str,
    vars: &'a BTreeMap<String, f64>,
}
impl<'a> Parser<'a> {
    fn ws(&mut self) {
        self.i += self.s[self.i..]
            .bytes()
            .take_while(u8::is_ascii_whitespace)
            .count()
    }
    fn peek(&mut self) -> u8 {
        self.ws();
        self.s.as_bytes().get(self.i).copied().unwrap_or(0)
    }
    fn eat(&mut self, c: u8) -> bool {
        if self.peek() == c {
            self.i += 1;
            true
        } else {
            false
        }
    }
    fn need(&mut self, c: u8) -> Check<()> {
        if self.eat(c) {
            Ok(())
        } else {
            fail(self.i + 1, &format!("expected '{}'", c as char))
        }
    }
    fn name(&mut self) -> Check<String> {
        self.ws();
        let start = self.i;
        self.i += self.s[start..]
            .bytes()
            .take_while(|b| b.is_ascii_alphanumeric() || *b == b'_')
            .count();
        let name = &self.s[start..self.i];
        if !ident(name) || (self.d == "wolfram" && name.contains('_')) {
            return fail(start + 1, "expected a simple identifier");
        }
        Ok(name.to_owned())
    }
    fn end(&mut self) -> Check<()> {
        self.ws();
        if self.i == self.s.len() {
            Ok(())
        } else {
            fail(
                self.i + 1,
                "unsupported operator, index, or extra statement",
            )
        }
    }
    fn expr(&mut self, prec: u8, depth: u8) -> Check<(String, f64)> {
        if depth > 24 {
            return fail(self.i + 1, "nesting exceeds 24");
        }
        let mut lhs = self.atom(depth + 1)?;
        let mut powered = false;
        loop {
            let op = self.peek();
            let p = match op {
                b'+' | b'-' => 1,
                b'*' | b'/' => 2,
                b'^' => 4,
                _ => 0,
            };
            if p <= prec {
                break;
            }
            let at = self.i + 1;
            if p == 4 && powered {
                return fail(at, "parenthesize chained powers");
            }
            powered = p == 4;
            self.i += 1;
            let rhs = self.expr(p, depth + 1)?;
            let v = match op {
                b'+' => lhs.1 + rhs.1,
                b'-' => lhs.1 - rhs.1,
                b'*' => lhs.1 * rhs.1,
                b'/' => lhs.1 / rhs.1,
                _ => lhs.1.powf(rhs.1),
            };
            if !v.is_finite() {
                return fail(at, "outside finite real arithmetic");
            }
            lhs = (format!("({} {} {})", lhs.0, op as char, rhs.0), v)
        }
        Ok(lhs)
    }
    fn atom(&mut self, depth: u8) -> Check<(String, f64)> {
        let first = self.peek();
        let pos = self.i + 1;
        if self.eat(b'-') {
            let (s, v) = self.expr(3, depth)?;
            return Ok((format!("(-{s})"), -v));
        }
        if self.eat(b'(') {
            let a = self.expr(0, depth)?;
            self.need(b')')?;
            return Ok(a);
        }
        if first.is_ascii_digit() {
            let start = self.i;
            while self
                .s
                .as_bytes()
                .get(self.i)
                .is_some_and(u8::is_ascii_digit)
            {
                self.i += 1
            }
            if self.s.as_bytes().get(self.i) == Some(&b'.') {
                self.i += 1;
                let dec = self.i;
                while self
                    .s
                    .as_bytes()
                    .get(self.i)
                    .is_some_and(u8::is_ascii_digit)
                {
                    self.i += 1
                }
                if dec == self.i {
                    return fail(pos, "use digits after decimal point");
                }
            }
            let literal = &self.s[start..self.i];
            if literal.len() > 18 {
                return fail(pos, "numeric literal is too long");
            }
            let v = literal
                .parse::<f64>()
                .map_err(|_| (pos, "invalid number".into()))?;
            if v > 9007199254740991.0 {
                return fail(pos, "use a smaller literal");
            }
            let suffix = if literal.contains('.') { "" } else { ".0" };
            return Ok((format!("{literal}{suffix}"), v));
        }
        let name = self.name()?;
        let wl = self.d == "wolfram";
        if !self.eat(if wl { b'[' } else { b'(' }) {
            return self
                .vars
                .get(&name)
                .map(|v| (format!("v_{name}"), *v))
                .ok_or((pos, format!("unknown binding {name}")));
        }
        let fun = match (wl, name.as_str()) {
            (true, "Sqrt") | (false, "sqrt") => "sqrt",
            (true, "Abs") | (false, "abs") => "abs",
            (true, "Exp") | (false, "exp") => "exp",
            (true, "Log10") | (false, "log10") => "log10",
            (true, "Total") | (false, "sum") => "sum",
            (true, "Mean") => "mean",
            (false, "mean") if self.d != "julia" => "mean",
            _ => return fail(pos, &format!("unsupported call {name}")),
        };
        let result = if matches!(fun, "sum" | "mean") {
            self.need(if wl { b'{' } else { b'[' })?;
            let mut a = vec![];
            let mut v = 0.;
            loop {
                let (x, y) = self.expr(0, depth)?;
                a.push(x);
                v += y;
                if !self.eat(b',') {
                    break;
                }
            }
            self.need(if wl { b'}' } else { b']' })?;
            if fun == "mean" {
                v /= a.len() as f64
            }
            (format!("{fun}([{}])", a.join(", ")), v)
        } else {
            let (x, y) = self.expr(0, depth)?;
            (
                format!("{fun}({x})"),
                match fun {
                    "sqrt" => y.sqrt(),
                    "abs" => y.abs(),
                    "log10" => y.log10(),
                    _ => y.exp(),
                },
            )
        };
        self.need(if wl { b']' } else { b')' })?;
        if !result.1.is_finite() {
            return fail(pos, "outside finite real domain");
        }
        Ok(result)
    }
}
fn formula(s: &str, data: &str) -> Check<String> {
    let table: Value =
        serde_json::from_str(data).map_err(|_| (1, "expected numeric JSON columns".to_owned()))?;
    let columns = table
        .as_object()
        .ok_or((1, "data must be an object".into()))?;
    if data.matches(':').count() != columns.len() {
        return fail(1, "duplicate data column or nonnumeric input");
    }
    let n = columns
        .values()
        .next()
        .and_then(Value::as_array)
        .map_or(0, Vec::len);
    if n < 3
        || columns.len() > 32
        || columns.iter().any(|(k, v)| {
            !ident(k)
                || !v
                    .as_array()
                    .is_some_and(|a| a.len() == n && a.iter().all(Value::is_number))
        })
    {
        return fail(
            1,
            "expected 3+ rows and up to 32 complete equal-length numeric columns",
        );
    }
    let mut p = Parser {
        s,
        i: 0,
        d: "r",
        vars: &BTreeMap::new(),
    };
    let column = |p: &mut Parser| -> Check<String> {
        p.ws();
        let pos = p.i + 1;
        let name = p.name()?;
        if !columns.contains_key(&name) {
            return fail(pos, &format!("expected a data column, found {name}"));
        }
        Ok(name)
    };
    let y = column(&mut p)?;
    p.need(b'~')?;
    let mut terms = vec![];
    loop {
        let start = p.i + 1;
        let x = column(&mut p)?;
        if x == y {
            return fail(start, "response on right hand side");
        }
        let mut term = x.clone();
        if matches!(p.peek(), b'*' | b':') {
            let op = p.peek();
            p.i += 1;
            let other = column(&mut p)?;
            if other == x || other == y {
                return fail(start, "invalid interaction");
            }
            term = format!("{x} {} {other}", op as char)
        }
        if terms.contains(&term) {
            return fail(start, "duplicate term");
        }
        terms.push(term);
        if !p.eat(b'+') {
            break;
        }
    }
    p.end()?;
    Ok(json!({"formula":format!("{y} ~ {}",terms.join(" + ")),"data":table}).to_string())
}
fn project(dir: &Path) -> Check<()> {
    let meta = input(&dir.join("Project.toml"))?;
    let mut named = false;
    for (i, line) in meta.lines().enumerate() {
        let l = line.trim();
        if l.is_empty() || l.starts_with('#') {
            continue;
        }
        if !named
            && l.strip_prefix("name = \"")
                .and_then(|x| x.strip_suffix('"'))
                .is_some_and(ident)
        {
            named = true
        } else {
            return fail(
                i + 1,
                "only a named, dependency-free Julia project is supported",
            );
        }
    }
    if !named {
        return fail(1, "missing project name");
    }
    if !fs::read_dir(dir).is_ok_and(|mut files| {
        files.all(|entry| {
            entry.is_ok_and(|e| e.file_name() == "Project.toml" || e.file_name() == "main.jl")
        })
    }) {
        return fail(1, "unexpected Julia project files");
    }
    Ok(())
}
fn issue(file: &str, line: usize, (col, message): ErrAt) -> Value {
    json!({"file":file,"line":line,"byte_column":col,"reason":message})
}
fn convert(d: &str, path: &Path, data: Option<&Path>) -> Result<Value, Vec<Value>> {
    let mut errors = vec![];
    let file = if d == "julia" {
        if let Err((line, e)) = project(path) {
            errors.push(issue("Project.toml", line, (1, e)))
        }
        path.join("main.jl")
    } else {
        path.to_owned()
    };
    let label = file.file_name().unwrap_or_default().to_string_lossy();
    let src = input(&file).map_err(|e| vec![issue(&label, 1, e)])?;
    let mut vars = BTreeMap::new();
    let mut out = String::new();
    let mut last = String::new();
    if d == "r" {
        let data =
            input(data.ok_or_else(|| vec![issue("data", 1, (1, "missing JSON columns".into()))])?)
                .map_err(|e| vec![issue("data", 1, e)])?;
        if src.trim_end().contains('\n') {
            return Err(vec![issue(&label, 2, (1, "one formula per file".into()))]);
        }
        out = formula(&src, &data).map_err(|e| vec![issue(&label, 1, e)])?
    } else {
        for (i, raw) in src.lines().enumerate() {
            if ["#=", "=#", "%{", "%}", "#{", "#}"]
                .iter()
                .any(|m| raw.contains(m))
            {
                errors.push(issue(
                    &label,
                    i + 1,
                    (1, "unsupported block comment".into()),
                ));
                continue;
            }
            let mut s = match d {
                "matlab" => raw.split('%').next().unwrap(),
                "octave" => raw.split(['#', '%']).next().unwrap(),
                "julia" => raw.split('#').next().unwrap(),
                _ => raw,
            }
            .trim_end();
            if s.trim().is_empty() {
                continue;
            }
            let res = (|| -> Check<()> {
                if s.len() > 512 || vars.len() >= 128 {
                    return fail(1, "limit of 128 assignments and 512 bytes per statement");
                }
                if !s.is_ascii() || s.contains('\0') {
                    return fail(1, "unsupported characters or block comment");
                }
                let wl = d == "wolfram";
                if wl && !out.is_empty() {
                    return fail(1, "expected one Wolfram expression");
                }
                if !wl {
                    s = s.strip_suffix(';').unwrap_or(s)
                }
                let mut p = Parser {
                    s,
                    i: 0,
                    d,
                    vars: &vars,
                };
                let mut name = String::new();
                if !wl {
                    name = p.name()?;
                    if vars.contains_key(&name)
                        || matches!(
                            name.as_str(),
                            "mean"
                                | "sum"
                                | "sqrt"
                                | "log10"
                                | "abs"
                                | "exp"
                                | "true"
                                | "false"
                                | "end"
                                | "function"
                                | "if"
                                | "else"
                                | "for"
                                | "while"
                                | "let"
                                | "global"
                                | "local"
                                | "return"
                        )
                    {
                        return fail(1, "shadowed or reserved binding");
                    }
                    p.need(b'=')?;
                }
                let (x, v) = p.expr(0, 0)?;
                p.end()?;
                if wl {
                    out = x
                } else {
                    last = format!("v_{name}");
                    out += &format!("let {last} = {x}\n");
                    vars.insert(name, v);
                }
                Ok(())
            })();
            if let Err(e) = res {
                errors.push(issue(&label, i + 1, e))
            }
        }
        if out.is_empty() && errors.is_empty() {
            errors.push(issue(&label, 1, (1, "no expression".into())))
        }
        if !errors.is_empty() {
            return Err(errors);
        }
        out += &last
    }
    Ok(json!({"command":if d=="r"{"lm"}else{"run"},"artifact":format!("{out}\n")}))
}
fn main() -> ExitCode {
    let a: Vec<_> = env::args_os().collect();
    let d = a.get(1).and_then(|x| x.to_str()).unwrap_or("");
    if !matches!(d, "matlab" | "octave" | "julia" | "r" | "wolfram")
        || a.len() != 3 + usize::from(d == "r")
    {
        eprintln!("Usage: jmax-migrate (octave|matlab|julia|wolfram) SOURCE or jmax-migrate r FORMULA DATA.json");
        return ExitCode::from(2);
    }
    let mut report = json!({"format":"jmax-migrate/1","dialect":d});
    let code = match convert(d, Path::new(&a[2]), a.get(3).map(Path::new)) {
        Ok(value) => {
            report["target"] = value;
            ExitCode::SUCCESS
        }
        Err(errors) => {
            report["unsupported"] = Value::Array(errors);
            ExitCode::from(1)
        }
    };
    println!("{report}");
    code
}

#[cfg(test)]
mod tests {
    use super::*;
    fn parse(s: &str) -> Check<(String, f64)> {
        let mut p = Parser {
            s,
            i: 0,
            d: "octave",
            vars: &BTreeMap::new(),
        };
        let v = p.expr(0, 0)?;
        p.end()?;
        Ok(v)
    }
    #[test]
    fn precedence() {
        assert_eq!(parse("-2^2+1/2").unwrap().1, -3.5);
        assert_eq!(parse("(-2)^2").unwrap().1, 4.0);
        assert_eq!(parse("1/2").unwrap().0, "(1.0 / 2.0)");
    }
    #[test]
    fn reject_ambiguity_and_invalid_domains() {
        for s in [
            "x",
            "1e6",
            "123.",
            "1:2",
            "2^3^4",
            "4/0",
            "sqrt(-1)",
            "sum([])",
            "1;exit",
            "[1,2]*[1,2]",
            "mean([3,4]) extra",
            "1+2i",
            "1\\2",
        ] {
            assert!(parse(s).is_err(), "{s}")
        }
    }
    #[test]
    fn bound_recursion() {
        assert!(parse(&format!("{}1", "-".repeat(500))).is_err());
        assert!(parse(&format!("{}0{}", "(".repeat(128), ")".repeat(128))).is_err());
    }
    #[test]
    fn reject_table_errors() {
        for data in [
            r#"{"x":[1,2,3],"y":[4,5]}"#,
            r#"{"x":[1,2,3],"x":[2,3,4],"y":[1,2,3]}"#,
            r#"{"x":[1,2,3],"y":[null,2,3]}"#,
        ] {
            assert!(formula("y ~ x", data).is_err())
        }
    }
    #[test]
    fn formula_terms() {
        let data = r#"{"x":[1,2,3],"y":[9,3,7],"z":[4,3,2]}"#;
        for bad in [
            "y ~ x + x",
            "y ~ .",
            "y ~ x*z*y",
            "y ~ x + y",
            "y ~ x + missing",
            "y ~ factor(z)",
        ] {
            assert!(formula(bad, data).is_err())
        }
        assert!(formula("y ~ x + x:z", data).is_ok());
    }
    #[test]
    fn no_partial_expression() {
        let errors = convert("matlab", Path::new("cases/matlab/reject.m"), None).unwrap_err();
        assert_eq!(errors.len(), 2);
        assert_eq!(errors[1]["line"], 2);
    }
}
