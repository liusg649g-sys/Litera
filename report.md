# 项目报告 · Litera

**成员与分工**　张钧剑负责文献管理、PDF 阅读与批注、审核及压测。刘思果负责翻译、笔记、个人模型与高风险三查。马嘉璐负责题录提取、AI 问答、接口验收与门禁编排。

**交付入口**　[项目仓库](https://github.com/liusg649g-sys/Litera) · [演示录屏（北大网盘）](https://disk.pku.edu.cn/link/AAED5C0FC807F24F8F87ADB4747F9AB057) · [证据索引](reports/evidence/README.md)

## 1 一句话介绍

Litera 面向科研人员，提供文献管理、题录提取、PDF 阅读、翻译批注与 AI 问答，减少科研阅读中的多工具切换。

## 2 AI 写了什么

Trae、Codex 参与生成业务代码和 [OpenSpec 规约](openspec/changes/)，并编写工程规则与提交约定、接口断言、审核初稿、三查用例及判据、k6 场景与压测报告、验证目标和启动说明。[工程规则](AGENTS.md) · [接口用例](apitest/cases/) · [审核与三查](reports/evidence/README.md#审核与三查) · [k6 脚本](apitest/bench/documents-list.js) · [压测报告](reports/bench.md) · [Makefile](Makefile) · [README](README.md)

[七类工程核查](AGENTS.md#3-ai-生成代码核查清单)覆盖接口入口（参数、状态码和错误包络）、业务逻辑（AI 对照规约与场景测试）、数据库（迁移链、索引与回滚）、公共函数（边界测试与 80% 覆盖率门槛）、错误处理（审计与故障注入）、安全（权限、注入、密钥与依赖）、性能（查询数与响应阈值）。

## 3 审核记录

| 记录 | 手段与结果 |
| --- | --- |
| [01 匿名访问与密钥](reports/review-01.md) | 历史人工复现中五个受保护接口均返回 `401`，密钥扫描零命中。原复现人未署名。 |
| [02 依赖审计](reports/review-02.md) | 扫描发现旧镜像的 pip 通报。固定 pip 版本并重建后，46 个 Python 包的通报记录由 12 条降至 0 条。 |
| [03 CSRF 断言](reports/review-03.md) | AI 自审发现旧断言会将 `422` 判绿，改为要求 `403`、对应业务错误码、标题和版本均不变。隔离 MySQL 复测 9/9。 |
| [04 去重与恢复](reports/review-04.md) | AI 自审更正唯一约束与恢复的取证范围。隔离 MySQL 核对同一文献只有一个任务和一个同版本结果。 |

部分关键变更的具名合入前审核凭据待补核。[合入前审核证据](reports/evidence/reviews/pre-merge-evidence.md)

## 4 高风险三查

- **并发**　最新版本在隔离 MySQL 并发上传同一 PDF，返回 `201 + 409 DUPLICATE_DOCUMENT`，文献、附件、任务及同版本结果各一行，原始 PDF 一份。[并发记录](reports/risk-concurrency.md)
- **事务**　旧版曾复现部分题录残留。PR #4 修复后，隔离 MySQL 的两处故障注入均完整回滚题录，原 PDF 保留，手动重试和 Worker 恢复通过（Layer 3 使用替身）。[事务记录](reports/risk-transaction.md)
- **权限**　详情、题录与原件的匿名访问均为 `401`，他人资源与不存在资源的 `404` 语义一致，越权写入后标题和版本不变。[权限记录](reports/risk-authz.md)

## 5 门禁与演示

在仓库根目录依次执行 `make check`、`make check-security`。2026-12-01 隔离全量复跑均退出 `0`。普通门禁 481 项单测通过、覆盖率 83.23%、接口 29/29，Windows 条件跳过的一项在 Linux 补测通过。安全动态用例 5/5，SEC-05、06、07 均通过。[复跑环境及日志](reports/evidence/README.md#完整门禁复跑) · [环境准备](apitest/README.md)

12 月 5 日，同一 PR #2 的静态必过检查先 `FAILURE / BLOCKED`，移除故意失败断言后为 `SUCCESS / CLEAN`，取证时 PR 未合并。修复事务的 PR #4 与当前主干 `8a8379f` 静态检查均通过。[CI 先红后绿](reports/evidence/gates/pr-2-closure.md) · [PR #4 检查](reports/evidence/gates/pr-4-transaction.md)

本地成片约 2 分 44 秒。开场介绍后，依次展示两条命令及通过结果，再登录演示文献管理、题录、阅读批注、翻译与问答。网盘下载权限与成片一致性待确认。[录屏核对](reports/evidence/README.md#演示录屏)

## 6 最大的一次返工与工程复盘

文献列表组装时逐篇查标签，SQL 数量随页面文献数增长。返工改动涉及文献与笔记列表数据加载、数据库迁移和回归测试。文献标签改为按页批量预取，`0013_index_alignment` 同批补齐提取任务与文档块的组合索引。查询回归限制 50 行列表最多 12 条 SELECT，交付批次文献和笔记列表均为 4 条。工时无记录。[改动与压测](reports/bench.md) · [查询回归](backend/tests/test_query_performance.py)

k6 使用 20 VU、60 秒、50 条合成文献。首测 P95 由 **1665.62 ms 降至 407.37 ms（下降 75.5%）**，吞吐由 **15.34 升至 49.58 请求/秒**。独立空库复跑 P95 由 **1588.18 ms 降至 368.26 ms**，吞吐由 17.15 升至 53.27 请求/秒。四轮错误率均为 0%。[四轮原始指标](reports/bench.md#k6-返工前后对比)

复盘将关联查询数量纳入日常回归，用固定负载复测实际延迟。后续可按目标数据规模制定列表 P95 和吞吐阈值。此案例用于最终汇报，是否为团队代价最大的一次返工待确认。
