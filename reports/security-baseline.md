# 资产类基线 · Litera（提交号 000b364，依赖升级 2026-11-11）

## 2026-11-25 隔离交付镜像修复

[Dockerfile](../backend/Dockerfile#L6) 现于安装业务依赖前固定并校验 `pip==26.3`。用固定官方 Python 基础镜像摘要重建 API 和 worker 后，两者 `pip check` 通过。API 健康为 200，worker 进入轮询。对 46 项实装分发包的外部 PyPI 审计由 **12 条记录（6 个 CVE）变为 0 条、0 跳过**。证据和复跑入口见 [review-02](review-02.md)、[前扫描](evidence/pip/audit-before.json)、[后扫描](evidence/pip/audit-after.json)和[构建及启动记录](evidence/pip/build-startup.txt)。

该结论适用于重建后的隔离产物。现有在线镜像仍按原部署版本管理，重建上线需由负责人安排。SEC-06 暂沿用已有脚本。迁出在线容器扫描、改用按通报编号和期限判断例外的建议交给门禁负责人。以下小节保留原扫描时间和判定口径。

2026-12-01，张钧剑确认 `pip==26.3` 修复和上述隔离证据。交付复核与门禁结果见 [review-02](review-02.md)和[证据索引](evidence/README.md)。

同日使用重建的独立四服务 Compose 跑 `make check-security`。SEC-05、SEC-06、SEC-07 分别通过。依赖审计输出 `No known vulnerabilities found`，SEC-06 为 0 条。完整安全门禁因问答动态反例返回 503 而失败，结果见[安全门禁摘录](evidence/gates/make-check-security.txt)。

12 月 1 日后续核对发现历史 `pypdf 7.1.1` 受三个上游通报影响，补丁版本均为 7.2.0。查询 PyPI 版本接口时两版本均未列出通报，仍按维护者公告判定。张钧剑已确认保留 7.2.0 并采用最小回调适配，详见 [review-02](review-02.md) 与 [pypdf 版本核查](evidence/gates/pypdf-versions.md)。

使用 pypdf 7.2.0、pip 26.3 和原模型配置的隔离复跑中，SEC-05、SEC-06、SEC-07 均通过，SEC-06 为 0 条。完整安全门禁在问答反例处返回 FAIL，向量网关实测 429。见[复跑摘录](evidence/gates/model-aligned/make-check-security.txt)与[探测结果](evidence/gates/model-aligned/embedding-probe.txt)。

12 月 1 日 23:42，用更新网关配置的独立候选镜像完成 `make check-security`，结果 PASS，退出 0。SEC-06 仍为 0 条，动态用例全部通过，包括 INJ-03 的 9 项和问答注入反例的 2 项自动断言。[完整复跑摘录](evidence/gates/model-renewed/make-check-security.txt)

# Litera 安全与依赖基线

2026-12-01 23:42 的隔离双门禁通过批次，密钥和前端原始 HTML 写入点扫描均为 0 命中，SEC-06 报告 0 条通报，动态反例 5/5。早期批次的失败、依赖口径和更新后结果按批次保留。[安全日志](evidence/gates/model-renewed/make-check-security.txt) · [门禁批次](evidence/README.md#完整门禁复跑)

2026-11-25，固定 `pip==26.3` 并校验 wheel 后重建 API 和 Worker。46 项实装 Python 包的 PyPI 扫描由 12 条记录（6 个 CVE）降至 0 条，零跳过，`pip check`、API 健康和 Worker 启动均通过。12 月 1 日确认保留 `pypdf 7.2.0` 并完成兼容回归。[依赖审核](review-02.md) · [扫描前](evidence/pip/audit-before.json) · [扫描后](evidence/pip/audit-after.json) · [构建启动](evidence/pip/build-startup.txt) · [复跑步骤](evidence/pip/reproduce.md)

## 历史基线 · 2026 年 11 月

以下记录保留当时的扫描范围、例外判定及依赖升级。SEC-06 全量入口现按 [安全检查脚本](../scripts/check_security.ps1)执行，CI 按锁文件审计，完整本地门禁扫描 API 环境。Python 包和当日漏洞源是此节的度量范围。

## 密钥扫描（SEC-05）

命令（于仓库根目录执行，扫描 HEAD 全量文件树）：

```
git grep -I -n -E "(sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_\-]{35}|BEGIN (RSA|OPENSSH|EC)? ?PRIVATE KEY|api_key\s*=\s*['\"][^'\"]{16,})" HEAD -- .
```

输出原文：

```
（无任何匹配行）
exit=1
```

git grep 无匹配时退出码为 1，即 0 命中。`AI_API_KEY`、`SESSION_SECRET`、`MYSQL_PASSWORD` 等仅存在于未提交的 `.env`（.gitignore 忽略）；镜像环境变量从 .env 注入，不写进仓库。

## 依赖审计（SEC-06）

命令（已封装进一键入口 `make check-security`；pip-audit 不在镜像内，脚本会自动临时装进 api 容器，镜像重建后自动重装）：

```
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check_security.ps1
# 等价裸命令：docker compose exec -T api sh -c "pip install --quiet pip-audit; python -m pip_audit --progress-spinner off"
```

输出原文（2026-11-04 首跑，按包去重整理；完整表格可复跑脚本获得）：

```
certifi 2026.7.22  PYSEC-2026-4320     2026.10.18
pip     25.0.1     PYSEC-2026-1795/1796/196/2875/2876/3721   25.3–26.2.0
pypdf   6.20.1     CVE-2026-113786/113789/113790/113791     6.21.0–6.21.1
pypdf   6.20.1     CVE-2026-115572/115580/115585            6.21.2
pypdf   6.20.1     CVE-2026-119203/119204/119205/119206/119207/119208/119209   6.21.3–6.21.4
pillow  12.0.0     CVE-2026-112389~112906 系列约 19 条、CVE-2026-96638/96640/96778、
                   GHSA-78g4-xqwv-q3g8、PYSEC-2026-165/2249~2257/2874/3451~3454/3493~3496/4326~4343   12.1.1–13.0.0
Found 104 known vulnerabilities in 4 packages
```

### 升级前输出原文（2026-11-04，完整输出见 `dep-audit-before.txt`）

```
Found 104 known vulnerabilities in 4 packages
certifi 2026.7.22  PYSEC-2026-4320     2026.10.18
pip     25.0.1     PYSEC-2026-1795/1796/196/2875/2876/3721   25.3–26.2.0
pypdf   6.20.1     CVE-2026-113786/113789/113790/113791     6.21.0–6.21.1
pypdf   6.20.1     CVE-2026-115572/115580/115585            6.21.2
pypdf   6.20.1     CVE-2026-119203/119204/119205/119206/119207/119208/119209   6.21.3–6.21.4
pillow  12.0.0     CVE-2026-112389~112906 系列约 19 条、CVE-2026-96638/96640/96778、
                   GHSA-78g4-xqwv-q3g8、PYSEC-2026-165/2249~2257/2874/3451~3454/3493~3496/4326~4343   12.1.1–13.0.0
```

### 升级后输出原文（2026-11-11，完整输出见 `dep-audit-after.txt`）

```
Found 12 known vulnerabilities in 1 package
pip  25.0.1  PYSEC-2026-1795  25.3
pip  25.0.1  PYSEC-2026-1796  26.0
pip  25.0.1  PYSEC-2026-2875  26.1
pip  25.0.1  PYSEC-2026-2876  26.1
pip  25.0.1  PYSEC-2026-196   26.1.2
pip  25.0.1  PYSEC-2026-3721  26.2
（共 12 行，6 条唯一通报，无 certifi/pypdf/pillow 条目）
```

升级操作：requirements.txt 三处约束收紧，重新 `docker compose build api extraction-worker` 并 `up -d`。

| 包 | 旧版本 | 新版本 | 约束 | 处置 |
|---|---|---|---|---|
| certifi | 2026.7.22 | **2026.10.23** | `>=2026.10.18` | 升级清零，运行期依赖（httpx HTTPS 证书链） |
| pypdf | 6.20.1 | **7.0.1** | `>=6.21.4` | 升级清零，运行期依赖（PDF 读写，与 pypdfium2 5.14.0 共存无 ImportError） |
| Pillow | 12.0.0 | **13.0.0** | `>=13.0.0` | 升级清零，运行期依赖（带批注导出） |
| pip | 25.0.1 | — | — | **登记条目**（见下） |

### pip 25.0.1 历史登记条目（可复查）

- **包名**：pip
- **通报编号**（6 条唯一，pip-audit 重复输出 12 行）：
  - PYSEC-2026-1795（修复版本 ≥25.3）
  - PYSEC-2026-1796（修复版本 ≥26.0）
  - PYSEC-2026-2875 / PYSEC-2026-2876（修复版本 ≥26.1）
  - PYSEC-2026-196（修复版本 ≥26.1.2）
  - PYSEC-2026-3721（修复版本 ≥26.2）
- **历史处置**　基础镜像预装 pip 25.0.1。原门禁将只涉及 pip 的通报划为构建期例外，保留 12 行输出并判为通过。11 月 25 日采用固定版本升级完成隔离复测，现行交付口径见文首。

### 2026-11-18 复核

pip-audit 新增两条运行期通报：dnspython 2.9.0（CVE-2026-128089，修复 2.9.2）、
opentelemetry-api 1.45.1（CVE-2026-126360，修复 1.45.2）。已在 `backend/requirements.txt`
升级到 2.9.2 / 1.45.2，重建 api 与 extraction-worker 后复核：运行期通报清零，剩余 12 行
均为构建期 pip。

## 一键入口

`make check-security` 已接入仓库根 Makefile，覆盖 SEC-05 密钥、SEC-06 依赖审计、SEC-07 前端转义，
以及 `sec03` / `inj01`～`inj03` / `qa-injection` 动态反例；无 make 环境直接执行
`powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check_security.ps1`。入口已在 README.md 注明。

2026-11-04 首跑真实输出（退出码 0）：

```
== SEC-05 plaintext secret scan (HEAD tree) ==
SEC-05 PASS: 0 hits (git grep no match)

== SEC-06 dependency audit (api container, pip-audit) ==
（104 行通报表格：certifi 1 / pillow 12.0.0 最多 / pip 6 / pypdf 14，节选见上）
Found 104 known vulnerabilities in 4 packages
SEC-06 WARNING: 103 advisories; disposition registered in reports/security-baseline.md (pypdf>=6.21.4 upgrade pending)
exit=0
```

该输出沿用 11 月 4 日的 WARNING 判据，供前后对照。
