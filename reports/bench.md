# 性能实测 · Litera

## k6 返工前后对比

**人工复核 · 2026-12-01，张钧剑。** 确认采用文献列表作为本次个人对照场景，结论适用于这里记录的固定环境、数据规模和负载。两次对照已归档，本轮直接使用四轮原始数据。

2026-11-25 使用 Windows 本机的 k6 2.1.0 和 Docker Desktop 测试 `GET /api/v1/documents?pageSize=50`。Compose 中 MySQL 为 8.4.11，API 通过 loopback 端口访问。两次前后对照使用同一个 API 运行时镜像（本地 `litera-new-api:latest`，镜像 ID `sha256:6718118cb86605255ceb99f121b6d3ce47cd99e47e743280368995b41d410d88`），只读挂载对应版本的后端源码。专用数据库保留同一组 50 条合成文献，每篇带两个标签。独立项目、模型关闭，负载期间只读文献列表。

每轮都先用 1 VU 跑 5 秒确认环境，再以 20 VU 连续运行 60 秒。每个 VU 在收到响应后间隔 100 ms 发起下一次请求。登录在 setup 阶段执行，统计只取列表调用。每次响应都核对 `200` 和 50 条结果，状态或结果形状异常计入错误率，且使 k6 返回非零。

| 对照 | 版本 | MySQL 迁移 | 请求数 | P95 | 吞吐（请求/秒） | 错误率 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 首测 | 返工前 `fe3e713` | `0012_audit_logs` | 939 | 1665.62 ms | 15.34 | 0.00%（0/939） |
| 首测 | 返工后 `21c5a5c` | `0013_index_alignment` | 2998 | 407.37 ms | 49.58 | 0.00%（0/2998） |
| 从空库复跑 | 返工前 `fe3e713` | `0012_audit_logs` | 1043 | 1588.18 ms | 17.15 | 0.00%（0/1043） |
| 从空库复跑 | 返工后 `21c5a5c` | `0013_index_alignment` | 3216 | 368.26 ms | 53.27 | 0.00%（0/3216） |

两次对照的 P95 均下降约 **76%**，吞吐为返工前的 **3.11–3.23 倍**，四轮错误率均为 0%。返工前，列表组装 DTO 时逐文献查询标签。提交 `21c5a5c` 在 [library.py](../backend/app/library.py) 中按当前页文献 ID 批量预取标签，并通过 [0013 迁移](../backend/migrations/versions/0013_index_alignment.py)对齐索引。结果反映该提交所含列表优化与迁移的合计影响。数值适用于本轮固定负载，容量上限和其他接口待独立测量。

### 复跑

需要 Docker Desktop、Git（含两个提交）、Windows PowerShell 和 k6。可复用本地已构建的 Litera API 镜像，也可以在仓库根目录构建一份公共运行时供两轮使用：

```powershell
docker build -t litera-bench-runtime -f backend/Dockerfile backend
powershell -NoProfile -ExecutionPolicy Bypass -File apitest/bench/run-documents-list.ps1 -RuntimeImage litera-bench-runtime
```

如 `k6` 未加入 PATH，给运行命令追加 `-K6Path <k6.exe 的绝对路径>`。若 18086 已使用，追加 `-Port <空闲端口>`。[复跑脚本](../apitest/bench/run-documents-list.ps1)使用 [Compose 配置](../apitest/bench/compose.yaml)，导出两个提交、启动随机命名的专用数据库、[生成合成数据](../apitest/bench/seed_documents.py)、执行 [k6 脚本](../apitest/bench/documents-list.js)。复跑的文本与脱敏 JSON 写入本机 `.cache/litera-list-bench-*/`。执行器使用脚本自己的汇总输出。完成后停止该测试项目，保留专用测试卷供追溯。

### 首测原始指标摘录

```text
fe3e713  document_list_duration p(95)=1665.61836 ms
         document_list_requests count=939 rate=15.34261/s
         document_list_errors rate=0.00%
21c5a5c  document_list_duration p(95)=407.372895 ms
         document_list_requests count=2998 rate=49.582103/s
         document_list_errors rate=0.00%
```

归档 JSON 保留四次正式运行的原始指标、阈值结果和检查计数，已剔除 setup 会话数据。所有正式运行的 k6 退出码均为 `0`。

- 首测：[返工前](evidence/k6/first-before.json)、[返工后](evidence/k6/first-after.json)。
- 从空库复跑：[返工前](evidence/k6/repeat-before.json)、[返工后](evidence/k6/repeat-after.json)。

本次 k6 阈值覆盖错误率为零且有有效请求。列表 P95 和吞吐量为实测对照指标，验收阈值待组内单独确认。历史串行上传仍有其原有阈值。见[版本与适用范围](evidence/README.md)。

## 历史性能门禁 · 2026-11-18

以下为原有 `make check` 的历史数据。上传门禁通过本地 nginx 和 Compose MySQL 运行，SQL 数量门禁使用临时 SQLite。

| 门禁 | 阈值 | 历史实测 | 证据 |
| --- | --- | --- | --- |
| 20 次串行上传提交 P95 | ≤ 0.5 s | 0.200 s | [extr-p95-concurrency.ps1](../apitest/cases/extr-p95-concurrency.ps1) |
| 20 次串行上传提交 MAX | ≤ 2.0 s | 0.203 s | 同上 |
| 300 秒内的本批任务 | 排空 | 0 条仍在处理中，终态含 `completed` 或 `failed` | 同上 |
| 50 行文献列表 SELECT 数 | ≤ 12 | 4 | [query-performance.json](query-performance.json) |
| 50 行笔记列表 SELECT 数 | ≤ 12 | 4 | 同上 |
| 单条 SQL 最大耗时（SQLite） | ≤ 100 ms | 文献 1.47 ms，笔记 0.939 ms | 同上 |

串行上传数据只覆盖上传响应，异步模型执行与 k6 列表压测分别取证。串行上传的返工前数据未留存。

## 2026-12-01 提交前门禁

本轮 `make check` 的查询专项通过，50 行文献和笔记列表各执行 4 条 SELECT。20 次串行上传 `GREEN 4/4`，P95 为 0.175 s，MAX 为 0.204 s，测试批次排空。两项均使用原阈值。见[门禁摘录](evidence/gates/make-check.txt)和[查询指标](evidence/gates/query-performance.json)。这些数值与 11 月 25 日 k6 列表数据的测试场景不同。
