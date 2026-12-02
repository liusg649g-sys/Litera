# Litera

**科研文献智能管理与协作平台**，为《互联网软件开发技术与实践》课程小组项目，采用 OpenSpec 规约驱动开发。英文项目名称及 GitHub 仓库名称：`Litera`。

项目围绕文献管理、PDF 阅读、翻译、笔记、信息提取和 AI 问答组织六个模块，使用 Litera 自有品牌及北大红主题。

## 翻译与笔记：已验收（2026-10-26）

功能3/4及个人模型已完成用户五项验收。包含手动/实时双向翻译、模型设置/安全存储、笔记M:N/自动保存/来源块/搜索/PDF跳页与精确高亮。题录自动提取（05）与 AI 问答（06）已在本仓库实现并通过真实 Compose 环境验证（2026-11-04），全部改动已提交 main。

- [GitHub交付范围、测试与PR方案](docs/delivery/github-delivery.md)
- [Windows/Linux安全部署、主密钥和迁移](docs/delivery/deployment.md)
- [QA/提取与共享模型团队接口](docs/delivery/team-integration.md)
- [本地统一验收历史](docs/development/final-translation-notes-delivery.md)

0007/0008仅增量新增笔记及个人模型表，须联合备份/独立副本验证后由部署者执行；Windows保留DPAPI，Linux可配置独立主密钥文件AES-GCM，无明文回退。真实MySQL、Linux镜像构建及真实QA仍未执行，不与用户界面验收或Mock混淆。

## 工程规范

八类规范按老师顺序整理：[规范索引](docs/standards/README.md)。涵盖产品、后端、安全、测试、部署运维、AI应用、数据、评审与完成定义。长期入口为[AGENTS.md](AGENTS.md)，重复审查使用[规范审查技能](.agents/skills/litera-standards-review/SKILL.md)。

规范中的实现状态以本仓源码为准。AGENTS.md 关于 05/06 尚未接入的说明对应历史快照，当前源码包含题录提取及其独立 worker、AI 问答与 RAG，迁移链已到 0013。验收和门禁结果应按对应版本及环境查阅。

