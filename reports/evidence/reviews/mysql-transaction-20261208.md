# MySQL 题录事务三查复测 · 2026-12-08

在隔离 Compose 项目和新 MySQL 8.4.11 数据库复测 `8a8379f`，迁移为 `0013_index_alignment`。使用合成 PDF 和随机双账号，读取当前后端源码，工作目录与业务库隔离。原有 12 月 5 日失败记录保留为修复前证据。[修复前记录](mysql-upload-20261205.md) · [本轮输出](mysql-transaction-20261208.txt)

| 验证 | 判据与结果 |
| --- | --- |
| 并发上传 | 双请求完成初次查重后同时写入，得 `201 + 409 DUPLICATE_DOCUMENT`。文献、附件、任务、结果、页、块各一行，原 PDF 一份。 |
| 权限 | 对详情、待选题录和 PDF 原件，匿名为 `401`，他人和不存在资源为同业务语义 `404`。越权修改为 `404`，标题及版本不变。 |
| 两处事务故障 | 任务 flush 后、调用方唯一提交前分别注入故障。新会话在提交前只能看到原文献与附件。回滚后保留文献和逐字节一致的原 PDF，四类题录表均无记录，状态为 `not_requested` 且无提取版本。 |
| 手动重试与 Worker | 重试后返回 `queued`，文献进入 `processing`。正常认领、模拟中断回收及再次认领均使用 Worker 实现。完成时任务和文献均为 `completed`，同版本结果一行。Layer 3 使用确定性替身，向量索引触发在该探针内隔离。 |

七项通过，退出 0。首次探针在手动重试后只立即尝试一次认领，断言失败。补齐 Worker 的轮询步骤后通过，原始结果保留首次退出码和通过批次。测试项目已停止，保留专用数据卷。

```powershell
pwsh -NoProfile -File reports/evidence/reviews/run-mysql-transaction.ps1 -ApiImage litera-model-gate-20261201-8-api:latest
```

在仓库根目录运行。该镜像提供适配的 Python 依赖，测试脚本只挂载当前后端源码。[本轮探针](verify-mysql-transaction.py) · [历史探针公共辅助](verify-mysql-upload.py)
