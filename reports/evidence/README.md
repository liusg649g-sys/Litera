# 第 11 课 · 个人交付证据

## 版本与适用范围

| 证据 | 源码和环境 | 判据与边界 |
| --- | --- | --- |
| [review-01](../review-01.md) 内的原始摘录 | `000b364`，2026-11-04 的 Compose 和仓库扫描 | 五个匿名请求为 `401`，密钥扫描零命中。历史复现人未署名，无法追溯。 |
| [SQLite 定向回归](reviews/isolated-pytest.txt) | `b677447`，临时 SQLite、合成 PDF、翻译替身 | 拒绝审计、翻译成功及超时审计、资料写入鉴权、同账号去重和跨账号独立。 |
| [INJ-03](reviews/inj03-csrf-origin-and-tokens.txt) 与[上传去重](reviews/docs-upload-duplicate-409.txt) | `21c5a5c` 后端源码，独立 Compose MySQL 8.4.11。INJ-03 使用本工作区的加强断言 | 文献写操作 9/9、上传去重 3/3。 |
| [任务恢复](reviews/extraction-recovery.txt) | 同一独立 MySQL 环境，合成 PDF | 11 月 25 日核对数据行和启动恢复函数。12 月 1 日停启用例独立验证进程行为，真实模型和旧版结论见 [review-04](../review-04.md) 各版本边界。 |
| [k6 四轮结果](../bench.md) | `fe3e713` 为 `21c5a5c` 的父提交。两次使用同一个 API 运行时，分别挂载两版源码，在独立 MySQL 库做前后对照 | 文献列表固定负载的 P95、吞吐与错误率。导出保留原始指标和检查结果，删除测试会话字段。 |
| [pip 修复证据](../review-02.md) | 旧镜像清单与 `b677447` 上应用当前 Dockerfile 补丁后重建的隔离 Compose 镜像 | 镜像实装版本、依赖检查、PyPI 审计和启动。构建补丁没有修改业务源码或迁移。 |
| [2026-12-01 完整门禁](../handover.md#三提交前验证) | `b677447` 加当前验收改动，Windows 本机 SQLite 与独立 MySQL 8.4.11 四服务 Compose | 保留首轮 FAIL、原网关 429 的复跑和更新网关后两项 PASS（退出 0）的完整记录。 |

`b677447` 直接继承 `21c5a5c`，两者的 `backend/` 内容一致，其变更范围是文档、参考资料和阅读器设计说明。k6 的对比版本是 `fe3e713 → 21c5a5c`，差异覆盖该次提交包含的查询优化和索引迁移。pip 镜像使用当前工作区的 Dockerfile，尚无独立修复提交号。可用以下命令核对后台源码关系。

```powershell
git rev-parse 21c5a5c^ b677447^
git diff --stat 21c5a5c b677447 -- backend
```

## 评审与压测复跑入口

- SQLite 的命令、范围和输出见 [isolated-pytest.txt](reviews/isolated-pytest.txt)。
- 文献接口检查按 [apitest/README.md](../../apitest/README.md) 准备隔离环境、测试账号，并将 `APITEST_BASE` 设为该环境实际地址，含 `/api/v1`。命令见 [review-03](../review-03.md) 与 [review-04](../review-04.md)。
- 任务恢复核对使用 [apitest/bench/compose.yaml](../../apitest/bench/compose.yaml) 定义的专用环境，变量配置见其[启动脚本](../../apitest/bench/run-documents-list.ps1)。用测试账号连续上传同一份合成 PDF，在清理之前记下首次上传返回的测试文献 ID。如下命令将[任务核对脚本](reviews/verify-queue.py)通过标准输入传给专用 API 容器。运行前将 `$BenchProject` 设为该**隔离** Compose 项目名，`$DocumentId` 设为该用例文献 ID，并保留专用项目的 Compose 环境变量。脚本还会校验数据库主机、库名和用户名。

  ```powershell
  Get-Content -Raw reports/evidence/reviews/verify-queue.py |
    docker compose -p $BenchProject -f apitest/bench/compose.yaml exec -T api python - $DocumentId
  ```

- k6 的脚本、运行入口和四个正式结果见 [bench.md](../bench.md)。原负载参数沿用。交付前仅以单次无 HTTP 的合成样本检验 JSON 导出，验证会话字段不会写入结果。

## 完整门禁复跑

首轮归档含[环境与启动](gates/environment.txt)、[普通门禁](gates/make-check.txt)、[逐条用例结果](gates/apitest-cases.json)、[安全门禁](gates/make-check-security.txt)、[pypdf 和 Linux 补测](gates/pypdf-diagnosis.txt)及[查询门禁指标](gates/query-performance.json)。

使用 pypdf 7.2.0 和原模型配置的复跑归档含[隔离环境](gates/model-aligned/environment.txt)、[运行依赖清单](gates/model-aligned/runtime-packages.txt)、[PDF 专项](gates/model-aligned/pdf-targeted.txt)、[普通门禁](gates/model-aligned/make-check.txt)、[逐条用例结果](gates/model-aligned/apitest-cases.json)、[安全门禁](gates/model-aligned/make-check-security.txt)、[POSIX 补测](gates/model-aligned/linux-posix.txt)、[查询指标](gates/model-aligned/query-performance.json)及[上游 429 探测](gates/model-aligned/embedding-probe.txt)。该轮两个完整门禁均返回 FAIL，模型链路受网关限制。证据只保留版本、判据、计数、选录输出和退出码。

12 月 1 日 23:42 完成的复跑使用更新网关配置，两项完整门禁均为 PASS、退出 0。归档含[隔离环境](gates/model-renewed/environment.txt)、[运行依赖清单](gates/model-renewed/runtime-packages.txt)、[PDF 专项](gates/model-renewed/pdf-targeted.txt)、[普通门禁](gates/model-renewed/make-check.txt)、[逐条用例结果](gates/model-renewed/apitest-cases.json)、[安全门禁](gates/model-renewed/make-check-security.txt)、[POSIX 补测](gates/model-renewed/linux-posix.txt)及[查询指标](gates/model-renewed/query-performance.json)。

固定 pypdf 前，先看[历史版本及上游通报核查](gates/pypdf-versions.md)。旧的 7.1.1 临时对齐只用于定位回归，当前运行镜像为 7.2.0。默认 PyPI 数据源的零通报应与维护者发布的通报交叉核对。

现在的 Windows CMD 入口使用本地开发项目。按[根 README 的首次配置](../../README.md#在-windows-cmd-运行提交前检查)准备 `backend/.venv` 和两套测试账号，沿用已有 Compose 及模型配置。归档的运行依赖清单用于核对历史结果。需要精确对齐上轮 46 项运行依赖时，可用 `-c reports\evidence\gates\model-renewed\runtime-packages.txt` 为 pip 安装指定该版本清单。

```cmd
make check
make check-security
```

运行前可以用 `docker compose ps` 确认项目，再用 `curl.exe -fsS http://localhost:8080/api/v1/health` 确认入口。完整目标沿用默认覆盖率和用例范围。普通门禁会重新生成 `reports/scenario-coverage.md` 和 `reports/query-performance.json`，从活跃工作区跑之前先保留已有证据。检查 `RESULT`、用例汇总和退出码。GNU Make 的退出码 `2` 还可能是配方失败，配方原始状态见 `Error N`。

## pip 镜像与审计复跑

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

在独立环境中安装固定版本的扫描器并检查导出的清单。首次建立扫描环境需要 PyPI 网络访问。历史与新镜像结果分别使用 [installed-before.txt](pip/installed-before.txt) 及 [installed-after.txt](pip/installed-after.txt)。实际复跑时也可换成上一步导出的清单。退出码 `1` 表示发现通报，`0` 表示对应清单无已知通报。网络失败或跳过项应单独记录。

```powershell
python -m venv .cache/pip-closeout-auditor
$AuditPython = '.cache/pip-closeout-auditor/Scripts/python.exe'
& $AuditPython -m pip install 'pip-audit==2.10.1'
& $AuditPython -m pip_audit --no-deps --disable-pip -s pypi -r reports/evidence/pip/installed-before.txt
& $AuditPython -m pip_audit --no-deps --disable-pip -s pypi -r reports/evidence/pip/installed-after.txt
```

证据目录中的扫描 JSON 保留包名、版本、跳过原因及通报编号、别名和修复版本。构建与启动证据选录可核对的版本、摘要、结果和退出码。公开交付材料使用合成数据，项目和账号口令不随证据分发。

## 第 11 课个人验收核对

| 项目 | 核对状态 | 确认及边界 |
| --- | --- | --- |
| 第 3 节审核记录 | 四条均有手段、对象、判据和结果。02 由扫描发现，03、04 由 AI 自审发现。 | 张钧剑 2026-12-01 确认方案和范围。01 历史复现人无法从现有记录追溯。 |
| 性能压测与第 2 节 | 脚本、复跑入口、四份脱敏指标和 `bench.md` 已齐。第 2 节列出相应 AI 产物、Harness 和七类核查入口。 | 张钧剑确认采用 20 VU、60 秒的文献列表场景。列表 P95 和吞吐尚无门禁阈值，上传和 SQLite 查询门禁各有既有判据。 |
| 第 6 节复盘 | 有具体案例、原因、五个后端文件的可量化改动、历史记录及定向回归。 | 张钧剑核对证据范围。首次发现经过、工时、轮次和是否为代价最大的一次无法从现有记录核实。 |

马嘉璐于 2026-11-26 对交接材料整体反馈“我觉得没啥问题”，建议每次提交前确认两项 Make 检查全绿。提交前操作已记入 [apitest/README.md](../../apitest/README.md)。个人判据复核、组员整体反馈和门禁实测分别记录。

仓库规范核对依据 [S14](../../docs/standards/3-security.md) 的依赖扫描要求、[部署规范 §3 和 §5](../../docs/standards/5-operations.md) 的构建身份与启动检查、[D09](../../docs/standards/7-data-specification.md) 的数据隔离和 [R01、R04、R05、R07](../../docs/standards/8-review-specification.md) 的验收、人工复核与取证要求。接口、业务逻辑、公共函数和错误处理沿用既有源码及定向证据。数据库专项使用隔离 MySQL 验证现有迁移链。依赖产物重新扫描，压测沿用已完成的四轮数据与单次无 HTTP 的证据导出测试。完整安全门禁、前端、系统包、实际模型和生产切换各有独立验证边界。
