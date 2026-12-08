# 项目报告 · Litera

- 项目：Litera——文献管理、PDF 阅读与 AI 辅助阅读系统
- 成员与分工：
  - 马嘉璐（实现功能：题录异步提取、AI 问答，写`apitest/cases/` 接口用例、七类核查和`Makefile` 两个门禁目标，报告第 2、5 节）
  - 张钧剑（功能实现：文献管理、PDF 阅读器。验收：八类工程规范、四份评审、pip 修复验证、压测与证据，报告第 3、6 节）
  - 刘思果（实现功能：翻译与笔记，做风险与交付——写并发/事务/权限三份三查记录，报告第 4 节）
- 仓库地址：https://github.com/liusg649g-sys/Litera
- 演示视频下载地址：https://disk.pku.edu.cn/link/AAED5C0FC807F24F8F87ADB4747F9AB057
- 使用的 Harness：Trae、Codex
- 支撑记录目录：`reports/`（七类核查、交叉评审、安全自查、依赖基线与高风险三查）
- 提交日期：2026-12-8

## 1 一句话介绍

Litera 面向个人研究者，解决读外文文献时"翻译、批注、回找原文出处分散在多个工具"的问题：上传 PDF 后在同一个阅读器里完成选区翻译、原文定位批注与基于原文片段的问答，每个账号的文献、译文与笔记互不可见。

## 2 AI 用了在哪

全部业务代码与 OpenSpec 规约由 AI 生成；下面列出代码与规约之外的 AI 产出：

| # | 交付物 | 仓库位置 | 本项目的内容与证据 |
|---|---|---|---|
| 1 | 规则文件 | `AGENTS.md`；`docs/standards/README.md` | `AGENTS.md` 全文含第 3 节「AI 生成代码核查清单」：七类核查问题与检查手段、命名与提交约定；详细规范仍由 `docs/standards/1-product.md`～`docs/standards/8-review-specification.md` 维护。 |
| 2 | 接口用例 | `apitest/cases/`（34 条）、`apitest/lib/common.ps1`、`apitest/run_checks.ps1` | 幂等：`apitest/cases/extr-duplicate.ps1` 覆盖重复提交返回 409，`apitest/cases/docs-upload-duplicate-409.ps1` 核对 `DUPLICATE_DOCUMENT`，任务行数的证据见并发三查；跨用户 404：`apitest/cases/sec03-authz-write-404.ps1` 中 A 改 B 的文献返回 404 且标题不变，`apitest/cases/docs-authz-matrix.ps1` 覆盖嵌套资源；非法参数 400：`apitest/cases/x-invalid-param-400.ps1` 断言错误旧密码 `INVALID_CURRENT_PASSWORD`、新旧密码相同 `PASSWORD_UNCHANGED`，Pydantic 字段校验另由 422 反例覆盖。 |
| 3 | 评审记录 | `reports/review-01.md`～`reports/review-04.md` | 独立交叉复现、依赖审计、Origin/CSRF 拒绝判据、上传去重与任务恢复。历史证据、脚本复测与人工确认见第 3 节和[证据索引](reports/evidence/README.md)。 |
| 4 | 高风险三查记录 | `reports/risk-concurrency.md`、`reports/risk-transaction.md`、`reports/risk-authz.md` | 并发：重复提交 + 20 份变体，队列 `completed=32`、`queued=0`，无重复任务行；事务：`create_extraction_job` 到 `persist_extraction` 仅一次 commit，worker 停止/恢复与崩溃恢复均只更新原行；权限：A 访问 B 与不存在 ID 同为 404，无会话 401。 |
| 5 | 压测脚本与报告 | [reports/bench.md](reports/bench.md)、[压测脚本](apitest/bench/documents-list.js)、[复跑入口](apitest/bench/run-documents-list.ps1) | 按 20 VU、60 秒复测文献列表。首测 P95 从 1665.62 ms 降至 407.37 ms，独立复跑从 1588.18 ms 降至 368.26 ms，四轮错误率均为 0%，[原始指标](reports/evidence/k6/)已脱敏归档。原上传门禁为 20 次串行上传，历史 P95 为 0.200 s。 |
| 6 | 验证命令编排 | `Makefile`、`scripts/check_all.ps1`、`scripts/check_security.ps1`、`scripts/check_scenarios.py` | `make check` 运行 SQLite 检查、场景追溯及 Compose 接口用例。`make check-security` 运行 SEC-05/06/07 和 5 条动态反例。脚本以 0/1/2 表示通过、失败、阻塞。Make 对非零配方的封装见[提交前检查说明](apitest/README.md)。 |
| 7 | README | `README.md`、`apitest/README.md` | 环境准备（`backend/.venv`、`backend/requirements-dev.txt`）、启动 Compose、`make check`/`make check-security`、退出码、`apitest/config.local.ps1` 测试账号与报告位置。 |

