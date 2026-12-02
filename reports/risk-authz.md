# 高风险核查 · 权限

**目标与判据**
私有文献详情、待选题录及 PDF 原件仅对所有者开放。对普通登录用户，他人的文献 ID 应与不存在的 ID 同为 404，忽略随机顶层 `requestId` 后错误体一致，且不泄露文献 ID、文件名、元数据或 PDF 内容。无会话应为 401。

**步骤与实测**
[test_private_document_and_extraction_hide_resource_existence](../backend/tests/test_documents.py) 建立两个独立普通用户会话，用所有者上传合成 PDF，对详情、提取候选和原件三个入口分别发送四类请求。三组均通过，所有者 200，他人与不存在的资源均为 404，响应语义一致，且不含目标 ID 或私有文件名。匿名请求均为 401。首次运行把 `requestId` 当成嵌套字段，比较失败；改按实际响应的顶层字段处理后复验通过。

静态定位见 [documents.py](../backend/app/documents.py) 和 [extraction.py](../backend/app/extraction.py) 的 `owned_document` 调用。当前 [User 模型](../backend/app/models.py)及产品范围采用账号级隔离，未见班级归属字段。跨班级角色策略、真实 MySQL 环境以及其他写接口本轮未验证。

本轮基线为 `57e50a0bf0638a9c975006405c8ee64419b74b67`，分支 `delivery/translation-notes-20261026`，加本地测试补充。2026-12-02 在 Windows、Python 3.12.3、SQLite 3.45.1 下运行。测试使用 FastAPI TestClient、Alembic 初始化的临时 SQLite、临时 PDF 目录、合成 PDF 和测试账号。原 5177 服务及其数据不参与。实际输出和退出码见[本轮证据](evidence/three-risk-checks-20261202.txt)。

从项目根目录打开 PowerShell。

```powershell
Remove-Item Env:TEST_DATABASE_URL -ErrorAction SilentlyContinue
$env:LITERA_DISABLE_DEVELOPER_MODEL = '1'
Set-Location backend
.\.venv\Scripts\python.exe -m pytest -q tests/test_documents.py -k 'private_document_and_extraction_hide_resource_existence'
```
