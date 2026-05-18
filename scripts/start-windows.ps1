$ErrorActionPreference = "Stop"

$ImageName = "pm-app"
$ContainerName = "pm-app"
$VolumeName = "pm-data"
$Port = "8000"
$EnvArgs = @()

if (Test-Path ".env") {
  $EnvArgs = @("--env-file", ".env")
}

docker build -t $ImageName .

$ExistingContainer = docker ps -a --format "{{.Names}}" | Where-Object { $_ -eq $ContainerName }
if ($ExistingContainer) {
  docker rm -f $ContainerName | Out-Null
}

docker volume create $VolumeName | Out-Null
docker run -d --name $ContainerName -p "${Port}:8000" -v "${VolumeName}:/app/backend/data" @EnvArgs $ImageName | Out-Null

for ($Attempt = 1; $Attempt -le 30; $Attempt++) {
  try {
    Invoke-RestMethod -Uri "http://localhost:$Port/api/health" | Out-Null
    break
  } catch {
    if ($Attempt -eq 30) {
      throw
    }
    Start-Sleep -Seconds 1
  }
}

Write-Host "Project Management MVP running at http://localhost:$Port"
Write-Host "Health check: http://localhost:$Port/api/health"
