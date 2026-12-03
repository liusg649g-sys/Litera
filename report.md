# 项目报告 · Litera · 第 ? 组

- 项目：Litera——文献管理、PDF 阅读与 AI 辅助阅读系统
- 成员与分工：
  - 马嘉璐（实现功能：题录异步提取、AI 问答，写`apitest/cases/` 接口用例、七类核查表和`Makefile` 两个门禁目标）
  - 张钧剑（功能实现：文献管理、PDF 阅读器。验收：八类工程规范、四份评审、pip 修复验证、压测与证据，报告第 3、6 节）
  - 刘思果（实现功能：翻译与笔记，做风险与交付——写并发/事务/权限三份三查记录）
- 仓库地址：`https://github.com/liusg649g-sys/Litera`
- 使用的 Harness：Trae、Codex（本轮评审、压测与交付验证）
- 支撑记录目录：`reports/`（交叉评审、安全自查、依赖基线与高风险三查）
- 演示视频下载地址：`<待填：录屏上传网盘后的分享链接>`
- 提交日期：2026-12-8

## 1 一句话介绍

Litera 面向个人研究者，解决读外文文献时"翻译、批注、回找原文出处分散在多个工具"的问题：上传 PDF 后在同一个阅读器里完成选区翻译、原文定位批注与基于原文片段的问答，每个账号的文献、译文与笔记互不可见。

## 2 AI 用了在哪

全部业务代码与 OpenSpec 规约由 AI 生成；下面列出代码与规约之外的 AI 产出：

| # | 交付物 | 仓库位置 | 本项目的内容与证据 |
|---|---|---|---|
| 1 | 规则文件 | `AGENTS.md`；`docs/standards/README.md` | `AGENTS.md` 全文含第 3 节「AI 生成代码核查清单」：七类核查问题与检查手段、命名与提交约定；详细规范仍由 `docs/standards/1-product.md`～`8-review-specification.md` 维护。 |
| 2 | 接口用例 | `apitest/cases/`（34 条）、`apitest/lib/common.ps1`、`apitest/run_checks.ps1` | 幂等：`extr-duplicate.ps1` 覆盖重复提交返回 409，`docs-upload-duplicate-409.ps1` 核对 `DUPLICATE_DOCUMENT`，任务行数的证据见并发三查；跨用户 404：`sec03-authz-write-404.ps1` 中 A 改 B 的文献返回 404 且标题不变，`docs-authz-matrix.ps1` 覆盖嵌套资源；非法参数 400：`x-invalid-param-400.ps1` 断言错误旧密码 `INVALID_CURRENT_PASSWORD`、新旧密码相同 `PASSWORD_UNCHANGED`，Pydantic 字段校验另由 422 反例覆盖。 |
| 3 | 评审记录 | `reports/review-01.md`～`reports/review-04.md` | 独立交叉复现、依赖审计、Origin/CSRF 拒绝判据、上传去重与任务恢复。历史证据、脚本复测与人工确认见第 3 节和[证据索引](reports/evidence/README.md)。 |
| 4 | 高风险三查记录 | `reports/risk-concurrency.md`、`risk-transaction.md`、`risk-authz.md` | 并发：重复提交 + 20 份变体，队列 `completed=32`、`queued=0`，无重复任务行；事务：`create_extraction_job` 到 `persist_extraction` 仅一次 commit，worker 停止/恢复与崩溃恢复均只更新原行；权限：A 访问 B 与不存在 ID 同为 404，无会话 401。 |
| 5 | 压测脚本与报告 | [reports/bench.md](reports/bench.md)、[压测脚本](apitest/bench/documents-list.js)、[复跑入口](apitest/bench/run-documents-list.ps1) | 按 20 VU、60 秒复测文献列表。首测 P95 从 1665.62 ms 降至 407.37 ms，独立复跑从 1588.18 ms 降至 368.26 ms，四轮错误率均为 0%，[原始指标](reports/evidence/k6/)已脱敏归档。原上传门禁为 20 次串行上传，历史 P95 为 0.200 s。 |
| 6 | 验证命令编排 | `Makefile`、`scripts/check_all.ps1`、`scripts/check_security.ps1`、`scripts/check_scenarios.py` | `make check` 运行 SQLite 检查、场景追溯及 Compose 接口用例。`make check-security` 运行 SEC-05/06/07 和 5 条动态反例。脚本以 0/1/2 表示通过、失败、阻塞。Make 对非零配方的封装见[提交前检查说明](apitest/README.md)。 |
| 7 | README | `README.md`、`apitest/README.md` | 环境准备（`backend/.venv`、`requirements-dev.txt`）、启动 Compose、`make check`/`make check-security`、退出码、`config.local.ps1` 测试账号与报告位置。 |

