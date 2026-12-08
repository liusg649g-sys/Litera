# 高风险三查 · 权限

**2026-12-08 最新复测**　针对 `8a8379f`，以两个独立会话及一个匿名会话访问同一私有文献。详情、待选题录和 PDF 原件的匿名请求均为 `401`；他人和不存在文献均为 `404`，每类响应的业务语义一致，比较排除 `requestId`。越权修改被拒，原文献标题、版本不变。[专项方法与输出](evidence/reviews/mysql-transaction-20261208.md)

**常驻门禁手段与对象**　使用两个测试账号检查文献跨账号读取和写入，另以无会话请求检查私有接口。授权按服务端会话与资源归属判断。

| 检查与判据 | 2026-12-01 隔离复跑 |
| --- | --- |
| 匿名请求受保护接口返回 `401` | `x-401-matrix` 通过 8/8。 |
| 他人文献与不存在的文献均返回 `404`，业务错误码、文案一致，比较时排除请求标识 | `docs-authz-matrix` 通过 5/5，覆盖跨账号读取和写入。 |
| 越权写入被拒绝，目标文献标题不变 | `sec03-authz-write-404` 通过。 |

按[接口说明](../apitest/README.md)使用专用账号和合成文献，在仓库根目录执行：

```powershell
make check
make check-security
```

[普通日志](evidence/gates/model-renewed/make-check.txt) · [安全日志](evidence/gates/model-renewed/make-check-security.txt)

**历史补充**　2026-10-29，跨账号读取题录候选结果返回 `404`，按 05 模块历史验收引用。2026-11-04 的五个匿名 `401` 保留在审核记录，两条证据各有独立的测试范围。[05 验收记录](../openspec/changes/05-metadata-extraction/tasks.md) · [审核 01](review-01.md)
