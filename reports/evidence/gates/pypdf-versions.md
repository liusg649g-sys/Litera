# pypdf 版本核查 · 2026-12-01

## 历史版本证据

- 第一次加入完整门禁的 `21c5a5c` 报告记有 472 项通过、覆盖率 82.96%，当时的依赖约束为 `pypdf>=6.21.4`。门禁输出没有记录上一位执行者的宿主 Python 包清单，无法据此确定其实际 pypdf 版本。
- [安全基线](../../security-baseline.md)中的 2026-11-11 记录明确为 `7.0.1`，11 月 18 日的复核记录仅列出另两项依赖升级。2026-11-23 保留的独立验收 API、worker 镜像实查均为 `7.1.1`，11 月 25 日[隔离产物清单](../pip/installed-after.txt)也为 `7.1.1`。这些镜像版本不能代替 11 月 18 日宿主测试版本。
- 2026-12-01，现有在线 API 与 worker 内均为 `7.2.0`。另外新建的 Windows 测试虚拟环境按 worker 的 46 项实装包对齐，仅加装 `pytest-cov` 与其覆盖率依赖。

## 处置与复测

张钧剑确认保留 `7.2.0`。历史 `7.1.1` 对照通过旧断词测试，但受三条上游中危内存消耗通报影响，修复版本均为 7.2.0。12 月 1 日查询 PyPI 版本 JSON 时两个版本均返回零条，处置依据为维护者公告。

[PDF 文本回调适配](../../../backend/app/pdf_text.py)和两份依赖文件已同步，原同页、同列及位置判据继续执行。[版本对照试验](pypdf-diagnosis.txt) · [审核与修复](../../review-02.md#2026-12-01-pypdf-兼容性复核) · [20 项专项复测](model-renewed/pdf-targeted.txt)

上游通报 [GHSA-q8xc-gmv4-62h9](https://github.com/py-pdf/pypdf/security/advisories/GHSA-q8xc-gmv4-62h9)、[GHSA-8228-3pmm-p2wh](https://github.com/py-pdf/pypdf/security/advisories/GHSA-8228-3pmm-p2wh)、[GHSA-vxwm-8m4v-3m2w](https://github.com/py-pdf/pypdf/security/advisories/GHSA-vxwm-8m4v-3m2w)。
