fn main() {
    println!("cargo:rerun-if-env-changed=JMAX_LIB_DIR");
    let dir = std::env::var_os("JMAX_LIB_DIR")
        .map(std::path::PathBuf::from)
        .unwrap_or_else(|| std::path::PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../lib"));
    println!("cargo:rustc-link-search=native={}", dir.display());
    println!("cargo:rustc-link-lib=dylib=jmax_bridge");
}
