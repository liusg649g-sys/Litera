# Litera 最终交付证据索引

[项目报告](../../report.md) · [交付交接](../handover.md) · [阶段开发档案](../../HANDOFF.md)

## 审核与三查

| 记录 | 可复核材料 |
| --- | --- |
| [审核 01](../review-01.md) · 匿名访问与密钥 | 2026-11-04，`000b364` 的 Compose 与扫描原始摘录。原复现人未署名。 |
| [审核 02](../review-02.md) · 依赖与 PDF 兼容性 | [镜像修复前后清单和扫描](pip/) · [pypdf 定向回归](gates/model-renewed/pdf-targeted.txt) |
| [审核 03](../review-03.md) · CSRF 判据 | [旧断言与 422 摘录](../security-precheck.md) · [强化后 9/9](reviews/inj03-csrf-origin-and-tokens.txt) · [SQLite 回归](reviews/isolated-pytest.txt) |
| [审核 04](../review-04.md) · 去重与恢复 | [上传去重 3/3](reviews/docs-upload-duplicate-409.txt) · [恢复函数输出](reviews/extraction-recovery.txt) |
| [并发](../risk-concurrency.md) · [事务](../risk-transaction.md) | 2026-12-05，隔离 MySQL 探针的[说明](reviews/mysql-upload-20261205.md)和[原始输出](reviews/mysql-upload-20261205.txt)，旧版总计 3/4，退出 1。PR #4 修复后在 `8a8379f` 隔离 MySQL 中通过 7/7。[12 月 8 日复测](reviews/mysql-transaction-20261208.md) |
| [权限](../risk-authz.md) | 12 月 8 日隔离 MySQL 复验匿名、资源归属及越权写入；12 月 1 日全量门禁仍作为历史批次保留。 |
| [关键变更合入前审核](reviews/pre-merge-evidence.md) | 可取得的历史审核材料及尚无具名凭据的范围。 |
| [k6 压测](../bench.md) | `fe3e713 → 21c5a5c`，同一 API 运行时，隔离 MySQL 两组对照。[四轮原始指标](k6/) |

2026-12-01，张钧剑确认四份审核的判据和证据范围，以及文献列表 20 VU、60 秒的压测场景。马嘉璐于 11 月 26 日整体认可交接材料，并提出提交前运行双门禁。具体复核范围以各专项署名为准。

## 完整门禁复跑

| 批次 | 结论 | 归档 |
| --- | --- | --- |
| 12 月 1 日首轮隔离测试 | 双门禁失败。普通门禁出现 PDF 解析兼容与模型链路失败，安全门禁问答反例返回 503。 | [环境](gates/environment.txt) · [普通](gates/make-check.txt) · [安全](gates/make-check-security.txt) · [pypdf 诊断](gates/pypdf-diagnosis.txt) |
| 12 月 1 日适配 pypdf 7.2.0，沿用原网关配置 | 双门禁失败。PDF 专项转绿，向量网关仍返回 429。 | [环境和专项](gates/model-aligned/) · [普通](gates/model-aligned/make-check.txt) · [安全](gates/model-aligned/make-check-security.txt) |
| **12 月 1 日 23:42 隔离全量通过批次** | **双门禁均退出 0。** 481 项单测通过、覆盖率 83.23%，Windows 条件跳过 1 项获 Linux 补测通过。普通接口 29/29，动态安全 5/5。 | [版本和环境](gates/model-renewed/environment.txt) · [普通](gates/model-renewed/make-check.txt) · [安全](gates/model-renewed/make-check-security.txt) · [Linux 补测](gates/model-renewed/linux-posix.txt) · [逐条用例](gates/model-renewed/apitest-cases.json) · [查询指标](gates/model-renewed/query-performance.json) |
| 12 月 2 日 00:10 另一次本地普通检查 | 26 绿、3 红、0 跳过。两条问答返回 503，翻译返回 429。该日志未留存可对齐的镜像版本、网关配置或配套安全结果。 | [脱敏摘录](gates/local-20261202-make-check.txt) |
| 12 月 5 日 GitHub Actions | 同一 PR #2 静态必过门禁失败阻断，移除故意失败断言后通过，取证时 PR 未合并。 | [规则、两次运行和状态](gates/pr-2-closure.md) |

PR #4 修复提交及合入后的主干 `8a8379f` 均获 GitHub Actions 静态门禁通过。[两次 CI 运行](gates/pr-4-transaction.md)。12 月 8 日临时 SQLite 的上传与去重 12 项、故障注入 1 项通过。[定向回归日志](reviews/transaction-regression-20261208.txt)

全量通过批次使用 `b677447` 加当次验收修复、Windows 宿主隔离 SQLite、独立 MySQL 8.4.11 四服务 Compose 及更新后的网关。主干 `eb2fcbc` 纳入静态 CI 与运行编排调整，随后 `8a8379f` 合入事务修复。录屏验证段、静态 CI、完整 Make 及 MySQL 故障专项各按各自批次引用。

复跑按 [Windows CMD 配置](../../README.md#在-windows-cmd-运行提交前检查)与[接口测试环境](../../apitest/README.md)准备隔离服务、专用账号和数据。在仓库根目录运行：

```cmd
make check
make check-security
```

检查 `RESULT`、用例汇总和退出码。GNU Make 的退出码 2 也可能来自配方失败，打开末尾的 `Error N` 核对脚本退出码。普通门禁会生成 `scenario-coverage.md` 和 `query-performance.json`，复跑前保留已有证据。

## 演示录屏

本地《Litera-课程汇报演示-最终版.mp4》经时长测量和抽帧核对，为 **2 分 44 秒**。顺序为开场介绍、约 0:09–0:28 的 Make 验证、约 0:34 起的登录及功能演示。验证段有字幕和快进，两项均展示 `RESULT PASS`。成片依次展示文献导入与管理、题录、PDF 阅读与批注、选区翻译和 AI 问答。

终端显示 11 月 19 日的普通日志批次为 29 绿、0 红、0 跳过，安全画面仍显示 12 条构建期 pip 通报及旧版 INJ-03 判据。12 月 1 日隔离全量通过批次的零通报和强化断言见上表。网盘权限及分享文件与本地成片的对应关系待确认。[演示录屏（北大网盘）](https://disk.pku.edu.cn/link/AAED5C0FC807F24F8F87ADB4747F9AB057)

## 其他复跑入口

- 启动恢复函数的数据库核对使用 [专用 Compose 配置](../../apitest/bench/compose.yaml)和[队列核对脚本](reviews/verify-queue.py)。从专用测试账号首次上传合成 PDF 的响应取文献 ID，按[审核 04](../review-04.md)核对原任务和同版本结果行数。执行前设定对应的隔离项目名与文献 ID，保留专用环境变量。

  ```powershell
  Get-Content -Raw reports/evidence/reviews/verify-queue.py |
    docker compose -p $BenchProject -f apitest/bench/compose.yaml exec -T api python - $DocumentId
  ```

- 依赖扫描的冻结清单、实际镜像与启动身份见[安全基线](../security-baseline.md)和 [pip 原始证据](pip/)和[隔离构建与审计复跑](pip/reproduce.md)。[pypdf 版本核查](gates/pypdf-versions.md)保存历史兼容差异和维护者通报。
