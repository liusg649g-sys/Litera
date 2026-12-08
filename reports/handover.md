# Litera 最终交付交接

最终报告与演示录屏入口见 [report.md](../report.md)。本仓交付基线为 `8a8379f`（PR #4 合入，修正题录事务边界）。七项 OpenSpec change 的实现与验收范围见 [README](../README.md) 和 [证据索引](evidence/README.md)。

## 提交前验证

2026-12-01 的隔离全量通过批次使用 `b677447` 及当次验收修复，修复归档于 `57e50a0`。其后主干增加了静态 CI、启动与门禁编排调整。复核测试结果时以各归档所列版本和环境为准。[完整门禁复跑](evidence/README.md#完整门禁复跑) · [静态 CI 闭环](evidence/gates/pr-2-closure.md) · [最新事务修复门禁](evidence/gates/pr-4-transaction.md)

日常复跑按 [Windows CMD 配置](../README.md#在-windows-cmd-运行提交前检查)和[接口用例说明](../apitest/README.md)准备独立测试账号及数据。接口检查会写入测试数据并短暂停启 Worker。2026-12-02 本机开发环境更新 API 与 Worker 后，8080 健康检查返回 `200`，MySQL 容器、原数据卷及文献数一致。这次环境更新后的两项 Make 仅做 dry-run。同日另一次普通门禁曾出现模型链路用例失败，详见[门禁批次](evidence/README.md#完整门禁复跑)。

题录部分提交已修正，临时 SQLite 与 MySQL 定向回归均通过。修复后两处故障回滚、原 PDF 保留、手动重试与 Worker 恢复均已验证。[最新 MySQL 复测](evidence/reviews/mysql-transaction-20261208.md)

## 待核实事项
- 部分关键变更缺具名合入前审核凭据，11 月 4 日历史人工复现人未署名。组号、网盘下载权限及网盘文件是否为已核对成片、列表 N+1 是否为代价最大的返工，由团队最终审核。[合入前审核证据](evidence/reviews/pre-merge-evidence.md) · [审核 01](review-01.md)
早期交接和阶段验收作为历史查阅，部署操作从当前 README 和隔离环境说明进入。[开发交接档案](../HANDOFF.md) · [部署资料](../docs/delivery/deployment.md)
