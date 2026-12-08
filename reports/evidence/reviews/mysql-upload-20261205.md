# 2026-12-05 MySQL 上传并发与题录回滚

> 此处是修复前取证，探针依赖旧版的两次内部提交。当前主干的处置与验证边界见[事务三查](../../risk-transaction.md)。

在新建的隔离 Compose 项目 `litera-acceptance-probe-e081be11` 验证。MySQL 8.4.11，迁移 `0013_index_alignment`，应用源码 `57e50a0`，只读挂载。使用新库、合成 PDF、专用测试账号，关闭真实模型，未启动 Worker。运行结束后停止该项目，保留专用测试卷。镜像摘要、探针 SHA-256、计数和退出码见 [输出摘录](mysql-upload-20261205.txt)。

复现历史结果时，在检出 `57e50a0` 的隔离副本中放入同目录的两个取证脚本，从该副本仓库根目录执行 `pwsh -NoProfile -File reports/evidence/reviews/run-mysql-upload.ps1`。需要 Docker Desktop、本地 `mysql:8.4` 与可运行项目依赖的 `litera-new-api:latest`，可用 `-ApiImage` 指定另一已核验的本地镜像。[探针源码](verify-mysql-upload.py)会拒绝既有测试账号或非指定的数据库和存储根。

| 场景 | 实测 |
| --- | --- |
| 同一账号、同一 PDF 两个请求在各自初查后并行写入 | **通过**。`201 + 409 DUPLICATE_DOCUMENT`。文献、附件、任务、同版本结果、页、块各一行，磁盘一个原始 PDF。 |
| 任务 `flush` 后、基础结果写入前故障 | **通过**。文献和 PDF 保留，题录相关行全部回滚。 |
| 基础结果及页、块已 `flush`，首次内部 `commit` 前故障 | **通过**。文献和 PDF 保留，题录相关行全部回滚。 |
| 首次内部 `commit` 后，第二次内部 `commit` 前故障 | **失败**。文献及 PDF 保留，任务、结果、页、块各留一行，任务 `queued`，文献仍为 `not_requested` 且无提取版本。 |

总结果 **3/4，退出 1**。两处内部提交见[旧版持久化函数与题录回填](https://github.com/liusg649g-sys/Litera/blob/57e50a0bf0638a9c975006405c8ee64419b74b67/backend/app/extraction.py#L233-L258)，上传入口随后才设置 `processing`。实测表明故障后页面可能不进入轮询，而数据库里已有可被 Worker 拾取的任务。此次未运行 Worker 验证后续表现。

PR #4 已将题录处理改为由调用方统一提交。旧窗口由上表留证，修复版已在新的单提交边界完成故障注入。[修复后复测](mysql-transaction-20261208.md)
