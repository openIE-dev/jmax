@echo off
setlocal
set "PATH=%CD%\lib;%PATH%"
cl /nologo /std:c11 /W4 /utf-8 /D_CRT_SECURE_NO_WARNINGS /Iinclude tests\client.c /Fe:client.exe /link /LIBPATH:lib jmax_bridge.lib || exit /b 1
client.exe || exit /b 1
cargo run --offline --manifest-path rust\Cargo.toml --example client || exit /b 1
python tests\client.py || exit /b 1
client.exe finish || exit /b 1
