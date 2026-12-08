# 高风险三查 · 事务

## 修正与当前证据

PR #4 的 `36d7cf3` 将任务、结果、页、块、版本、回填和 `processing` 状态纳入同一题录事务。原 PDF 与文献行仍先提交。同步提取失败时，上传入口显式回滚题录事务。手动提取路径使用同一持久化函数，由路由统一提交。[修复提交](https://github.com/liusg649g-sys/Litera/commit/36d7cf3a932414501c4f6699b3b56fd1b3ffa6ba) · [上传入口](../backend/app/documents.py) · [题录持久化](../backend/app/extraction.py)

GitHub Actions 的 PR #4 修复提交与合入后主干 `8a8379f` 均通过静态检查。本地临时 SQLite 上，上传与去重批次 12 项通过，含正常上传进入 `processing`；单独执行持久化返回后的故障注入 1 项通过，校验 `not_requested`、无任务和页行。2026-12-08 在 MySQL 8.4.11 补齐修复后复测。任务 flush 后及唯一提交前两处故障均完整回滚题录四表，文献为 `not_requested` 且无提取版本，原 PDF 保留。解除故障后手动提取正常入队，Worker 回收并完成原任务，保持同版本结果一行。Worker 故障恢复用确定性 Layer 3 替身。[MySQL 复测](evidence/reviews/mysql-transaction-20261208.md)[测试](../backend/tests/test_documents.py) · [定向回归日志](evidence/reviews/transaction-regression-20261208.txt) · [CI 证据](evidence/gates/pr-4-transaction.md)

## 修复前 MySQL 故障注入

**手段与对象**　2026-12-05 核对上传入口和 `persist_extraction` 的提交边界，在隔离 MySQL 8.4.11 注入故障。文献和原始 PDF 先提交，题录持久化内部先提交任务与基础结果，再提交题录回填和版本。上传入口随后提交 `processing` 状态。[修复前源码与探针](evidence/reviews/mysql-upload-20261205.md)

**判据**　题录阶段中断后，已上传的文献和原始 PDF 应保留，任务、结果、页、块和轮询状态应一致。每处故障核对数据库行数、任务状态、文献状态与 PDF。

| 注入位置 | 实测 |
| --- | --- |
| 任务 `flush` 后、写入基础结果前 | 通过。文献和 PDF 保留，题录数据全部回滚。 |
| 结果、页和块 `flush` 后、首次内部 `commit` 前 | 通过。文献和 PDF 保留，题录数据全部回滚。 |
| 首次内部 `commit` 后、第二次内部 `commit` 前 | **失败。** 任务、结果、页、块各残留一行。任务为 `queued`，文献仍为 `not_requested` 且无提取版本，前端可能不轮询。 |

旧版第三个注入场景为 PR #4 修复的缺陷。源码 `57e50a0` 与修复前 `eb2fcbc` 的后端内容一致。该探针未启动 Worker。[探针说明](evidence/reviews/mysql-upload-20261205.md) · [原始输出](evidence/reviews/mysql-upload-20261205.txt)

复现旧版记录须按专项说明检出 `57e50a0` 并使用随附的历史探针。修复版探针将第二处故障移到调用方唯一题录提交之前。

**此前的停止与恢复验证**　2026-11-04 的 Compose 实测记录到停 Worker 后任务保持 `queued`，恢复后约 1 秒拾取、10 秒内完成，同版本结果一行。模拟中断时记录到 `Recovered 1 interrupted job(s) back to queued`。该次“单次提交”的判断仅覆盖入口，遗漏了持久化函数内部提交。12 月 1 日隔离全量门禁另有 Worker 停启用例，验证无需重提即可完成。[历史记录](../openspec/changes/05-metadata-extraction/tasks.md#7-异步队列改造追加2026-11-04) · [停启用例](../apitest/cases/extr-stop-start.ps1) · [门禁日志](evidence/gates/model-renewed/make-check.txt)
