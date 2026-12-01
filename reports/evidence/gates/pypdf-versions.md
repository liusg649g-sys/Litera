# pypdf 版本核查 · 2026-12-01

## 历史版本证据

- 第一次加入完整门禁的 `21c5a5c` 报告记有 472 项通过、覆盖率 82.96%，当时的依赖约束为 `pypdf>=6.21.4`。门禁输出没有记录上一位执行者的宿主 Python 包清单，无法据此确定其实际 pypdf 版本。
- [安全基线](../../security-baseline.md)中的 2026-11-11 记录明确为 `7.0.1`，11 月 18 日的复核记录仅列出另两项依赖升级。2026-11-23 保留的独立验收 API、worker 镜像实查均为 `7.1.1`，11 月 25 日[隔离产物清单](../pip/installed-after.txt)也为 `7.1.1`。这些镜像版本不能代替 11 月 18 日宿主测试版本。
- 2026-12-01，现有在线 API 与 worker 内均为 `7.2.0`。另外新建的 Windows 测试虚拟环境按 worker 的 46 项实装包对齐，仅加装 `pytest-cov` 与其覆盖率依赖。

## 方案对比

| 方案 | 安全性 | 兼容性、改动及回归范围 |
| --- | --- | --- |
| 固定 `7.1.1` | 受三条上游中危内存消耗通报影响，修复版本均为 7.2.0。12 月 1 日查询 PyPI 版本 JSON，两个版本各返回零条，不能以此覆盖上游通报。 | 只同步两份依赖文件。旧断词逻辑在该版本通过六项定向复跑，按原 80% 门槛的公共函数复跑也通过。部署版本将低于当前实装版本，且不符合本轮安全选择。 |
| 适配并固定 `7.2.0` | 与当前镜像版本一致。修复上述三条通报。本轮仍须扫描实际验收镜像。 | 仅拟处理 `pdf_text.py` 中文本回调的换行与定位，再同步两份依赖文件。验证英文断词、翻译和摘录回执，特别检查真实复合词、跨栏、重复文本及无法匹配的文本保留原状。然后执行两项完整门禁。 |

张钧剑确认采用 7.2.0。适配范围为 [pdf_text.py](../../../backend/app/pdf_text.py)、[requirements.in](../../../backend/requirements.in) 和 [requirements.txt](../../../backend/requirements.txt)。既有 [定位与断词约束](../../../docs/design/pdf-text-reliability.md) 与 [pypdf 版本对照实测](pypdf-diagnosis.txt)作为验收依据。

上游通报 [GHSA-q8xc-gmv4-62h9](https://github.com/py-pdf/pypdf/security/advisories/GHSA-q8xc-gmv4-62h9)、[GHSA-8228-3pmm-p2wh](https://github.com/py-pdf/pypdf/security/advisories/GHSA-8228-3pmm-p2wh)、[GHSA-vxwm-8m4v-3m2w](https://github.com/py-pdf/pypdf/security/advisories/GHSA-vxwm-8m4v-3m2w)。
