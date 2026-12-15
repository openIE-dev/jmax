use jmax_client::{Agg, Array, Op, Table, learn, live_handles};
use std::{error::Error, fs, thread};
fn main() -> Result<(), Box<dyn Error>> {
    assert_eq!(live_handles()?, 0);
    let owned = {
        let raw = fs::read("c.bin")?;
        let values: Vec<_> = raw
            .chunks_exact(8)
            .map(|x| f64::from_le_bytes(x.try_into().unwrap()))
            .collect();
        let a = Array::new(&[2, 2], &values)?;
        let b = a.try_clone()?;
        drop(a);
        assert_eq!(b.shape()?, [2, 2]);
        assert_eq!(b.permute(&[1, 0])?.values()?, [22., 49., 28., 64.]);
        assert_eq!(b.reshape(&[3]).unwrap_err().code, 4);
        let shifted = b.binary(&Array::new(&[2], &[1., 2.])?, Op::Add)?;
        let thread_value = thread::spawn(move || shifted.sum(&[0])?.values())
            .join()
            .unwrap()?;
        assert_eq!(thread_value, [73., 96.]);
        let text = fs::read_to_string("c.json")?;
        let table = Table::parse(&text)?;
        drop(text);
        let power = table.column(1)?;
        assert!(power.values()?[4].is_nan());
        let duplicate = table.try_clone()?;
        drop(table);
        let scaled = power.binary(&Array::new(&[], &[2.])?, Op::Mul)?;
        let expanded = duplicate.append("double_W", &scaled)?;
        assert_eq!(duplicate.column(0).unwrap_err().code, 3);
        let grouped = expanded.group(0, 3, Agg::Sum)?;
        assert_eq!(grouped.column(1)?.values()?, [192., 60., 6.]);
        fs::write("rust-expanded.json", expanded.json()?)?;
        fs::write("rust.json", grouped.json()?)?;
        let message = learn("{}").unwrap_err();
        assert_eq!(message.code, 7);
        fs::write(
            "rust-fit.json",
            learn(&fs::read_to_string("data/logistic.json")?)?,
        )?;
        (grouped.column(1)?.values()?, message, thread_value)
    };
    assert_eq!(live_handles()?, 0);
    assert_eq!(owned.0, [192., 60., 6.]);
    assert!(!owned.1.message.is_empty());
    fs::write(
        "rust.bin",
        owned
            .2
            .iter()
            .flat_map(|x| x.to_le_bytes())
            .collect::<Vec<_>>(),
    )?;
    println!(
        "PASS Rust C input, broadcast 73 96, group 192 60 6, owned errors, thread transfer, 0 live handles"
    );
    Ok(())
}
