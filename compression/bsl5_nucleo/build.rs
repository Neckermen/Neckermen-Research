// Sem data nem identificador sorteado: o mesmo código gera sempre a mesma biblioteca, byte a byte.
fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    if std::env::var("CARGO_CFG_TARGET_ENV").as_deref() == Ok("msvc") {
        println!("cargo:rustc-cdylib-link-arg=/Brepro");
    }
}
