param(
    [Parameter(Mandatory=$true)][string]$RuntimeImage,
    [string]$K6Path = 'k6',
    [ValidateRange(1024, 65535)][int]$Port = 18086
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$k6 = (Get-Command $K6Path -CommandType Application).Source
$runId = [Guid]::NewGuid().ToString('N').Substring(0, 10)
$project = "litera-list-bench-$runId"
$runDir = Join-Path $repo ".cache/$project"
[void][IO.Directory]::CreateDirectory($runDir)

$composeArgs = @('-f', (Join-Path $PSScriptRoot 'compose.yaml'), '-p', $project)
$benchScript = Join-Path $PSScriptRoot 'documents-list.js'
$seedScript = Join-Path $PSScriptRoot 'seed_documents.py'
$revisions = @('fe3e713', '21c5a5c')

$env:BENCH_API_IMAGE = $RuntimeImage
$env:BENCH_PORT = $Port.ToString()
$env:BENCH_ORIGIN = "http://127.0.0.1:$Port"
$env:BENCH_EMAIL = 'lesson11-bench@example.com'
$env:BENCH_ACCOUNT_PASSWORD = [Guid]::NewGuid().ToString('N')
$env:BENCH_DB_PASSWORD = [Guid]::NewGuid().ToString('N')
$env:BENCH_DB_ROOT_PASSWORD = [Guid]::NewGuid().ToString('N')
$env:BENCH_SESSION_SECRET = [Guid]::NewGuid().ToString('N')
$env:K6_NO_USAGE_REPORT = 'true'

Push-Location $runDir
try {
    foreach ($revision in $revisions) {
        $sourceDir = Join-Path $runDir $revision
        [void][IO.Directory]::CreateDirectory($sourceDir)
        $archive = Join-Path $sourceDir 'backend.tar'
        git -C $repo archive --format=tar "--output=$archive" $revision backend
        if ($LASTEXITCODE -ne 0) { throw "Could not export $revision" }
        tar.exe -xf $archive -C $sourceDir
        if ($LASTEXITCODE -ne 0) { throw "Could not unpack $revision" }
        $env:BENCH_BACKEND = Join-Path $sourceDir 'backend'

        docker compose @composeArgs up -d --wait --wait-timeout 100
        if ($LASTEXITCODE -ne 0) { throw "Compose failed to start $revision" }

        if ($revision -eq $revisions[0]) {
            $body = @{
                email = $env:BENCH_EMAIL
                password = $env:BENCH_ACCOUNT_PASSWORD
                displayName = 'List benchmark'
            } | ConvertTo-Json -Compress
            $register = @{
                Uri = "$env:BENCH_ORIGIN/api/v1/auth/register"
                Method = 'Post'
                Headers = @{ Origin = $env:BENCH_ORIGIN }
                ContentType = 'application/json'
                Body = $body
                TimeoutSec = 12
            }
            Invoke-RestMethod @register | Out-Null
            Get-Content -LiteralPath $seedScript -Raw | docker compose @composeArgs exec -T api python - $env:BENCH_EMAIL
            if ($LASTEXITCODE -ne 0) { throw 'Could not create benchmark fixtures' }
        }

        Write-Host "Smoke run for $revision"
        Remove-Item Env:BENCH_SUMMARY_PATH -ErrorAction SilentlyContinue
        & $k6 run --quiet --vus 1 --duration 5s $benchScript |
            Tee-Object -FilePath (Join-Path $runDir "$revision-smoke.log")
        if ($LASTEXITCODE -ne 0) { throw "Smoke run failed for $revision" }

        Write-Host "Measuring $revision"
        $env:BENCH_SUMMARY_PATH = Join-Path $runDir "$revision-k6.json"
        & $k6 run --quiet $benchScript |
            Tee-Object -FilePath (Join-Path $runDir "$revision-k6.log")
        if ($LASTEXITCODE -ne 0) { throw "k6 threshold failed for $revision; see $runDir" }
        if (!(Test-Path -LiteralPath $env:BENCH_SUMMARY_PATH)) { throw "Missing k6 summary for $revision" }
    }
    Write-Host "Benchmark summaries saved in $runDir"
} finally {
    if ($env:BENCH_BACKEND) {
        docker compose @composeArgs stop
    }
    Pop-Location
}