密钥泄露由部署实例持有人按[处置与轮换步骤](docs/standards/3-security.md#机密泄露处置与轮换)处理，不能只删除文件或重生成.env。适用测试/检查入口见[测试规范](docs/standards/4-testing.md)与[评审规范](docs/standards/8-review-specification.md#3-当前可用检查入口)，未合并的脚本不可直接照抄执行。

## 用户与场景

| 用户 | 场景 | 页面/实现边界 |
| --- | --- | --- |
| 访客 | 注册、登录 | /register、/login，两仓已有 |
| 普通用户 | 本人PDF管理、分类检索、手工题录、回收站 | /library，两仓已有 |
| 普通用户 | 阅读/搜索/批注/导出、资料/密码 | /reader/:documentId、/profile，两仓已有 |
| 普通用户 | 选区翻译、M:N笔记/来源定位、个人模型 | 阅读面板及/settings/ai |
| 普通用户 | 上传后自动提取题录、失败重试 | 文献详情页自动回填（异步队列） |
| 普通用户 | 单篇文献 AI 问答、引用跳转 | 阅读页问答面板（RAG + 证据不足拒答） |

本期无管理员/跨用户共享；页面四状态、术语、交互约束见[产品规范](docs/standards/1-product.md)。模型未配置/环境未启用须明确提示。

## 功能范围

- **账号与文献管理**：注册/登录、个人资料与修改密码，PDF导入/原件下载、手工题录编辑、文件夹/标签、筛选检索、最近阅读和回收站。
- **PDF阅读与编辑**：三种阅读视图、缩放/搜索/选区、阅读进度、多标签、13类批注/形状/插入对象，以及带批注PDF导出。导出生成独立文件，保留原始PDF，不承诺第三方软件原生可编辑。
- **翻译与笔记**：选区手动/实时双向翻译，笔记 M:N 关联多篇文献、来源块跳页与精确高亮，个人模型 Key 由本人显式输入并加密保存。
- **题录自动提取**：上传 PDF 后同步执行元数据/正则两层提取并立即返回；LLM 层写入 `extraction_jobs` 队列表，由独立 `extraction-worker` 容器以 `FOR UPDATE SKIP LOCKED` 抢占消费，指数退避重试、崩溃启动恢复，完成后自动回填详情页。
- **AI 文献问答**：基于 document_pages/chunks 的 RAG 检索，答案带页码引用；检索不足时明确拒答（insufficient_evidence）而不编造。
- **不支持**：OCR、加密PDF、跨用户共享及文件夹/批量导入。

具体交付状态、验收边界和历史问题见[开发交接](HANDOFF.md)及[开发记录](docs/development/2026-10-20-delivery.md)。

## Windows PowerShell 本地开发（非 Docker）

使用 Python 3.12、Node.js 和 npm。首次准备依赖时从项目根目录执行。

```powershell
if (!(Test-Path backend/.venv/Scripts/python.exe)) { py -3.12 -m venv backend/.venv }
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Push-Location frontend
npm ci
Pop-Location
```

本地启动器使用 `.cache/local-site` 下的独立 SQLite、PDF 目录及自动生成的会话密钥，启动时升级该 SQLite 的迁移。已有测试数据时，先备份数据库和文件；已有实例时先查状态。本地启动器不读取仓库 `.env`，也不启动独立题录 worker。需要 Compose 配置的环境按下节使用配置模板，在本机填写凭据。

```powershell
.\scripts\local-site.ps1 status
.\scripts\local-site.ps1 start
Invoke-WebRequest http://127.0.0.1:5177/login
Invoke-WebRequest http://127.0.0.1:5177/api/v1/health
# 仅当需要停止本地实例时执行，数据库及 PDF 会保留。
.\scripts\local-site.ps1 stop
```

登录地址为 <http://127.0.0.1:5177/login>。开发测试使用独立账号；本地配置、密钥、SQLite 和上传文件留在本机。

无 Docker 的专项验证从根目录启动。pytest fixture 创建临时 SQLite 与 PDF 目录。

```powershell
Remove-Item Env:TEST_DATABASE_URL -ErrorAction SilentlyContinue
$env:LITERA_DISABLE_DEVELOPER_MODEL = '1'
Push-Location backend
.\.venv\Scripts\python.exe -m pytest -q -rx tests/test_documents.py tests/test_migrations_gate.py
Pop-Location
```

[本轮核查与已知事务失败](reports/risk-transaction.md)附退出码和单独复现命令。完整 `make check` / `make check-security` 使用后文所述的隔离开发栈和专用测试账号，接口检查会写入测试数据；安全门禁会调用 Docker。

### 隔离验收的配置与证据

默认 Compose 项目为 `litera-new`，入口默认使用 8080，`mysql_data` 和 `pdf_data` 随项目命名。并行验收请使用独立项目名、独立环境文件和空闲回环端口；用 Compose override 将 nginx 端口绑定到 `127.0.0.1`。门禁子脚本含直接的 `docker compose` 调用，须让子进程继承相同的项目名、Compose 文件与环境文件，并将 `APITEST_BASE` 指向独立 API。配置专用测试账号，避免回退到其他环境的本机配置。

本轮记录了全新 MySQL 卷首次启动时 API 连接被拒绝，以及后续仅在隔离容器内分阶段启动成功。就绪检查使用 `docker compose ps` 和 `GET /api/v1/health`；首次启动失败时保留日志与卷，先核对对应项目的数据库和 API 就绪状态。[隔离命令和结果](reports/evidence/course-validation-20261202.txt)

## Windows CMD 启动

### 首次启动

以下命令均使用Windows CMD，独立代码块默认从项目根目录执行。前置条件：Docker Desktop已运行且使用Linux容器；安装Python 3.12+用于生成本地配置。仅运行Compose页面不需要宿主机安装Node或MySQL。

在项目根目录执行：

```cmd
python scripts\init_env.py
docker compose up -d --build --wait
```

初始化脚本为 MySQL 与会话生成随机秘密，写入已被忽略的 `.env`，不会覆盖已有文件。首次构建会拉取缺失的基础镜像；后续修改代码后重新执行同一条 Compose 命令更新镜像和服务。API 启动时自动执行 `alembic upgrade head`，无需另建业务表。Compose 共四个服务：db（MySQL）、api（FastAPI）、extraction-worker（题录 LLM 层异步消费者）与 nginx（唯一对外入口）。

访问 [登录页](http://localhost:8080/login) 或 [注册页](http://localhost:8080/register)，自行注册账号。注册成功后需要登录，没有预置演示账号。API 健康检查为 [health](http://localhost:8080/api/v1/health)，接口文档为 [API docs](http://localhost:8080/api/docs)。

### 后续启动与更新

若已有 .env 和数据库卷，无需重新生成配置。启动 Docker Desktop 后，在项目根目录下执行：

```cmd
docker compose up -d --build --wait
```

该命令适用于代码更新后的重新构建与启动。只启动已有镜像、没有代码或配置更新时，可用 `docker compose up -d --wait`。启动完成后访问[登录页](http://localhost:8080/login)。

### 查看日志与停止

查看状态/日志与停止服务：

```cmd
docker compose ps
docker compose logs --tail=100 api
docker compose logs --tail=100 extraction-worker
docker compose logs --tail=100 db
docker compose down
```

`down` 保留 MySQL 和 PDF 命名卷；`down -v` 会删除数据，请勿作为普通重启操作。

## 配置

`MAX_UPLOAD_BYTES`控制单篇上传上限（默认52428800，50 MiB），`PDF_STORAGE_ROOT`控制私有PDF根目录（Compose默认/data/pdfs）。可在已有.env手动追加配置，重建后生效，不需重新生成秘密。容器私有卷挂载路径跟随PDF_STORAGE_ROOT；更改路径前保持同一命名卷并备份。Nginx流式代理，API限制请求流和实际PDF大小，前端从GET /api/v1/library/config读取真实上限。

`.env.example` 提供非秘密默认值，`.env` 保存实际本地配置，不应提交。默认页面端口8080、会话24小时、密码8–128字符、注册/登录每IP合计20次/60秒；当前限流是单API进程内计数。

- `PUBLIC_ORIGIN` 必须与浏览器地址的协议、主机和端口完全一致；默认 `http://localhost:8080`，不加尾部斜线。使用 `127.0.0.1` 或其他端口访问时也须对应修改它。
- 改页面端口时同时改 `APP_PORT` 和 `PUBLIC_ORIGIN`。生产使用 HTTPS，并设置 `APP_ENV=production`、`COOKIE_SECURE=true`；当前Compose未内置生产HTTPS入口。
- `MYSQL_PASSWORD`、`MYSQL_ROOT_PASSWORD`、`SESSION_SECRET` 由脚本生成；MySQL URL使用生成的十六进制密码。已有数据卷时不要直接改数据库密码，MySQL初始化变量不会替已有用户更换密码。
- `IMAGE_REGISTRY` 默认 `public.ecr.aws/docker/library`，使用 Docker Official Images 的公开ECR源；可改为 `docker.io/library`。项目不会修改全局Docker配置。
- MySQL和API仅在Compose网络内，Nginx为唯一对外入口。数据库卷为 `litera_mysql_data`。

## 测试

文献库和阅读器的独立浏览器测试无需Docker。先安装后端虚拟环境依赖、前端依赖和Chromium，再在frontend目录运行`npm run test:library`或`npm run test:reader`。套件使用8001临时SQLite API和5175 Vite，不修改开发数据库。认证UI使用5174，端口占用时可设置`set LITERA_UI_PORT=5176`。产物保存在frontend/test-results对应套件目录，截图不提交。

本地后端测试（独立临时SQLite库，走真实迁移，不触碰开发MySQL数据）：

```cmd
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
set TEST_DATABASE_URL=
.venv\Scripts\python -m pytest -q
```

MySQL版本测试由你在Compose服务启动后手动执行，使用独立 `litera_test` 数据库：

```cmd
docker compose exec -T api python -m pytest -q
```

题录异步队列的三条验收判据与回归用例在 `backend/tests/test_metadata_extraction_async.py`（P95 响应时间、worker 停止不丢任务、重复提交幂等、上传响应 parseStatus 回归）。运行需先把测试 PDF 语料放入 `backend/tests/fixtures/pdfs/`；判据二/三需宿主机 Docker CLI，详见文件头注释。

### 在 Windows CMD 运行提交前检查

**首次配置。** 使用已有开发站点、根目录 `.env` 中的聊天和向量模型配置，以及 `backend/.venv`。GNU Make 需在 PATH 中。Python 使用 3.12。仅在虚拟环境不存在时先执行 `python -m venv backend\.venv`，然后安装开发依赖。

```cmd
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
```

在 [本地注册页](http://localhost:8080/register) 为接口测试注册两个专用账号。复制 `apitest/config.example.ps1` 为 `apitest/config.local.ps1`，在本地填入账号 A、B。用 `docker compose ps` 核对当前 `.env` 指向正在运行的开发项目。

**日常复跑。** 本地 Docker 服务启动后，在仓库根目录的 CMD 直接执行两项检查。

```cmd
make check
make check-security
```

Make 默认请求 `http://localhost:8080/api/v1`。开发站点用其他地址时，在该 CMD 设置 `APITEST_BASE`，与原项目的 `PUBLIC_ORIGIN` 一致并追加 `/api/v1`。接口用例会用专用账号写入测试数据并短暂停启当前项目的 worker，安全检查会在该项目的 API 容器里安装扫描器并访问 PyPI。使用本地开发项目跑检查。

| 类别 | 检查内容 | 实现 |
| --- | --- | --- |
| 接口入口 | 参数校验、状态码、错误返回 | `apitest/cases/` 接口用例 + 断言 |
| 业务逻辑 | 场景与状态流转 | `scripts/check_scenarios.py` 追溯 + apitest 场景用例 |
| 数据库 | 迁移链、重复 head、索引、回滚保护 | `backend/tests/test_migrations_gate.py` |
| 公共函数 | 边界值、空值、分支 | `pytest` 单元测试 + 覆盖率门禁（默认 80%） |
| 错误处理 | 错误码、降级、审计结果 | `test_audit_outcomes.py` + 故障注入用例 |
| 性能 | N+1、慢语句、并发提交 | `test_query_performance.py` + `extr-p95-concurrency` 阈值 |

以 `RESULT`、用例汇总和退出码共同判断结果。PowerShell 配方退出 0 为通过、1 为失败、2 为有未执行项，GNU Make 也可能用 2 表示配方失败。隔离测试先跑，Compose 可达时再跑真实接口用例。汇总落盘 `reports/check-all-*.log`，接口说明见 [apitest/README.md](apitest/README.md)，性能基线见 [reports/bench.md](reports/bench.md)。

测试会清理目标测试库中的数据，运行前须核对实例及数据库隔离；代码校验数据库名并拒绝非litera_test库。初次MySQL初始化会创建测试库；旧卷缺少测试库时见[测试库说明](docs/development/p2-b.md)。SQLite结果不能替代真实MySQL验证。

前端构建、基础测试与浏览器验收（需要 Node 24+；端到端测试需要已启动的服务）：

```cmd
cd frontend
npm ci
npm run build
npm test
npx playwright install chromium
npm run test:e2e
```

真实认证端到端测试（auth-integration）默认访问 `http://localhost:8080`，使用真实API并创建 `e2e-` 前缀验证账号。改变端口时先设置 `set LITERA_URL=http://localhost:新端口`。

## 可选：本地前端热更新

需要 Node 24+，后端仍由用户手动启动的 Compose 服务提供。先将 .env 的 PUBLIC_ORIGIN 改为 `http://localhost:5173`，随后在根目录下执行：

```cmd
docker compose up -d --build --wait
cd frontend
npm ci
npm run dev -- --port 5173 --strictPort
```

用 http://localhost:5173/login 访问，终端保持运行，Ctrl+C 停止。Vite 将 API 转发到8080；可通过 LITERA_API_PROXY 改代理目标。恢复8080页面时还原 PUBLIC_ORIGIN 并手动更新 API 服务。Cookie、CSRF 和 Origin 校验在开发模式同样启用。

## 技术方案与分工

采用 B/S 架构、前后端分离：Vue 3 + TypeScript + Element Plus，FastAPI + SQLAlchemy/Alembic，MySQL，Docker Compose + Nginx。PDF.js 6.4.299用于阅读；pypdf 6.20.1 + ReportLab 4.4.10用于带批注PDF导出。题录提取采用 MySQL 队列表 + 独立 worker 的异步任务与消息队列架构（不引入 Redis/RabbitMQ）；AI 能力经 OpenAI 兼容网关接入，问答为 Embedding + RAG 检索。PyMuPDF仅供隔离开发渲染验证。

| 成员 | 负责模块 |
| --- | --- |
| Jensen Zhang | 文献管理、PDF 阅读与文献编辑 |
| Siguo Liu | 文献翻译、文献笔记 |
| Jialu Ma | 文献信息自动提取、AI 文献智能问答 |

## 仓库与文档

`frontend/` 为前端，`backend/` 为认证、文献管理、翻译笔记、提取与问答后端及迁移（含 extraction_worker 队列消费者），`scripts/` 为本地配置/测试库初始化脚本，`docs/design/` 为总体设计，`docs/development/` 为阶段验收记录，`openspec/changes/` 为六模块规划与实施记录。前后端依赖分别锁定于package-lock.json和requirements.txt。

- [新会话开发交接](HANDOFF.md)
- [六模块总览](openspec/changes/README.md)
- [设计文档索引](docs/design/README.md)
- [阶段开发与验收计划](docs/design/delivery-plan.md)
- [设计决策](docs/design/decisions.md)
- [规划校验记录](docs/design/validation.md)
