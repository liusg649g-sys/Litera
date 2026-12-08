# 2026-12-05 GitHub 必过门禁闭环

[规则 28724167](https://github.com/liusg649g-sys/Litera/rules/28724167) 为 `main` 启用 `gate` 必过。以下是同一个 [PR #2](https://github.com/liusg649g-sys/Litera/pull/2) 的只读 CLI 状态摘录，PR 的目标始终为 `main`。

| 阶段 | Head | `gate` | 合并状态 |
| --- | --- | --- | --- |
| 修正前 | `fc73871076eeb4068f6c9d718c5f98366a8e27c2` | `FAILURE`，[运行 47279063221](https://github.com/liusg649g-sys/Litera/actions/runs/47279063221) | `BLOCKED`，`OPEN` |
| 移除故意失败断言后 | `13eab7ca9e624f1c560bf2e014295c3c969c64c5` | `SUCCESS`，[运行 47506661899](https://github.com/liusg649g-sys/Litera/actions/runs/47506661899) | `CLEAN`，`OPEN`，`mergedAt=null` |

测试分支通过普通快进推送更新。查询确认远程 `main` 保持 `eb2fcbc342f4ce0c49538790d45478f67ef19704`。取证命令为 `gh pr view 2 -R liusg649g-sys/Litera --json state,headRefOid,mergeStateStatus,baseRefName,mergedAt` 和 `gh pr checks 2 -R liusg649g-sys/Litera --json name,state,bucket,link`。

工作流运行两个脚本的静态子集，完整 Compose 接口和动态安全检查见 [12 月 1 日复跑](../README.md#完整门禁复跑)。本记录覆盖必过检查，人工审核留痕见 [独立核对](../reviews/pre-merge-evidence.md)。
