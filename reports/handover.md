# Litera 第 11 课验收交接

交接人：张钧剑 · 2026-12-01。基线为 `main` 的 `b677447` 加本次验收工作区改动。

**验收状态**　pypdf 7.2.0 兼容修复已验证。12 月 1 日 23:42，使用更新的网关配置在隔离环境完成两项 Make，均返回 PASS、退出码 0。个人验收材料和证据已齐，暂未提交。

## 一、本人已完成的工作

- 四份审核记录已整理完毕。[01](review-01.md)核对历史匿名请求和密钥扫描，[02](review-02.md)记录依赖扫描及 pip 修复，[03](review-03.md)收紧 CSRF 拒绝判据，[04](review-04.md)确认账号级去重并标注恢复证据的适用版本。
- API 与 worker 的 Dockerfile 固定 `pip==26.3` 并校验 wheel 哈希。11 月 25 日隔离镜像启动和 `pip check` 均通过，实装包独立扫描由 12 条（6 个 CVE）降为 0 条，46 项均扫描。生产部署情况按环境另查。[依赖基线](security-baseline.md)
- 张钧剑确认保留 pypdf 7.2.0。两份依赖文件同步固定版本，PDF 提取只适配回调中省略的换行，原同页、同列和位置判据沿用。PDF、翻译及摘录回执专项使用原用例通过 20 项。[兼容性复核](review-02.md#2026-12-01-pypdf-兼容性复核)
- 文献列表 k6 两组前后对照已归档，20 VU、60 秒。P95 分别由 1665.62 降至 407.37 ms、由 1588.18 降至 368.26 ms，四轮错误率均为 0%。本轮沿用原始数据，结论限定在本次测试条件。[压测记录](bench.md)
- [项目报告第 3、6 节](../report.md)已整理，第 2 节同步个人产物及证据路径，第 5 节链接本轮门禁。张钧剑 12 月 1 日确认各项判据和证据口径。11 月 4 日历史独立复现人未署名，复盘案例首次发现经过及返工工时、轮次无法从现有记录核实。马嘉璐 11 月 26 日整体认可交接材料，并提出每次提交前跑两项 Make 检查。各方确认范围见[证据索引](evidence/README.md#第-11-课个人验收核对)。

## 二、新增及修改文件清单

本次验收增量为 17 个修改、44 个新增。历史 ZIP 不计入交付清单。

| 类别 | 路径 | 类型与用途 |
| --- | --- | --- |
| 报告文档 | [report.md](../report.md) | 修改。负责第 3、6 节，同步第 2、5 节相关证据。 |
| 报告文档 | [review-01.md](review-01.md)、[review-02.md](review-02.md)、[review-03.md](review-03.md)、[review-04.md](review-04.md) | 修改。补齐判据、版本和人工复核。 |
| 报告文档 | [bench.md](bench.md)、[security-baseline.md](security-baseline.md)、[security-precheck.md](security-precheck.md) | 修改。记录压测口径、pip 确认及当前 INJ-03 判据。 |
| 报告文档 | [README.md](../README.md)、[apitest/README.md](../apitest/README.md)、本文件 | 修改与新增。提交前验证规则、Windows CMD 首次配置及日常复跑。 |
| 工程代码 | [backend/Dockerfile](../backend/Dockerfile) | 修改。先按固定哈希升级 pip，再装业务依赖。 |
| 工程代码 | [pdf_text.py](../backend/app/pdf_text.py)、[requirements.in](../backend/requirements.in)、[requirements.txt](../backend/requirements.txt) | 修改。适配 pypdf 7.2.0 文本回调，统一解析器版本。 |
| 测试脚本 | [inj03-csrf-origin-and-tokens.ps1](../apitest/cases/inj03-csrf-origin-and-tokens.ps1) | 修改。断言 `403`、对应错误码及文献标题、版本不变。 |
| 测试环境 | [requirements-dev.txt](../backend/requirements-dev.txt)、[Makefile](../Makefile) | 修改。复用 `backend/.venv`，Make 默认指向本地开发站点 8080。 |
| 测试脚本 | [documents-list.js](../apitest/bench/documents-list.js)、[run-documents-list.ps1](../apitest/bench/run-documents-list.ps1)、[compose.yaml](../apitest/bench/compose.yaml)、[seed_documents.py](../apitest/bench/seed_documents.py) | 新增。k6 场景、复跑入口、独立 MySQL 和合成数据。 |
| 归档证据 | [索引](evidence/README.md)、[k6](evidence/k6/)、[pip](evidence/pip/)、[reviews](evidence/reviews/)、[gates](evidence/gates/) | 新增。四轮原始性能指标、pip 前后扫描及重建、定向回归及核对脚本、完整门禁脱敏输出。 |

根目录 `Litera-review-updates.zip` 是 11 月的个人增量快照，未跟踪；本次以最新工作区文件为交接依据。生成日志、凭据、本地环境和测试卷留在运行机器。

## 三、提交前验证

12 月 1 日用锁定 pypdf 7.2.0 的独立 Windows 测试环境、Compose 和更新的聊天及向量网关配置完成复跑。API、worker 与宿主的 46 项运行依赖一致，镜像中的兼容补丁与工作区一致。模型 Key 仅在隔离容器启动时注入。结束后移除隔离容器、保留测试卷，原业务容器的启动时间与 ID 不变。[隔离环境与退出码](evidence/gates/model-renewed/environment.txt)

- **普通门禁 `make check`。** PASS，退出 `0`。481 项单测通过，覆盖率 83.23%，原门槛为 80%。Windows 的一项 POSIX 条件跳过由独立 Linux 容器补测通过。数据库、场景追溯、审计和性能门禁均通过。接口用例 29 绿、0 红、0 跳过。上轮未完成验证的问答引用、证据不足拒答和翻译用例分别通过 5/5、3/3 和 5/5。[普通门禁](evidence/gates/model-renewed/make-check.txt) · [Linux 补测](evidence/gates/model-renewed/linux-posix.txt)
- **安全门禁 `make check-security`。** PASS，退出 `0`。SEC-05、SEC-06、SEC-07 均通过，零命中或零通报。5 条动态安全用例全部通过，INJ-03 为 9/9，真实模型的问答注入反例通过原有 2 项自动断言。[安全门禁](evidence/gates/model-renewed/make-check-security.txt)

上轮网关 429 及两条命令 FAIL 的记录保留，作为模型配置更新前的对照。历史提交 `e6b57fb` 的 29 绿、0 红也按原版本引用。[前后记录与复跑说明](evidence/README.md#完整门禁复跑)

**日常复跑。** 沿用本地 `litera` Docker 服务和模型配置。首次按[根 README](../README.md#在-windows-cmd-运行提交前检查)为 `backend/.venv` 安装开发依赖，在 `apitest/config.local.ps1` 配置两个专用测试账号。以后在仓库根目录的 CMD 直接执行两条命令。

```cmd
make check
make check-security
```

本机已核对 `backend/.venv` 的 50 项包版本，`pip check` 通过。12 月 2 日在原 `litera` 项目内更新 API 和 worker，核对了新模型配置、PDF 修复和依赖，重启 nginx 后 8080 健康检查返回 200。MySQL 容器、原数据卷和文献数保持一致。两套专用测试账号已注册并验证登录。两项 Make 仅用 dry-run 核对配方入口，完整门禁结果仍以上述隔离归档为准。日常接口检查会在现有开发项目中写入测试数据，并短暂停启 worker。

## 四、下一位组员从哪里入手

1. **复核本次双门禁及交付范围。** 先核对第 3 节的两条退出码和脱敏记录，再按第 2 节确认拟提交文件。候选代码或依赖变化后，更新本地开发镜像并按第 3 节执行两项 Make，逐项查看 `RESULT`、RED/SKIP 和退出码。
2. **确认 SEC-06 的改造范围。** 看 [check_security.ps1](../scripts/check_security.ps1)、[review-02](review-02.md)和[基线](security-baseline.md)。当前扫描器会装进运行中的 API 容器，按 `pip` 包名放行通报。门禁负责人可改为从交付镜像只读采集包清单、在外部固定版本扫描，例外按包、版本、通报及到期日登记，并覆盖无通报、未批准通报和扫描失败三种结果。
3. **核对三查、启动说明和性能门禁。** 并发、事务、权限已有 [risk-concurrency](risk-concurrency.md)、[risk-transaction](risk-transaction.md)、[risk-authz](risk-authz.md)，报告第 4 节已引用。刘思果负责核对记录与当前候选版本、可复跑命令及 [README](../README.md)，需要时补当前版本的恢复/事务证据。现有 SQL 查询和串行上传门禁见 [bench.md](bench.md)。列表 k6 的 P95、吞吐量还没有验收阈值，若采用该场景做门禁，由组内定阈值并接入。仓库当前无 `.github/workflows`，由管理员核实远程 CI 和 `main` 必过检查是否配置。
4. **收口报告、录屏和提交。** [report.md](../report.md)第 3 节及第 6 节个人材料已整理，第 2 节的 Harness、个人产物和路径已同步。组内精简第 1、2、4、5 节并检查历史数据日期、报告组号、部署地址、视频地址和第 6 节可核实的返工经过。录屏控制在 3 分钟内，展示报告里的真实检查及核心功能，上传百度网盘或北大网盘并把链接填进报告。课堂派上传与仓库一致的报告，组内按六节准备 5 分钟汇报。第 5 节保留一条已核证的先红后绿记录。
