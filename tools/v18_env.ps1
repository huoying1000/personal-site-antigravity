[CmdletBinding(DefaultParameterSetName = 'Start')]
param(
    [Parameter(ParameterSetName = 'End')][switch]$End,
    [Parameter(ParameterSetName = 'Resume')][switch]$Resume
)

$projectRoot = Split-Path $PSScriptRoot -Parent
$handoffRoot = Split-Path $projectRoot -Parent
$cacheRoot = Join-Path $handoffRoot 'website-cache'
$sessionPath = Join-Path $cacheRoot 'tmp/v18_env_session.json'
$diskC = (Get-PSDrive -Name C -ErrorAction Stop).Free
$diskD = (Get-PSDrive -Name D -ErrorAction Stop).Free

$variables = @{
    npm_config_cache = Join-Path $cacheRoot 'npm'
    PLAYWRIGHT_BROWSERS_PATH = Join-Path $cacheRoot 'playwright'
    TEMP = Join-Path $cacheRoot 'tmp'
    TMP = Join-Path $cacheRoot 'tmp'
    TMPDIR = Join-Path $cacheRoot 'tmp'
    PIP_CACHE_DIR = Join-Path $cacheRoot 'pip'
    PYTHONPYCACHEPREFIX = Join-Path $cacheRoot 'pycache'
    V18_BLENDER_TEMP = Join-Path $cacheRoot 'tmp/blender'
    V18_SOURCES = Join-Path $handoffRoot 'v18-sources'
}

function Get-V18TreeBytes([string]$Path) {
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if ($null -eq $item -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) { return [long]0 }
    if (-not $item.PSIsContainer) { return [long]$item.Length }
    $result = [long]0
    foreach ($file in Get-ChildItem -LiteralPath $Path -Force -ErrorAction Stop) {
        if ($file.Attributes -band [IO.FileAttributes]::ReparsePoint) { continue }
        if ($file.PSIsContainer) { $result += Get-V18TreeBytes $file.FullName }
        else { $result += $file.Length }
    }
    return $result
}

if ($End) {
    $session = Get-Content -LiteralPath $sessionPath -Raw -ErrorAction Stop | ConvertFrom-Json
    if ($null -eq $session.cWatchBytes) { throw '请先执行 v18_env.ps1 建立盯防基线。' }
    $redirectOk = $true
    foreach ($entry in $variables.GetEnumerator()) {
        $actual = [Environment]::GetEnvironmentVariable($entry.Key, 'Process')
        if ($actual -notmatch '^[Dd]:[\\/]') {
            Write-Host "FAIL 环境变量未指向 D 盘：$($entry.Key)"
            $redirectOk = $false
        }
    }
    $before = [long]0
    $after = [long]0
    $watchAfter = [ordered]@{}
    foreach ($entry in $session.cWatchBytes.PSObject.Properties) {
        $before += [long]$entry.Value
        $size = Get-V18TreeBytes $entry.Name
        $after += $size
        $watchAfter[$entry.Name] = $size
    }
    $hits = [ordered]@{}
    $tempBytes = [long]0
    if (Test-Path -LiteralPath $session.cTempPath -PathType Container) {
        $started = [datetimeoffset]$session.startedAt
        foreach ($item in Get-ChildItem -LiteralPath $session.cTempPath -Force -ErrorAction Stop) {
            if ($item.CreationTimeUtc -gt $started.UtcDateTime -and $item.Name -match '^(npm-|pw|playwright|vite|node-|pip-|sharp|blender|v18)') {
                $size = Get-V18TreeBytes $item.FullName
                $hits[$item.FullName] = $size
                $tempBytes += $size
            }
        }
    }
    $growth = [Math]::Max([long]0, $after - $before)
    $record = [ordered]@{
        startedAt = $session.startedAt
        cDriveDeltaBytes = $growth
        cDriveFreeDeltaBytes = [long]$session.cFreeBytes - $diskC
        cTempHitBytes = $tempBytes
        envRedirectOk = $redirectOk
        cWatchBytesBefore = $session.cWatchBytes
        cWatchBytesAfter = $watchAfter
        cTempHits = $hits
        cFreeBytes = $diskC
        dFreeBytes = $diskD
    }
    $record | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 -LiteralPath (Join-Path $cacheRoot 'tmp/v18_env_end.json')
    Write-Output "C free: $diskC bytes; D free: $diskD bytes; C free delta: $($record.cDriveFreeDeltaBytes) bytes; C watch growth: $growth bytes; C Temp: $tempBytes bytes; redirect OK: $redirectOk"
    if ($growth -gt 50000000 -or $tempBytes -gt 1000000 -or -not $redirectOk) {
        foreach ($hit in $hits.GetEnumerator()) { Write-Output "$($hit.Key) ($($hit.Value) bytes)" }
        Write-Output 'FAIL C 盘写入超限'
        exit 1
    }
    return
}

if (-not $Resume) {
    $watched = [ordered]@{}
    foreach ($path in @(
        "$env:LOCALAPPDATA/npm-cache", "$env:APPDATA/npm-cache", "$env:LOCALAPPDATA/ms-playwright",
        "$env:LOCALAPPDATA/pip/Cache", "$env:LOCALAPPDATA/node-gyp", "$env:USERPROFILE/.cache", "$env:USERPROFILE/.npm"
    )) {
        $resolved = [IO.Path]::GetFullPath($path)
        $watched[$resolved] = Get-V18TreeBytes $resolved
    }
    [ordered]@{
        startedAt = (Get-Date).ToString('o')
        cFreeBytes = $diskC
        dFreeBytes = $diskD
        cWatchBytes = $watched
        cTempPath = Join-Path $env:LOCALAPPDATA 'Temp'
    } | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 -LiteralPath $sessionPath
}

foreach ($entry in $variables.GetEnumerator()) {
    [void][System.IO.Directory]::CreateDirectory($entry.Value)
    [Environment]::SetEnvironmentVariable($entry.Key, $entry.Value, 'Process')
}
$nodeVersion = (& node --version)
if ($LASTEXITCODE -ne 0 -or $nodeVersion -notmatch '^v(\d+\.\d+\.\d+)' -or [version]$Matches[1] -lt [version]'20.19.0') {
    Write-Error '请安装 Node.js 20.19.0 或更新版本。'
    exit 1
}
$venv = Join-Path $cacheRoot 'venv-v18'
$activate = Join-Path $venv 'Scripts/Activate.ps1'
if (-not (Test-Path -LiteralPath $activate -PathType Leaf)) {
    python -m venv --system-site-packages $venv
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
. $activate

Write-Output "C free: $diskC bytes; D free: $diskD bytes"
Write-Output $nodeVersion
npm --version
python --version
git --version
git -C $projectRoot branch --show-current
git -C $projectRoot rev-parse HEAD
