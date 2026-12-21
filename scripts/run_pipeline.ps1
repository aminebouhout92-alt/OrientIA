$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$compose = "$root\02_SPARK_PIPELINE\docker-compose.yml"
$py = "$root\.venv\Scripts\python.exe"
function Check { if ($LASTEXITCODE -ne 0) { throw "Echec (code $LASTEXITCODE)" } }
if (-not (Test-Path "$root\03_ML_DATASET_SOURCE\data\raw\students.csv")) { throw "students.csv introuvable" }
docker compose -f $compose exec -T namenode hdfs dfsadmin -safemode wait; Check
docker compose -f $compose exec -T namenode hdfs dfs -mkdir -p /orientia/raw; Check
docker compose -f $compose exec -T namenode hdfs dfs -put -f /dataset/students.csv /orientia/raw/; Check
docker compose -f $compose run --rm pipeline; Check
