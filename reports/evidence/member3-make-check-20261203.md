# 成员三普通门禁验证（2026-12-03）

- 基线：`596973a`。测试在独立的 Windows Compose 副本中执行，使用专用数据库、PDF 卷及测试账号。
- 测试副本包含两处本地修复：`compose.yaml` 的 MySQL TCP 就绪检查及 worker 启动依赖；`apitest/lib/common.ps1` 的 UTF-8 会话缓存和字面路径检查。这两处改动另行审阅。
- 在隔离副本根目录运行 `make check`，退出码 `0`，输出 `RESULT PASS`。后端单测 484 项通过、1 项跳过，覆盖率 84%。迁移、审计和查询检查通过。
- 动态接口 29 项通过、0 失败、0 跳过。见 [逐用例结果](gateway-dependent-full-cases-20261203.json)。
- 本轮未运行 `make check-security`，无安全门禁退出码。