七类核查问题与检查手段落在 `AGENTS.md` 第 3 节：

| 类 | 核查问题 | 本项目检查手段 |
|---|---|---|
| 接口入口 | 参数校验、状态码、统一 error 包络是否齐 | `apitest/cases` 34 条用例 + 参数断言（未登录 401、跨用户 404、非法参数 400/422） |
| 业务逻辑 | 状态流转与分支是否符合规约场景 | AI 自审对照 `openspec/changes/*/specs/*/spec.md` 场景 + `scripts/check_scenarios.py` 追溯 7 个 change、263 个场景 + 脚本场景用例 |
| 数据库 | 迁移可执行、事务边界、索引是否齐 | `backend/tests/test_migrations_gate.py`（迁移链、重复 head、模型声明索引、回滚拒绝并保留核心行）+ 既有迁移用例 + 单事务 commit 核对（`reports/risk-transaction.md`） |
| 公共函数 | 空值、边界与异常路径是否处理 | `backend/tests/` 单元测试 + `pytest-cov` 覆盖率门禁（默认 80%，最近实测见[提交前验证](reports/handover.md#三提交前验证)） |
| 错误处理 | 错误码、重试与降级路径是否完整 | `test_audit_outcomes.py` 核对 success/failed/denied 审计行 + 故障注入用例（`extr-manual-retry.ps1`、`extr-stop-start.ps1`） |
| 安全 | 越权、注入、密钥与依赖 | `make check-security`：SEC-05/06/07 + 动态反例 `sec03-authz-write-404.ps1`、`inj01`～`inj03`、`qa-injection.ps1` |
| 性能 | N+1、慢语句、重复投递与并发提交 | `test_query_performance.py`（50 行列表 ≤12 条 SELECT、单语句 ≤100ms）+ `extr-p95-concurrency.ps1`（20 次串行上传，P95≤0.5s、MAX≤2.0s）+ [文献列表前后对照及历史门禁数据](reports/bench.md) |

## 3 审核记录

| # | 用什么手段查 | 查了什么 | 怎么判 | 结果 |
|---|---|---|---|---|
| 1 | 历史人工独立复现 | 五个受保护接口、仓库明文密钥 | 五个均为 `401`，扫描零命中 | 历史 Compose 两项复现一致，原记录未署名，复现人无法追溯。[reports/review-01.md](reports/review-01.md) |
| 2 | 脚本依赖扫描 | API、worker 镜像实装 Python 包 | 升级后两镜像同为固定版本，依赖检查、重扫和启动均通过 | 隔离重建将 `pip 25.0.1` 升至 `26.3`，扫描由 12 条（6 个 CVE）降为 0 条，46 项均已检查。[reports/review-02.md](reports/review-02.md) |
| 3 | AI 自审及隔离测试 | Origin、CSRF 拒绝判据 | `403`、对应业务错误码、目标数据保持不变 | 发现旧用例的「非 200」可误收 `422`。收紧回归断言后，在隔离 Compose MySQL 实测通过 9 项。[reports/review-03.md](reports/review-03.md) |
| 4 | AI 自审及隔离测试 | 上传去重、worker 重启后恢复 | 同账号重复上传返回 `409 DUPLICATE_DOCUMENT`。恢复按任务标识和结果行数核验 | 更正迁移和用例引用。11 月 25 日 MySQL 中重复上传后任务、结果各 1 行，启动恢复函数复用原任务。12 月 1 日实际停启用例通过 3 项，具体证据范围见 [review-04](reports/review-04.md)。 |

第 2 项由依赖扫描发现，第 3、4 项由 AI 自审发现。2026-12-01，张钧剑核对第 1 项的历史证据和现行入口，确认第 2 项的固定版本修复、第 3 项的三项拒绝断言、第 4 项的账号级去重与恢复证据边界，也确认 [bench.md](reports/bench.md) 的文献列表压测口径。马嘉璐于 2026-11-26 对交接材料整体反馈“我觉得没啥问题”，建议每次提交前确认 `make check`、`make check-security` 全绿。该建议已写入 [apitest/README.md](apitest/README.md)。

## 4 高风险三查

本轮以 `57e50a0bf0638a9c975006405c8ee64419b74b67` 加本地测试补充运行隔离 SQLite 回归。

- **并发**：同账号两次并发提交相同 PDF，返回 201 和 409，任务及初始结果各 1 行。[并发记录](reports/risk-concurrency.md)
- **事务**：已修复第 5 节原核查记录中的部分写入。上传补偿通过；旧提交窗口及新提交点的故障均整体回滚提取写入，保留原 PDF。重试、重复请求和完成写入版本一致，四表无重复。修复后专项回归 50 项通过。[事务记录](reports/risk-transaction.md)
- **权限**：两个隔离账号验证私有文献详情、题录候选、PDF 原件。越权与不存在资源均返回同语义 404，匿名访问为 401。[权限记录](reports/risk-authz.md)

## 5 门禁与演示

- **修复后回归**：在 `backend` 用临时 SQLite 和 PDF 目录运行 `python -m pytest -q -rx tests/test_documents.py tests/test_migrations_gate.py`，50 项通过，退出 0。修复前的 XFAIL 和退出 1 保留为历史证据。[回归与运行证据](reports/evidence/three-risk-checks-20261202.txt)
- **隔离 HTTP 演示**：临时 Uvicorn 实例在 `127.0.0.1:64660` 接收真实上传，返回 201；详情、候选题录和手动重复请求均返回 200。文献为 `processing`、任务为 `queued`，任务、结果、页、块各一行，均匹配文献版本。临时实例已停止。未运行独立 worker 或外部模型。
- **本轮课程复验**：事务与迁移回归再次通过 50 项，退出 0。[回归输出](reports/evidence/course-offline-tests-20261202.txt)
- **Compose 就绪**：独立项目镜像构建退出 0；新卷首次 `up --wait` 退出 1，API 日志出现 MySQL 连接被拒绝。分阶段重试后 db、API、nginx 健康，回环地址 18083 的登录和健康请求返回 200，MySQL 迁移为 `0013_index_alignment (head)`，镜像内 `pip check` 退出 0。隔离容器已停止，卷保留。[构建、启动与检查](reports/evidence/course-validation-20261202.txt)
- **完整门禁**：本机未找到 Make，两项目标均未运行。依赖自洽检查和专项回归只覆盖各自的验证范围。12 月 1 日完整门禁 PASS 为[历史归档](reports/handover.md#三提交前验证)。当前版本的 worker 消费与恢复、远程 CI、分支保护、课件要求的告警触达、压测复测和录屏未验证或未执行。

- **先红后绿**：历史固定 pip 版本后，独立产物扫描由 12 条降至 0 条。[扫描证据](reports/evidence/pip/)
- **本地服务**：现有 5177 的登录页和健康接口只读探测返回 HTTP 200。该服务未重启，也未部署本次修复。

- **成员三普通门禁复测（2026-12-03）**：隔离副本基于 `596973a`，包含 Compose 就绪和会话缓存修复。`make check` 退出 `0`，`RESULT PASS`，动态接口 29 通过、0 失败、0 跳过。本轮未运行 `make check-security`。[脱敏摘要](reports/evidence/member3-make-check-20261203.md) · [逐用例结果](reports/evidence/gateway-dependent-full-cases-20261203.json)

## 6 复盘

组内暂选的复盘案例是审计日志返工。初版主要在业务成功后写日志，鉴权提前返回和部分模型失败因此漏记。提交 `5c878c5` 调整了请求入口、公共审计、翻译与问答相关的 5 个后端文件。历史 Compose 记录查到 `404` 对应的 `denied` 行，隔离回归验证匿名拒绝、翻译成功、翻译超时各写一条。下次为关键操作预先列出成功、失败、拒绝三种结果，并为实际新增分支补审计断言。

2026-12-01，张钧剑核对上述代码范围和实测证据。原稿提到一次文献写入被拒后无法追溯，具体发现顺序、返工工时、轮次及是否为代价最大的一次，均无法从现有记录核实。当前可量化的返工范围是上述 5 个文件。交稿或汇报时按组内可核实的经过补充。证据见[历史审计记录](reports/security-precheck.md)、[审计用例](backend/tests/test_audit_outcomes.py)和[回归输出](reports/evidence/reviews/isolated-pytest.txt)。
