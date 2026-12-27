@echo off
rem Compila o nucleo com o Rust ja instalado. Nao baixa nada.
setlocal
set "ALVO=%TEMP%\bsl5-alvo"
cargo build --release --offline --manifest-path "%~dp0bsl5_nucleo\Cargo.toml" --target-dir "%ALVO%" || exit /b 1
copy /y "%ALVO%\release\bsl5_nucleo.dll" "%~dp0bsl5_nucleo.dll" >nul && exit /b 0
echo A biblioteca esta em uso. Feche os programas que usam o BSL5 e tente de novo.
exit /b 1
