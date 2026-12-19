param(
    [switch]$CheckOnly,
    [switch]$IncludeElasticsearch
)

$ErrorActionPreference = 'Stop'
$settingsFile = Join-Path $env:APPDATA 'Docker\settings-store.json'
$settings = Get-Content -Raw -LiteralPath $settingsFile | ConvertFrom-Json
$root = $settings.CustomWslDistroDir
if (-not $root -or $root -notmatch '^D:[\\/]') {
    throw 'Expected Docker Desktop CustomWslDistroDir on D:. Check Docker Desktop storage settings.'
}

foreach ($relative in 'disk\docker_data.vhdx', 'main\ext4.vhdx') {
    $disk = Get-Item -LiteralPath (Join-Path $root $relative)
    for ($item = $disk; $null -ne $item; ) {
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
            throw "Cannot verify storage through a junction or link: $($item.FullName)"
        }
        if ($item -is [IO.FileInfo]) { $item = $item.Directory } else { $item = $item.Parent }
    }
    Write-Output "Verified disk: $($disk.FullName)"
}

$endpoint = docker context inspect desktop-linux --format '{{.Endpoints.docker.Host}}'
if ($LASTEXITCODE -ne 0 -or $endpoint -ne 'npipe:////./pipe/dockerDesktopLinuxEngine') {
    throw 'Expected the local Docker Desktop Linux engine.'
}
$composeFile = Join-Path $PSScriptRoot 'docker-compose.yml'
docker --context desktop-linux compose -f $composeFile config --quiet
if ($LASTEXITCODE -ne 0) { throw 'Invalid Compose configuration.' }
if ($CheckOnly) { return }

$services = @('postgres')
if ($IncludeElasticsearch) { $services += 'elasticsearch' }
docker --context desktop-linux compose -f $composeFile up -d @services
if ($LASTEXITCODE -ne 0) { throw 'Compose startup failed.' }
