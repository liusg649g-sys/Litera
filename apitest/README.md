# apitest/ -- API-level acceptance suite (black-box against the real Compose stack)

每条用例是一个可直接执行的 PowerShell 脚本，内部为三段式（前置条件 → 操作 → 断言），
跑完打印 `CASE <name> GREEN/RED/SKIP`。`make check` 串起全部用例并汇总。

## 前置条件

首次按[根 README](../README.md#在-windows-cmd-运行提交前检查)准备 `backend/.venv` 和本地开发站点的两套测试账号。账号 A、B 写入忽略的 `config.local.ps1`。也可以使用 `APITEST_EMAIL` / `APITEST_PASSWORD` 和 `APITEST_EMAIL_B` / `APITEST_PASSWORD_B`，已有本地文件的对应字段优先。

`docker compose ps` 应显示当前本地开发服务，`curl.exe -fsS http://localhost:8080/api/v1/health` 应返回成功。Make 默认使用这个地址。手动覆盖 `APITEST_BASE` 时，须包含 `/api/v1`，协议、主机和端口应与目标项目的 `PUBLIC_ORIGIN` 一致。依赖扫描及 worker 停启使用当前 Compose 项目。

## 跑法

```cmd
make check
make check-security
```

仅跑一组接口用例时，可以执行 `make check FILTER=docs-*`，隔离测试仍全量。直接调用 PowerShell 接口脚本前，在 CMD 设置 `set "APITEST_BASE=http://localhost:8080/api/v1"`，再执行 `powershell -NoProfile -ExecutionPolicy Bypass -File apitest/run_checks.ps1`。
汇总行 `GREEN n / RED n / SKIP n`；有 RED 退出码为 1。每次跑批写入 `apitest/reports/check-<时间戳>.log`。直接运行时默认 JSON 为 `apitest/reports/last-run.json`，由 `make check` 调用时为 `reports/apitest-<时间戳>.json`。安全反例由 `make check-security` 单独执行。

每次提交前在同一本地开发项目执行两项完整 Make 检查，使用默认 80% 覆盖率门槛，查看 `RESULT`、用例汇总和退出码。两项均返回 0 且适用用例均执行通过后再记录为全绿。FAIL、BLOCKED 和 SKIP 如实留档。GNU Make 在目标失败时可返回 2，脚本实际状态见最后的 `RESULT` 和 Make 的 `Error N`。如从已有工作区复跑，先备份 `reports/scenario-coverage.md` 和 `reports/query-performance.json`，因为普通门禁会生成这两份文件。

## 目录

- `cases/` 用例本体：auth-*（认证）、docs-*（文献）、anno-*（批注）、extr-*（提取/异步队列）、trans-*（翻译与模型）、notes-*（笔记）、qa-*（问答）、x-*（横切矩阵）
- `lib/common.ps1` 登录（含 10 分钟会话缓存避开 20 次/分钟限流）、HTTP 封装、断言、清理
- `lib/fixtures.ps1` fixture 路径、SHA-256 变体生成、队列排空等待
- `fixtures/` 语料：normal.pdf（含 DOI 10.5555/apitest.2026.001 与 zebra-telegraph 特征句）、injection.pdf（SEC-08 注入语料）

## 约定

- 上传的文档用例结束即软删+彻底清除，同一台机器连跑两遍结果一致
- SKIP 是显式声明的缺口（缺凭据、缺 docker CLI、需破坏密钥的场景），不计入红绿
- 断言只比较确定性字段；requestId 等随机值排除在比较之外
