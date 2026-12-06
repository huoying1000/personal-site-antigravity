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

if ($End) {
    $session = Get-Content -LiteralPath $sessionPath -Raw -ErrorAction Stop | ConvertFrom-Json
    $delta = [long]$session.cFreeBytes - $diskC
    Write-Output "C free: $diskC bytes; D free: $diskD bytes; C delta: $delta bytes"
    if ([Math]::Abs($delta) -gt 50000000) {
        Write-Output 'FAIL C 盘写入超限'
        exit 1
    }
    return
}

$variables = @{
    npm_config_cache = Join-Path $cacheRoot 'npm'
    PLAYWRIGHT_BROWSERS_PATH = Join-Path $cacheRoot 'playwright'
    TEMP = Join-Path $cacheRoot 'tmp'
    TMP = Join-Path $cacheRoot 'tmp'
    PIP_CACHE_DIR = Join-Path $cacheRoot 'pip'
    PYTHONPYCACHEPREFIX = Join-Path $cacheRoot 'pycache'
    V18_BLENDER_TEMP = Join-Path $cacheRoot 'tmp/blender'
    V18_SOURCES = Join-Path $handoffRoot 'v18-sources'
}
foreach ($entry in $variables.GetEnumerator()) {
    [void][System.IO.Directory]::CreateDirectory($entry.Value)
    [Environment]::SetEnvironmentVariable($entry.Key, $entry.Value, 'Process')
}
if (-not $Resume) {
    [ordered]@{
        startedAt = (Get-Date).ToString('o')
        cFreeBytes = $diskC
        dFreeBytes = $diskD
    } | ConvertTo-Json | Set-Content -Encoding utf8 -LiteralPath $sessionPath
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
