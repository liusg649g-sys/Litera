# 高风险核查 · 并发

**目标与判据**
同一账号同时提交同一 PDF 时，上传接口应只接受一次，另一次返回 409 `DUPLICATE_DOCUMENT`。新会话检查文献、PDF、提取任务和初始结果各一份，任务与结果版本相同。

**步骤与实测**
[test_concurrent_duplicate_single_file](../backend/tests/test_documents.py) 复用登录与上传 fixture。两个独立客户端使用同一测试会话和 CSRF，在屏障后并发发送同样的 PDF，共 2 个请求、1 轮。通过，响应为 201 和 409。数据库精确读取到 1 条 queued 任务和 1 条结果，文献 ID 一致，任务文件哈希等于测试 PDF 的 SHA-256，版本匹配。文献列表与文件目录各一项。

静态定位见 [documents.py](../backend/app/documents.py) 的 `save_upload` 和 [extraction.py](../backend/app/extraction.py) 的 `create_extraction_job`。本轮未验证 MySQL 并发锁行为、worker 重投递或崩溃恢复。旧版连续上传和 worker 恢复证据保留在[审核记录](review-04.md)。

本轮基线为 `57e50a0bf0638a9c975006405c8ee64419b74b67`，分支 `delivery/translation-notes-20261026`，加本地测试补充。2026-12-02 在 Windows、Python 3.12.3、SQLite 3.45.1 下运行。测试使用 FastAPI TestClient、Alembic 初始化的临时 SQLite、临时 PDF 目录、合成 PDF 和测试账号。原 5177 服务及其数据不参与。实际输出和退出码见[本轮证据](evidence/three-risk-checks-20261202.txt)。

从项目根目录打开 PowerShell。

```powershell
Remove-Item Env:TEST_DATABASE_URL -ErrorAction SilentlyContinue
$env:LITERA_DISABLE_DEVELOPER_MODEL = '1'
Set-Location backend
.\.venv\Scripts\python.exe -m pytest -q tests/test_documents.py -k 'concurrent_duplicate_single_file'
```
