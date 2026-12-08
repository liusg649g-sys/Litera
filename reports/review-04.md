# 评审记录 · review-04 · 上传幂等与任务恢复

**状态**　上传去重与启动恢复函数已复测。张钧剑于 2026-12-01 确认账号级去重判据和恢复证据范围。

## 手段与检查范围

AI 自审比对[文献/附件模型](../backend/app/models.py)、[任务迁移 0009](../backend/migrations/versions/0009_extraction.py)、[重试迁移 0011](../backend/migrations/versions/0011_extraction_retry_queue.py)、[上传去重脚本](../apitest/cases/docs-upload-duplicate-409.ps1)与[历史并发记录](risk-concurrency.md)。检查同用户上传同一 PDF，以及已有任务在消费者重启后恢复两条路径。

## 判据

- 同账号再次上传相同 PDF 时返回 `409 DUPLICATE_DOCUMENT`，原文献仍可读取。附件哈希唯一约束按 `owner_id + sha256` 生效，另一账号有自己的文献。
- worker 恢复时核对原任务标识与状态，以及对应文献与提取版本的结果行数。提取结果唯一约束见 `0009` 的 `document_id + extraction_version`。上传端点的 `409` 只完成接口层断言。

## 发现与结果

- 旧稿把任务唯一性归因于 `0012`，该迁移实际创建 [audit_logs](../backend/migrations/versions/0012_audit_logs.py)。移除了当前仓库中不存在的恢复脚本引用。现有 [extr-duplicate.ps1](../apitest/cases/extr-duplicate.ps1)未查询任务表，故按接口级证据引用。
- 2026-11-25 在 `b677447` 上复跑 [test_duplicate_including_deleted_and_cross_user](../backend/tests/test_documents.py#L79)所在的四项定向回归。隔离 SQLite 共 4 项通过，退出码 `0`，覆盖本人重复上传被拒绝、另一账号可上传相同 PDF。同日对使用 `21c5a5c` 后端源码的专用 Compose MySQL 8.4.11 执行 [docs-upload-duplicate-409.ps1](../apitest/cases/docs-upload-duplicate-409.ps1)，结果为 `GREEN 3/3`，退出码 `0`。第一次上传 `201`，第二次 `409 DUPLICATE_DOCUMENT`。见 [SQLite 定向回归](evidence/reviews/isolated-pytest.txt)及 [Compose 原始输出](evidence/reviews/docs-upload-duplicate-409.txt)。
- 同一专用 MySQL 环境用另一份合成 PDF 实测，先上传获 `201`，再上传获 `409 DUPLICATE_DOCUMENT`。按该文献核对任务为 1 行、该提取版本结果为 1 行。将这条测试任务置为 `processing`，调用 [worker 启动恢复函数](../backend/app/extraction_worker.py#L176)后回到 `queued`，任务标识、提取版本、重试计数均保持原值，结果仍为 1 行。
- 2026-12-05 的同哈希并发专项得到 `201 + 409`，任务与同版本结果各 1 行。此次未启动 Worker。[MySQL 专项](evidence/reviews/mysql-upload-20261205.md)
- [2026-11-04 的并发](risk-concurrency.md)和[事务](risk-transaction.md)记录了旧版 Compose 实际停启消费者和恢复完成。11 月 25 日专项只核对数据库行和恢复函数。
- 2026-12-01 23:42 通过批次的[普通门禁](evidence/gates/model-renewed/make-check.txt)中，当前隔离 Compose 的 `extr-stop-start` 实际停启 worker，`GREEN 3/3`。停止期间提交返回 `201`，任务保持处理中，启动后无需重提即可完成。同一轮上传去重 `GREEN 3/3`。该用例未核对数据库任务与结果行数。同批次的真实模型用例及配置见[运行环境](evidence/gates/model-renewed/environment.txt)。性能数据见 [bench.md](bench.md)。

复跑命令（先按 [apitest/README.md](../apitest/README.md)配置隔离环境与账号）：

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File apitest/cases/docs-upload-duplicate-409.ps1
~~~

复核任务表时使用专用 Compose MySQL。从测试上传拿到文献 ID，查询该 ID 的 `extraction_jobs`，按其 `version_id` 计数 `extraction_results`，预期各 1 行。启动恢复检查只对专用库的测试行执行。见[恢复输出摘录](evidence/reviews/extraction-recovery.txt)及[测试步骤和版本口径](evidence/README.md)。

## 人工复核

**2026-12-01，张钧剑。** 确认同账号去重、跨账号独立。保留上传脚本的 `409` 和业务错误码断言，采用原任务标识及同版本结果行数复核恢复。2026-11-25 的数据库核对只覆盖启动恢复函数；旧 Compose 进程停启及模型完成按历史版本引用。2026-12-08 MySQL 专项补齐 Worker 中断回收后的行数核对，认领后模拟中断，回收并完成原任务，同版本结果保持一行。Layer 3 使用确定性替身。[旧批次停启结果](evidence/gates/model-renewed/make-check.txt) · [修复后 MySQL 专项](evidence/reviews/mysql-transaction-20261208.md)
