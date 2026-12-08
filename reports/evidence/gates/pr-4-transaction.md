# 2026-12-05 PR #4 事务修复静态门禁

合入的 PR #4 将题录任务、结果及文献处理状态合并提交。2026-12-08 通过 GitHub REST API 只读核对 PR 与两条提交的 `check-runs`。PR 为 `closed`、`merged=true`，合入时间 2026-12-05 20:26:03（北京时间）。[PR #4](https://github.com/liusg649g-sys/Litera/pull/4)

| 版本 | 静态检查 | 运行 |
| --- | --- | --- |
| 修复提交 `36d7cf3a932414501c4f6699b3b56fd1b3ffa6ba` | `gate` 已完成，`success` | [47519147223](https://github.com/liusg649g-sys/Litera/actions/runs/47519147223/job/145671341400) |
| 主干合入 `8a8379f800ac1fd00ee715245d904a672271fcb1` | `gate` 已完成，`success` | [47519624215](https://github.com/liusg649g-sys/Litera/actions/runs/47519624215/job/145672817082) |

工作流执行普通与安全门禁的静态子集。12 月 1 日隔离全量 Make、PR #2 的先红后绿和修复前 MySQL 故障实测继续独立引用。[工作流](../../../.github/workflows/gate.yml) · [门禁批次](../README.md#完整门禁复跑) · [事务报告](../../risk-transaction.md)
