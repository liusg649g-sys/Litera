# Litera 安全自查与审计证据

交付批次为 2026-12-01 23:42 的隔离安全门禁。SEC-05 密钥、SEC-06 依赖、SEC-07 前端转义均通过，动态反例 5/5。早期材料中的“SEC-07 行为可追溯”是审计专项编号，现行门禁的 SEC-07 检查前端输出。[安全门禁日志](evidence/gates/model-renewed/make-check-security.txt) · [依赖基线](security-baseline.md)

## 授权与输入检查

| 范围 | 判据与结果 |
| --- | --- |
| SEC-01 至 SEC-03 · 认证与资源授权 | 匿名为 `401`。他人文献和不存在文献的 `404` 业务语义一致。越权修改后本人可读，标题保持原值。[权限三查](risk-authz.md) · [早期匿名复现](review-01.md) |
| SEC-04、INJ-03 · Origin/CSRF | 历史 2026-11-04 禁用 Origin 时写请求被拒。2026-11-11 的早期结果包含 `[GREEN] no Origin -> 403 expected=403 actual=403` 和 `[GREEN] evil Origin rejected (not 200) status=422`。AI 自审发现该判据可误报，原 `422` 原因无法核实。加强后要求 `403`、对应业务错误码、文献标题及版本不变，隔离 MySQL 9/9。[审核与修正](review-03.md) · [复测输出](evidence/reviews/inj03-csrf-origin-and-tokens.txt) |
| INJ-01 · 文献检索 | 2026-11-11，参数化检索对反例返回 `200`、命中 0，而账号当时有 42 条文献。交付批次再次通过。[检索回归用例](../apitest/cases/inj01-sqli-returns-empty.ps1) |
| INJ-02 · 标题文本展示 | 2026-11-11，保存和回读返回 `200`，标题按原字符串保存。前端使用文本输出，交付批次的接口回读及原始 HTML 写入点扫描均通过。[标题回归用例](../apitest/cases/inj02-xss-title-escaped-in-vue.ps1) |
| SEC-08 · 问答注入 | 交付批次 `qa-injection` 使用合成 PDF，通过状态和泄漏模式的两项自动断言。[测试语料](../apitest/fixtures/injection.pdf) · [历史课堂材料](sec08-materials/questions.md) · [交付日志](evidence/gates/model-renewed/make-check-security.txt) |

## 审计专项

2026-11-11 在包含 `0012_audit_logs` 的隔离环境检查提取、问答和翻译，历史记录确认审计记录包含操作人、时间、类型、对象、状态、技能及用量耗时，JSON 单行且样本约 350–374 bytes。早期资料记为 10 行，所列分项 6 + 1 + 1 合计 8 行，缺少原表快照以复核其余两行。

同日补测中跨账号写入 `404` 后记录 `action=documents.patch`、`status=denied` 和 HTTP 状态。第二轮取得状态分布 `denied=17 / failed=18 / success=97 / partial=7 / processing=117`。12 月 1 日通过批次的审计门禁为 2 项通过，覆盖成功、失败及拒绝分类。真实网关返回非空 token 用量的专项证据仍缺。[审计实现](../backend/app/audit.py) · [审计回归](../backend/tests/test_audit_outcomes.py) · [12 月 1 日普通门禁](evidence/gates/model-renewed/make-check.txt)

复跑按[专用测试环境](../apitest/README.md)准备账号和服务，在仓库根目录执行 `make check-security`。审计回归随 `make check` 执行。
