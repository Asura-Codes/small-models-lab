# Creates the Python environment in .venv and installs the packages.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

python -c "import sys; sys.exit(sys.version_info < (3, 12))"
if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 or later is needed.' }

if (-not (Test-Path .venv)) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'The environment could not be created.' }
}
./.venv/Scripts/python.exe -m pip install --quiet --disable-pip-version-check -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'The packages could not be installed.' }

Write-Host 'Ready. Next: ./.venv/Scripts/python.exe -m lab01'