使用的 Harness：Trae、Codex

七类核查问题与检查手段落在 `AGENTS.md` 第 3 节：

| 类 | 核查问题 | 本项目检查手段 |
|---|---|---|
| 接口入口 | 参数校验、状态码、统一 error 包络是否齐 | 脚本：`apitest/cases` 34 条用例 + 参数断言（未登录 401、跨用户 404、非法参数 400/422） |
| 业务逻辑 | 状态流转与分支是否符合规约场景 | AI 自审：对照 `openspec/changes/*/specs/*/spec.md` 场景 + 脚本：`scripts/check_scenarios.py` 追溯 7 个 change、263 个场景 + 脚本场景用例 |
| 数据库 | 迁移可执行、事务边界、索引是否齐 | `backend/tests/test_migrations_gate.py`（迁移链、重复 head、模型声明索引、回滚拒绝并保留核心行）+ 既有迁移用例 + 单事务 commit 核对（`reports/risk-transaction.md`） |
| 公共函数 | 空值、边界与异常路径是否处理 | 脚本：`backend/tests/` 单元测试 + `pytest-cov` 覆盖率门禁（默认 80%)） |
| 错误处理 | 错误码、重试与降级路径是否完整 | `backend/tests/test_audit_outcomes.py` 核对 success/failed/denied 审计行 + 脚本：故障注入用例（`apitest/cases/extr-manual-retry.ps1`、`apitest/cases/extr-stop-start.ps1`） |
| 安全 | 越权、注入、密钥与依赖 | 脚本：`make check-security`：SEC-05/06/07 + 动态反例 `apitest/cases/sec03-authz-write-404.ps1`、`apitest/cases/inj01-sqli-returns-empty.ps1`～`apitest/cases/inj03-csrf-origin-and-tokens.ps1`、`apitest/cases/qa-injection.ps1` |
| 性能 | N+1、慢语句、重复投递与并发提交 | 脚本：`backend/tests/test_query_performance.py`（50 行列表 ≤12 条 SELECT、单语句 ≤100ms）+ `apitest/cases/extr-p95-concurrency.ps1`（20 次串行上传，P95≤0.5s、MAX≤2.0s）+ [文献列表前后对照及历史门禁数据](reports/bench.md) |

## 3 审核记录

| # | 用什么手段查 | 查了什么 | 怎么判 | 结果 |
|---|---|---|---|---|
| 1 | 历史人工独立复现 | 五个受保护接口、仓库明文密钥 | 五个均为 `401`，扫描零命中 | 历史 Compose 两项复现一致，原记录未署名，复现人无法追溯。[reports/review-01.md](reports/review-01.md) |
| 2 | 脚本依赖扫描 | API、worker 镜像实装 Python 包 | 升级后两镜像同为固定版本，依赖检查、重扫和启动均通过 | 隔离重建将 `pip 25.0.1` 升至 `26.3`，扫描由 12 条（6 个 CVE）降为 0 条，46 项均已检查。[reports/review-02.md](reports/review-02.md) |
| 3 | AI 自审及隔离测试 | Origin、CSRF 拒绝判据 | `403`、对应业务错误码、目标数据保持不变 | 发现旧用例的「非 200」可误收 `422`。收紧回归断言后，在隔离 Compose MySQL 实测通过 9 项。[reports/review-03.md](reports/review-03.md) |
| 4 | AI 自审及隔离测试 | 上传去重、worker 重启后恢复 | 同账号重复上传返回 `409 DUPLICATE_DOCUMENT`。恢复按任务标识和结果行数核验 | 更正迁移和用例引用。11 月 25 日 MySQL 中重复上传后任务、结果各 1 行，启动恢复函数复用原任务。12 月 1 日实际停启用例通过 3 项，具体证据范围见 [review-04](reports/review-04.md)。 |

