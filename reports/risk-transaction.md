# 高风险核查 · 事务

**目标与判据**

上传主事务失败后不得留下文献或文件。文献和附件已提交后，提取阶段若在发布版本前失败，应保留原文献和 PDF，回滚任务、结果、页、块及版本指针。重试应创建一套完整记录，重复请求应复用当前排队版本。

**根因与修复**

旧版 `persist_extraction` 先提交任务、结果、页、块，再提交文献版本和题录，上传入口另行提交解析状态。历史故障注入在前两次提交之间复现了四表各 1 行、文献版本为空，`--runxfail` 退出 1。

现在 [persist_extraction](../backend/app/extraction.py) 只写入数据并更新文献版本，由上传和手动提取入口共同采用单次提交，包含题录和 `processing` 状态。已保存的原始文献与附件仍独立提交。PDF 读取和解析在提取写事务前完成。当前排队或执行中的任务被复用，已完成的当前版本可按原逻辑重新排队。Layer 3 的结果更新与完成状态仍在模型调用结束后同一次提交。

**步骤与实测**

| 隔离核查 | 结果 |
| --- | --- |
| `test_disk_and_database_failure_compensation` 模拟文件刷盘、发布、数据库 flush 或 commit 失败 | 四例通过。返回 500，列表和文件目录为空，解除故障后重传返回 201。 |
| `test_extraction_enqueue_rolls_back_after_flush[before-version]` 在旧提交窗口对应的题录回写处抛异常 | 通过。故障时任务、结果、页、块均已 flush，各 1 行；结束后新会话查询四表均为 0，文献版本为空，原 PDF 仍可下载。 |
| 同一用例的 `before-commit` 在新的唯一提交点抛异常 | 通过。四表及版本更新全部回滚，原 PDF 保留。 |
| 两种故障后的手动重试和版本复用 | 通过。重新排队、排队期间重复请求、直接调用 Layer 3 完成写入及完成后重新排队均使用同一版本。任务、结果、页、块各 1 行，文献版本一致。 |

基线为 `57e50a0bf0638a9c975006405c8ee64419b74b67`（`delivery/translation-notes-20261026`）加本地修复。Windows、Python 3.12.3、SQLite 3.45.1。FastAPI TestClient 使用隔离账号、临时 SQLite 和 PDF 目录；合成解析结果，关闭开发者模型并替换索引触发。现有 5177 服务只做独立 HTTP 只读检查。

从项目根目录打开 PowerShell 执行。

```powershell
Remove-Item Env:TEST_DATABASE_URL -ErrorAction SilentlyContinue
$env:LITERA_DISABLE_DEVELOPER_MODEL = '1'
Set-Location backend
.\.venv\Scripts\python.exe -m pytest -q -rx tests/test_documents.py tests/test_migrations_gate.py
```

最终 50 项通过，退出 0，已移除原 XFAIL。[命令输出及历史失败](evidence/three-risk-checks-20261202.txt)。真实 MySQL 锁与事务行为、外部模型及独立 worker 消费未验证；历史不一致记录未做补写。
