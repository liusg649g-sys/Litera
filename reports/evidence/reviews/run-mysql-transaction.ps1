param([string]$ApiImage = 'litera-new-api:latest')

Push-Location (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../../..'))
try {
    $ErrorActionPreference='Stop'
    $prj='litera-acceptance-probe-'+[Guid]::NewGuid().ToString('N').Substring(0,8)
    $env:BENCH_DB_PASSWORD=[Guid]::NewGuid().ToString('N')
    $env:BENCH_DB_ROOT_PASSWORD=[Guid]::NewGuid().ToString('N')
    $env:BENCH_SESSION_SECRET=[Guid]::NewGuid().ToString('N')+[Guid]::NewGuid().ToString('N')
    $env:BENCH_PORT=Get-Random -Minimum 20000 -Maximum 35000
    $env:BENCH_BACKEND=(Resolve-Path -LiteralPath 'backend').Path
    $env:BENCH_API_IMAGE=$ApiImage
    $compose=@('compose','--env-file','.env.example','-p',$prj,'-f','apitest/bench/compose.yaml')
    $file='reports/evidence/reviews/verify-mysql-transaction.py'
    $ref=git rev-parse HEAD
    "PROJECT=$prj SOURCE=$ref PROBE_SHA256=$((Get-FileHash -LiteralPath $file).Hash)"
    docker image inspect $env:BENCH_API_IMAGE --format '{{.Id}}'
    try {
      docker @compose up -d --pull never db
      if($LASTEXITCODE -ne 0){throw 'Isolated DB startup failed'}
      $ready=$false
      foreach($i in 1..45){
        docker @compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysql -h 127.0.0.1 -u "$MYSQL_USER" "$MYSQL_DATABASE" -Nse "SELECT 1"' 2>$null | Out-Null
        if($LASTEXITCODE -eq 0){$ready=$true; break}
        Start-Sleep -Seconds 2
      }
      if(-not $ready){throw 'Isolated MySQL did not reach TCP readiness'}
      docker @compose up -d --pull never --wait --wait-timeout 90 api
      if($LASTEXITCODE -ne 0){docker @compose logs api --tail 18; throw 'Isolated API startup failed'}
      $baseProbe = 'reports/evidence/reviews/verify-mysql-upload.py'
      "BASE_PROBE_SHA256=$((Get-FileHash -LiteralPath $baseProbe).Hash)"
      docker @compose cp $baseProbe 'api:/tmp/litera_upload_probe_base.py'
      if($LASTEXITCODE -ne 0){throw 'Copy of probe helper to isolated API failed'}
      Get-Content -Raw -Encoding UTF8 -LiteralPath $file | docker @compose exec -T -e PYTHONDONTWRITEBYTECODE=1 api python -u - $ref
      $probeExit=$LASTEXITCODE
      "PROBE_EXIT=$probeExit"
      if($probeExit -ne 0){throw 'Isolated test did not pass'}
    } finally {
      docker @compose stop | Out-Null
    }
} finally {
    Pop-Location
}
