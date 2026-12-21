$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$compose = "$root\02_SPARK_PIPELINE\docker-compose.yml"
$py = "$root\.venv\Scripts\python.exe"
function Check { if ($LASTEXITCODE -ne 0) { throw "Echec (code $LASTEXITCODE)" } }
python -m venv "$root\.venv"; Check
& $py -m pip install -r "$root\01_APPLICATION_GITHUB\requirements.txt"; Check
