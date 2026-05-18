$ErrorActionPreference = "Stop"

$ContainerName = "pm-app"
$ExistingContainer = docker ps -a --format "{{.Names}}" | Where-Object { $_ -eq $ContainerName }

if ($ExistingContainer) {
  docker rm -f $ContainerName | Out-Null
  Write-Host "Stopped $ContainerName"
} else {
  Write-Host "$ContainerName is not running"
}
