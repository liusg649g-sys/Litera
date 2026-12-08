# 高风险三查 · 并发

**本轮结论**　2026-12-08 在最新 `8a8379f` 的隔离 MySQL 8.4.11 重做同账号并发上传。返回 `201 + 409 DUPLICATE_DOCUMENT`；文献、附件、任务、同版本结果、页与块各一行，原始 PDF 仅一份。正常认领和中断回收后，仍只保留同一任务和同版本结果。Layer 3 使用确定性替身。[最新方法和输出](evidence/reviews/mysql-transaction-20261208.md)

**修复前手段与对象**　2026-12-05 在隔离 MySQL 8.4.11（源码 `57e50a0`、迁移 `0013_index_alignment`）运行并发探针。让同一账号的两个上传请求均完成同一 SHA-256 的初次查重，再并行写入。

**判据与结果**　通过。实测 `201 + 409 DUPLICATE_DOCUMENT`。按文献核对文献、附件、提取任务和同版本结果各一行，原始 PDF 一份。重复消费单独取证。[复跑说明](evidence/reviews/mysql-upload-20261205.md) · [原始输出](evidence/reviews/mysql-upload-20261205.txt)

**此前的消费侧验证**　2026-11-04 在 `000b364` 的 Compose 环境，重复上传返回 `409`。模拟 Worker 中断后，原任务从 `processing` 被回收到队列并执行至 `completed`，`attempts=0`，同版本结果仍一行。20 份变体连续上传后队列排空，库中 `completed=32`、`queued=0`。2026-11-25 的隔离 MySQL 又核对了恢复函数保留任务标识、版本和结果行数。[历史实测](../openspec/changes/05-metadata-extraction/tasks.md#7-异步队列改造追加2026-11-04) · [恢复证据与版本边界](review-04.md)

从仓库根目录复跑最新版探针，历史结果仍按旧版专项引用。

```powershell
pwsh -NoProfile -File reports/evidence/reviews/run-mysql-transaction.ps1 -ApiImage litera-model-gate-20261201-8-api:latest
```
