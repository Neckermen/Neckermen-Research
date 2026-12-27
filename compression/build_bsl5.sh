#!/bin/sh
# Compila o núcleo do BSL5 no Linux ou no macOS com o Rust já instalado. Não baixa nada.
set -eu
aqui=$(cd "$(dirname "$0")" && pwd)
alvo=${CARGO_TARGET_DIR:-$(mktemp -d)}
cargo build --release --locked --offline --manifest-path "$aqui/bsl5_nucleo/Cargo.toml" --target-dir "$alvo"
case $(uname) in Darwin) f=libbsl5_nucleo.dylib ;; *) f=libbsl5_nucleo.so ;; esac
cp "$alvo/release/$f" "$aqui/$f"
