# 评审记录 · review-02 · 依赖审计与 pip 处置

**状态**　张钧剑于 2026-12-01 确认采用固定升级 `pip==26.3` 的方案及隔离产物证据。Dockerfile 修复、重建、启动和专项扫描均已验证。

## Dockerfile、基础镜像与调用路径

- [backend/Dockerfile](../backend/Dockerfile#L1) 和 [compose.yaml](../compose.yaml#L23) 都使用可覆盖的 `python:3.12-slim` 标签。Dockerfile 在构建阶段用 `pip install --no-cache-dir -r requirements.txt` 安装依赖，API 启动执行 `alembic upgrade head` 和 `uvicorn`，Compose 的题录 worker 入口为 `python -m app.extraction_worker`。检查了业务源码与 PDF 导出子进程入口，现场进程快照显示 API 为 `sh`、`uvicorn`，worker 为 `python`。这些业务路径未发现调用 pip。
- 2026-11-25 从默认 ECR 标签解析并用 Linux amd64 官方镜像摘要 `sha256:4a68d3169325c47e1bafbb86425220f03fbdff6f079a419e8d39407183288217` 验证，基础镜像为 Debian Trixie 的 Python 3.12.16，自带 pip 25.0.1，`ensurepip` 也捆绑 25.0.1。候选镜像底层前缀与当天发布的这一摘要不同，既有构建的精确基础镜像摘要仍待追溯。未来构建应记录实际使用的摘要。
- 修复前盘点的在线 API、worker 镜像 ID 前缀分别为 `a4d6c2581a38`、`dddcc53bdc81`。本地候选 `litera-new-api:latest`、`litera-new-extraction-worker:latest` 的镜像 ID 前缀分别为 `6718118cb866`、`3364dd3084ff`。四份环境的 Dockerfile、requirements 文件哈希均与修复前 `b677447` 一致，实装的 46 项 Python 分发包清单也完全一致。四份均有 `/usr/local/bin/pip`，均未装 `pip-audit`。
- [SEC-06 实现](../scripts/check_security.ps1#L55) 是业务之外的运行中调用。它会进入 API 容器执行 `pip show pip-audit`，缺少扫描器时执行在线安装。它还把所有仅匹配 pip 的通报归为通过，当前判定未绑定通报编号、修复状态或有效期。

## 修复前扫描与影响

2026-11-25 用独立环境的 PyPA `pip-audit 2.10.1` 以 PyPI 为数据源扫描镜像实装的精确版本清单。另于 21:56（北京时间）逐项查询 PyPI 对应版本 JSON 数据核对，46 项均可查询，零跳过。PyPI 取数时间为 2026-11-25，实装清单及结构化扫描已归档。结果覆盖 Python 包，镜像操作系统和前端依赖需各自扫描。

| 对象 | 包数 | 当前通报 | 扫描退出码 |
| --- | ---: | --- | ---: |
| 在线与候选 API、worker 的共同清单 | 46 | 12 条记录，按 CVE 去重为 6 条，全部属于 `pip 25.0.1` | 1 |
| Dockerfile 修复后实际重建的 API、worker 共同清单 | 46 | 0 条，零跳过 | 0 |

历史基线仍保留原始日期和口径。2026-11-04 的[升级前输出](dep-audit-before.txt)报告四个包共 104 条，2026-11-11 的[升级后输出](dep-audit-after.txt)报告 12 行。2026-11-18 对 `dnspython` 和 `opentelemetry-api` 的后续升级见[历史基线](security-baseline.md)。

| 通报 | 修复版本 | 风险与当前适用范围 |
| --- | --- | --- |
| [CVE-2025-8869](https://github.com/advisories/GHSA-4xh5-x5gv-qwph) | 25.3 | 旧版 Python 的归档解包回退路径可能写出预期目录。本镜像 Python 3.12.16 实测具有 PEP 706 的 `tarfile.data_filter`，上游说明该回退路径在此条件下不启用。 |
| [CVE-2026-1703](https://github.com/advisories/GHSA-6vgw-5pg2-w6jp) | 26.0 | 安装特制 wheel 时可能将文件写到预期目录之外，影响范围受安装目录前缀限制。关联镜像安装依赖及 SEC-06 临时安装扫描器。 |
| [CVE-2026-3219](https://github.com/advisories/GHSA-58qw-9mgm-455v) | 26.1 | 格式识别歧义可能使安装内容和预期不符。关联构建或运维处理异常归档的路径。 |
| [CVE-2026-6357](https://github.com/advisories/GHSA-jp4c-xjxw-mgf9) | 26.1 | pip 安装 wheel 后的版本检查可能导入刚安装的模块。关联从包索引安装依赖和诊断工具的路径。 |
| [CVE-2026-8643](https://github.com/advisories/GHSA-wf93-45jw-7689) | 26.1.2 | wheel 的命令入口安装可能写到目标目录之外。关联构建和 SEC-06 安装路径。 |
| [CVE-2026-13346](https://github.com/advisories/GHSA-qwm4-qh6w-59xr) | 26.2 | 恶意索引提供的下载地址可能导致越界写入。上游特别指出只下载二进制包的路径具有实质影响，项目需保持索引可信。 |

## 修复闭环 · 2026-11-25

- [Dockerfile](../backend/Dockerfile#L6) 在安装业务依赖之前固定安装 `pip==26.3`，只接受与已核验 SHA-256 一致的 wheel。本次在 `b677447` 上使用工作区构建补丁，基础镜像按 Linux amd64 摘要固定。API 与 worker 均构建成功。
- 首次隔离启动时，Compose 的 MySQL 探针先命中临时初始化监听，API 遇到 TCP 拒绝。该独立卷后来已有部分迁移，因此保留原卷，并给同一对镜像新建专用项目和空库。先检查 MySQL TCP 实际可查询，再启动 API 和 worker。新库迁移至 `0013_index_alignment`，业务用户数为 0。API 健康接口返回 `200 {"status":"ok"}`，worker 开始轮询，重启次数为 0。
- 两个实际镜像均为 pip 26.3，`pip check` 各自退出 `0`。实装的 46 项分发包除 pip 外版本一致。PyPA `pip-audit 2.10.1` 从 PyPI 重新扫描实际清单，23:20（北京时间）取数，46 项、0 跳过、0 条已知通报，退出 `0`。原在线容器 ID 和运行状态与构建前一致。两套隔离项目已停止，卷保留。
- 已归档[构建及启动输出](evidence/pip/build-startup.txt)、[修复前清单](evidence/pip/installed-before.txt)、[修复后清单](evidence/pip/installed-after.txt)、[修复前扫描](evidence/pip/audit-before.json)和[修复后扫描](evidence/pip/audit-after.json)。[复跑步骤与版本说明](evidence/README.md)覆盖独立卷、启动顺序及离线采集后外部审计。

## 剩余运维事项与备选方案

1. **固定版本升级已验证。** 交付镜像仍包含基础镜像里的旧 `ensurepip` 捆绑轮子，已安装并作为命令运行的是 26.3。运维应直接使用构建产物。后续如调整基镜像或启用 `ensurepip`，应重新盘点实际运行版本。发布与完整安全门禁由组内各负责人核验。
2. **交给门禁负责人评估把 SEC-06 移到容器外。** 从交付产物只读采集包清单，用独立且固定版本的扫描环境检查，保留镜像摘要、工具版本、取数时间和结构化结果。扫描失败、包被跳过或出现未经批准的风险时使用相应门禁状态。重点补三类脚本验证：正常扫描、存在未批准的 pip 通报、数据源不可达。当前脚本只因包名为 pip 就判通过的规则应替换成按批准条目判断。
3. **移除 pip 可以作为后续镜像瘦身。** 一次性容器中卸载后，常用业务库仍可导入，pip 命令及已安装分发包已移除，`ensurepip` 仍保留 25.0.1。现有 SEC-06 会受影响，需先迁出。如果目标还包括清除旧轮子和镜像底层残留，需要单独设计最终运行镜像或基础镜像，移除后同样应复核依赖与启动。
4. **需要临时延期时再走 S14 / R06。** 按本表的 CVE、镜像和版本逐条登记，写明负责人、人工批准、到期日、替代措施和证据。过渡期间在独立环境扫描，在线 API 和 worker 容器保持只读取证，安装限定为经批准的包索引及校验过的制品。基础镜像、锁定依赖、包索引、扫描工具、新通报或任何运行期安装行为变化时重新核查，到期或再次交付前以较早时点复查。规则入口见[安全规范 S14](../docs/standards/3-security.md)与[完成定义 R06](../docs/standards/8-review-specification.md)。

## 人工复核

**2026-12-01，张钧剑。** 确认采用 [Dockerfile](../backend/Dockerfile) 中的固定版本及 wheel 哈希，认可 11 月 25 日两份隔离镜像的启动、兼容和实装包扫描证据。交付时复查 API 与 worker 的实装 pip 版本、`pip check`、启动及实际包清单。基础镜像、固定版本或扫描口径变更时按上节复查。

本次确认仅覆盖方案和隔离验证。在线环境发布及 SEC-06 改造由组内相关负责人决定。当前门禁结果见[交付证据索引](evidence/README.md)。

## 2026-12-01 pypdf 兼容性复核

独立验收将宿主依赖对齐到原 API 和 worker 的实装 `pypdf 7.2.0`，发现旧实现把 visitor 文本本身含换行作为必要条件。7.2.0 可将换行仅保留在 `extract_text()` 的返回文本中，导致现有断词测试连同翻译、摘录回执测试失败。历史 `7.1.1` 对照可通过这组用例，但受三条上游中危通报影响。默认 PyPI 扫描源当次未列这三条，故以[版本核查及维护者通报](evidence/gates/pypdf-versions.md)补足判断。

**人工确认，张钧剑。** 同意保留 7.2.0，限定三处修改。[pdf_text.py](../backend/app/pdf_text.py)只在整页提取结果中对齐回调省略的单个换行，仍要求完整匹配、同页唯一位置、相邻整行及同列坐标证据。已知词形和原文保留规则沿用。[requirements.in](../backend/requirements.in)与[requirements.txt](../backend/requirements.txt)同步锁定 `pypdf==7.2.0`。按原用例回归 PDF、翻译和摘录，完整门禁沿用现有判据。

**复测。** 在实装 pypdf 7.2.0 的独立 Windows 环境，PDF、翻译输入、摘录回执专项按原断言通过 20 项。全量公共函数通过 481 项，覆盖率 83.23%，超出原 80% 门槛。隔离 API 和 worker 各 46 项运行包与原镜像基线一致，`pip check` 均通过。更新网关配置后，两项完整 Make 均退出 0，真实问答和翻译用例均通过。[专项输出](evidence/gates/model-renewed/pdf-targeted.txt) · [提交前验证](handover.md#三提交前验证)
