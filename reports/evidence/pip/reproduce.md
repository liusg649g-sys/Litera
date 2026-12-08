# pip 镜像与审计复跑

在新开的 PowerShell 从仓库根目录运行。项目名每次随机生成，MySQL 和 PDF 使用独立的项目卷。只启动后端三项服务，保留项目卷供核对，结束后停止该项目。

```powershell
$Project = 'litera-pip-closeout-' + [Guid]::NewGuid().ToString('N').Substring(0,8)
$Dir = Join-Path $PWD ".cache/$Project"
New-Item -ItemType Directory -Path $Dir | Out-Null
$EnvFile = Join-Path $Dir '.env'
$vars = @{
  SESSION_SECRET = [Guid]::NewGuid().ToString('N') + [Guid]::NewGuid().ToString('N')
  MYSQL_PASSWORD = [Guid]::NewGuid().ToString('N')
  MYSQL_ROOT_PASSWORD = [Guid]::NewGuid().ToString('N')
  APP_ENV = 'test'
  LITERA_DISABLE_DEVELOPER_MODEL = '1'
  USER_MODELS_ENABLED = 'false'
  AI_MODEL_VERIFIED = 'false'
  AI_EMBEDDING_MODEL_VERIFIED = 'false'
  AI_API_KEY = ''
  AI_EMBEDDING_API_KEY = ''
  TRANSLATION_API_KEY = ''
  PDF_STORAGE_ROOT = '/data/pdfs'
}
$vars.GetEnumerator() | ForEach-Object { "$($_.Key)=$($_.Value)" } |
  Set-Content -LiteralPath $EnvFile -Encoding ascii
foreach ($name in $vars.Keys) {
  if ($vars[$name]) { Set-Item -Path "Env:$name" -Value $vars[$name] }
  else { Remove-Item -Path "Env:$name" -ErrorAction SilentlyContinue }
}
$Compose = @('-p', $Project, '--env-file', $EnvFile, '-f', 'compose.yaml')
$Base = 'public.ecr.aws/docker/library/python@sha256:4a68d3169325c47e1bafbb86425220f03fbdff6f079a419e8d39407183288217'
docker compose @Compose build --build-arg "PYTHON_IMAGE=$Base" api extraction-worker
if ($LASTEXITCODE) { throw 'Build failed' }
try {
  docker compose @Compose up -d --no-build db
  if ($LASTEXITCODE) { throw 'MySQL startup failed' }
  $dbProbe = @'
MYSQL_PWD="$MYSQL_PASSWORD" mysql --protocol=TCP -h 127.0.0.1 -u litera -D litera -Nse 'SELECT 1' 2>/dev/null
'@
  $ready = $false
  for ($attempt = 0; $attempt -lt 45; $attempt++) {
    $probeResult = $dbProbe | docker compose @Compose exec -T db sh
    if ($LASTEXITCODE -eq 0 -and "$probeResult".Trim() -eq '1') { $ready = $true; break }
    Start-Sleep -Seconds 2
  }
  if (!$ready) { throw 'MySQL TCP query did not become ready' }
  foreach ($service in 'api', 'extraction-worker') {
    docker compose @Compose up -d --no-build --wait $service
    if ($LASTEXITCODE) { throw "Startup failed for $service" }
  }
  foreach ($service in 'api', 'extraction-worker') {
    docker compose @Compose exec -T $service python -m pip --version
    if ($LASTEXITCODE) { throw "pip version check failed for $service" }
    docker compose @Compose exec -T $service python -m pip check
    if ($LASTEXITCODE) { throw "pip check failed for $service" }
    docker compose @Compose exec -T $service python -m pip list --format=freeze |
      Set-Content -LiteralPath (Join-Path $Dir "$service-installed.txt") -Encoding ascii
    if ($LASTEXITCODE) { throw "inventory failed for $service" }
  }
  @'
from urllib.request import urlopen
with urlopen("http://127.0.0.1:8000/api/v1/health", timeout=5) as response:
    assert response.status == 200
    print(response.status, response.read().decode())
'@ | docker compose @Compose exec -T api python -
  if ($LASTEXITCODE) { throw 'API health check failed' }
  $workerStart = docker compose @Compose logs --no-color extraction-worker | Select-String 'starting; polling'
  if ($LASTEXITCODE -or !$workerStart) { throw 'Worker polling startup evidence missing' }
  $workerStart
} finally {
  docker compose @Compose stop db api extraction-worker
}
```

在独立环境中安装固定版本的扫描器并检查导出的清单。首次建立扫描环境需要 PyPI 网络访问。历史与新镜像结果分别使用 [installed-before.txt](installed-before.txt) 及 [installed-after.txt](installed-after.txt)。实际复跑时也可换成上一步导出的清单。退出码 `1` 表示发现通报，`0` 表示对应清单无已知通报。网络失败或跳过项应单独记录。

```powershell
python -m venv .cache/pip-closeout-auditor
$AuditPython = '.cache/pip-closeout-auditor/Scripts/python.exe'
& $AuditPython -m pip install 'pip-audit==2.10.1'
& $AuditPython -m pip_audit --no-deps --disable-pip -s pypi -r reports/evidence/pip/installed-before.txt
& $AuditPython -m pip_audit --no-deps --disable-pip -s pypi -r reports/evidence/pip/installed-after.txt
```

证据目录中的扫描 JSON 保留包名、版本、跳过原因及通报编号、别名和修复版本。构建与启动证据选录可核对的版本、摘要、结果和退出码。公开交付材料使用合成数据，项目和账号口令不随证据分发。
