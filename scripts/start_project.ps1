$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$compose = "$root\02_SPARK_PIPELINE\docker-compose.yml"
$py = "$root\.venv\Scripts\python.exe"
function Check { if ($LASTEXITCODE -ne 0) { throw "Echec (code $LASTEXITCODE)" } }
docker compose -f $compose up -d --build namenode datanode spark-master spark-worker; Check