第 2 项由依赖扫描发现，第 3、4 项由 AI 自审发现。张钧剑核对第 1 项的历史证据和现行入口，确认第 2 项的固定版本修复、第 3 项的三项拒绝断言、第 4 项的账号级去重与恢复证据边界，也确认 [bench.md](reports/bench.md) 的文献列表压测口径。

## 4 高风险三查

- **并发**（脚本）：同一 PDF 连续两次提交 + worker 重试/崩溃恢复两条重复路径，断言 `extraction_jobs` 同 documentId+fileHash 仅一条生效、`extraction_results` 同版本仅一行。结果：第二次提交在 SHA-256 查重阶段即返回 409 `DUPLICATE_DOCUMENT`，不创建第二个任务；20 份变体并发上传队列排空后 `completed=32`、`queued=0`，无重复任务行。记录：`reports/risk-concurrency.md`
- **事务**（脚本 + 代码核对）：停止消费者后提交任务、恢复后是否恰好执行一次；崩溃是否留下无人处理的孤儿任务。结果：`create_extraction_job` → `persist_extraction` → 单次 `db.commit()`（`backend/app/documents.py` L220–L225）；`stop extraction-worker` 期间任务停留 `queued`，`start` 后 1s 内拾取、10s 内 `completed`，结果表仍一行；手工置 `processing` 模拟崩溃后重启，日志 `Recovered 1 interrupted job(s) back to queued` 并完成。边界如实标注：文献行先提交，不变量是"任务存在 ⇒ 结果基础行存在"，投递为 at-least-once 而非严格 exactly-once。记录：`reports/risk-transaction.md`
- **权限**（脚本）：A 账号的会话访问 B 的文献与提取结果，以及无会话访问。结果：跨用户与不存在 ID 返回同一个 404（先按 `user_id` 过滤再取数），无会话一律 401；用例 `apitest/cases/sec03-authz-write-404.ps1` 三条断言常驻。记录：`reports/risk-authz.md`

三条均由脚本复跑，人工只在设计用例时确认"要断言什么"，判据确认后固化成用例。

## 5 门禁与演示

- **验证命令**：`make check` 分类表全部 PASS：单测 472 项通过、10 项跳过，覆盖率 82.89%（门槛 80%）；普通接口 29 绿、0 红、0 跳过。`make check-security` 返回 0：SEC-05/06/07 均通过，SEC-06 为 0 advisories，5 条动态反例全部通过。证据见 `reports/check-all-20261204-113136.log`、`apitest/reports/check-20261204-113925.log`、`reports/check-security-20261204-console.log`。

- **先红后绿证据**：历史依赖审计从 104 条降至 12 条，固定 pip 后独立产物扫描降至 0 条；`reports/evidence/gates/make-check-security.txt` 保留了 qa-injection 的 503 红记录，本轮复跑为绿。

- **准入流程**：AI 初稿 → AI 自审（`docs/standards/` 逐类过）→ 本地脚本门禁（`make check` / `make check-security`）→ 提交 PR，由 GitHub Actions `gate` 复跑静态门禁 → 人工确认（只确认机器判不了的需求意图，并补规则或用例）→ `gate` 作为 required check 通过后合入 `main`

- **门禁拦截验证**：从 `main` 建临时分支 `test-gate`，加入故意失败的断言并提交 `fc73871 test: 测试门禁`，创建 PR [#2](https://github.com/liusg649g-sys/Litera/pull/2)。`gate` 判定 `failure`，PR 的 `mergeable_state` 为 `blocked`，合入被禁止；`main` 仍为 `183aab7 chore: 门禁`，未被测试提交污染。


## 6 复盘

文献列表组装时逐篇查标签，SQL 数量随页面文献数增长。返工改动涉及文献与笔记列表数据加载、数据库迁移和回归测试。文献标签改为按页批量预取，`0013_index_alignment` 同批补齐提取任务与文档块的组合索引。查询回归限制 50 行列表最多 12 条 SELECT，交付批次文献和笔记列表均为 4 条。工时无记录。[改动与压测](reports/bench.md) · [查询回归](backend/tests/test_query_performance.py)

k6 使用 20 VU、60 秒、50 条合成文献。首测 P95 由 **1665.62 ms 降至 407.37 ms（下降 75.5%）**，吞吐由 **15.34 升至 49.58 请求/秒**。独立空库复跑 P95 由 **1588.18 ms 降至 368.26 ms**，吞吐由 17.15 升至 53.27 请求/秒。四轮错误率均为 0%。[四轮原始指标](reports/bench.md#k6-返工前后对比)
