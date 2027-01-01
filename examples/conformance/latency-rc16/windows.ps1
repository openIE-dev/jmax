$ErrorActionPreference = 'Stop'
if (-not [Environment]::Is64BitOperatingSystem) { throw '64-bit Windows required' }
$name = 'jmax-0.1.33-x86_64-pc-windows-msvc'
$base = 'https://github.com/openIE-dev/jmax/releases/download/v0.1.33'
Invoke-WebRequest -UseBasicParsing "$base/$name.zip" -OutFile "$name.zip"
Invoke-WebRequest -UseBasicParsing "$base/$name.zip.sha256" -OutFile "$name.zip.sha256"
$expected = (Get-Content "$name.zip.sha256" -Raw).Split(' ')[0]
if ($expected -ne 'c40610fd139ee44c28d1810edee8edbf6ced7847ecb644b16af75172bf17a8e3' -or
    (Get-FileHash "$name.zip" -Algorithm SHA256).Hash -ne $expected) {
    throw 'Archive mismatch'
}
Expand-Archive "$name.zip" -DestinationPath .
$exe = ".\$name\jmax.exe"
$hash = (Get-FileHash $exe -Algorithm SHA256).Hash
if ($hash -ne '0bdace82c353cf9340c131ce9c8c22bd3a33f3c316f7c7945b67dd849fd29179') { throw 'Executable mismatch' }
$version = & $exe --version
if ($LASTEXITCODE -ne 0 -or "$version" -cne 'jmax 0.1.33') { throw 'Incorrect version' }
@{version=$version; archive=$expected; binary=$hash; os=[Environment]::OSVersion.VersionString} |
    ConvertTo-Json | Set-Content -Encoding ASCII result.json
