$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$compose = "$root\02_SPARK_PIPELINE\docker-compose.yml"
$py = "$root\.venv\Scripts\python.exe"
function Check { if ($LASTEXITCODE -ne 0) { throw "Echec (code $LASTEXITCODE)" } }
& $py -m streamlit run "$root\01_APPLICATION_GITHUB\app\streamlit_app.py"
