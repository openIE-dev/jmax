//! Safe owning interface for ABI 1. Every returned buffer belongs to the caller.
use std::{fmt, ptr};

#[repr(C)]
struct Reply {
    value: u64,
    code: i32,
    message: [u8; 244],
}
const _: () = assert!(std::mem::size_of::<Reply>() == 256);
unsafe extern "C" {
    fn jm_abi() -> u32;
    fn jm_live() -> Reply;
    fn jm_clone(id: u64) -> Reply;
    fn jm_release(id: u64) -> Reply;
    fn jm_array(shape: *const usize, rank: usize, data: *const f64, len: usize) -> Reply;
    fn jm_shape(id: u64, dst: *mut usize, cap: usize) -> Reply;
    fn jm_values(id: u64, dst: *mut f64, cap: usize) -> Reply;
    fn jm_binary(a: u64, b: u64, op: u32) -> Reply;
    fn jm_transform(id: u64, op: u32, args: *const usize, count: usize) -> Reply;
    fn jm_parse(op: u32, data: *const u8, count: usize) -> Reply;
    fn jm_json(id: u64, dst: *mut u8, cap: usize) -> Reply;
    fn jm_column(id: u64, index: usize) -> Reply;
    fn jm_group(id: u64, key: usize, value: usize, op: u32) -> Reply;
    fn jm_append(id: u64, name: *const u8, len: usize, array: u64) -> Reply;
}
#[derive(Debug, PartialEq, Eq)]
pub struct Error {
    pub code: i32,
    pub message: String,
}
impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "JMax error {}: {}", self.code, self.message)
    }
}
impl std::error::Error for Error {}
pub type Result<T> = std::result::Result<T, Error>;
fn check_abi() -> Result<()> {
    if unsafe { jm_abi() } == 1 {
        Ok(())
    } else {
        Err(Error {
            code: 1,
            message: "expected ABI 1".into(),
        })
    }
}
impl Reply {
    fn result(self) -> Result<u64> {
        if self.code == 0 {
            return Ok(self.value);
        }
        let n = self
            .message
            .iter()
            .position(|&v| v == 0)
            .unwrap_or(self.message.len());
        Err(Error {
            code: self.code,
            message: String::from_utf8_lossy(&self.message[..n]).into_owned(),
        })
    }
}
#[derive(Debug)]
struct Handle(u64);
impl Drop for Handle {
    fn drop(&mut self) {
        unsafe { jm_release(self.0) };
    }
}
impl Handle {
    fn new(r: Reply) -> Result<Self> {
        Ok(Self(r.result()?))
    }
    fn retain(&self) -> Result<Self> {
        Self::new(unsafe { jm_clone(self.0) })
    }
    fn copy<T: Default + Copy>(
        &self,
        f: unsafe extern "C" fn(u64, *mut T, usize) -> Reply,
    ) -> Result<Vec<T>> {
        // Both calls borrow this same owner. The output Vec owns its storage.
        let n = unsafe { f(self.0, ptr::null_mut(), 0) }.result()? as usize;
        let mut buffer = vec![T::default(); n];
        unsafe { f(self.0, buffer.as_mut_ptr(), n) }.result()?;
        Ok(buffer)
    }
    fn json(&self) -> Result<String> {
        String::from_utf8(self.copy(jm_json)?).map_err(|e| Error {
            code: 8,
            message: e.to_string(),
        })
    }
}
pub fn live_handles() -> Result<u64> {
    check_abi()?;
    unsafe { jm_live() }.result()
}
#[derive(Debug)]
pub struct Array(Handle);
#[repr(u32)]
pub enum Op {
    Add,
    Sub,
    Mul,
    Div,
    Matmul,
}
impl Array {
    pub fn new(shape: &[usize], values: &[f64]) -> Result<Self> {
        check_abi()?;
        Ok(Self(Handle::new(unsafe {
            jm_array(shape.as_ptr(), shape.len(), values.as_ptr(), values.len())
        })?))
    }
    pub fn try_clone(&self) -> Result<Self> {
        Ok(Self(self.0.retain()?))
    }
    pub fn shape(&self) -> Result<Vec<usize>> {
        self.0.copy(jm_shape)
    }
    pub fn values(&self) -> Result<Vec<f64>> {
        self.0.copy(jm_values)
    }
    pub fn binary(&self, rhs: &Self, op: Op) -> Result<Self> {
        Ok(Self(Handle::new(unsafe {
            jm_binary(self.0.0, rhs.0.0, op as u32)
        })?))
    }
    fn transform(&self, op: u32, args: &[usize]) -> Result<Self> {
        Ok(Self(Handle::new(unsafe {
            jm_transform(self.0.0, op, args.as_ptr(), args.len())
        })?))
    }
    pub fn reshape(&self, shape: &[usize]) -> Result<Self> {
        self.transform(0, shape)
    }
    pub fn permute(&self, axes: &[usize]) -> Result<Self> {
        self.transform(1, axes)
    }
    pub fn sum(&self, axes: &[usize]) -> Result<Self> {
        self.transform(2, axes)
    }
    pub fn mean(&self, axes: &[usize]) -> Result<Self> {
        self.transform(3, axes)
    }
}
#[derive(Debug)]
pub struct Table(Handle);
#[repr(u32)]
pub enum Agg {
    Sum,
    Mean,
    Count,
    Min,
    Max,
    Median,
}
impl Table {
    pub fn parse(text: &str) -> Result<Self> {
        check_abi()?;
        Ok(Self(Handle::new(unsafe {
            jm_parse(0, text.as_ptr(), text.len())
        })?))
    }
    pub fn try_clone(&self) -> Result<Self> {
        Ok(Self(self.0.retain()?))
    }
    pub fn json(&self) -> Result<String> {
        self.0.json()
    }
    pub fn column(&self, index: usize) -> Result<Array> {
        Ok(Array(Handle::new(unsafe { jm_column(self.0.0, index) })?))
    }
    pub fn append(&self, name: &str, vector: &Array) -> Result<Self> {
        Ok(Self(Handle::new(unsafe {
            jm_append(self.0.0, name.as_ptr(), name.len(), vector.0.0)
        })?))
    }
    pub fn group(&self, key: usize, value: usize, op: Agg) -> Result<Self> {
        Ok(Self(Handle::new(unsafe {
            jm_group(self.0.0, key, value, op as u32)
        })?))
    }
}
/// Accepts a Studio learning request in JSON and returns owned JSON.
pub fn learn(text: &str) -> Result<String> {
    check_abi()?;
    Handle::new(unsafe { jm_parse(1, text.as_ptr(), text.len()) })?.json()
}
