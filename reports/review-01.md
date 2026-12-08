# 交叉评审记录 · review-01 · Litera

## 手段与范围

人工独立会话复现。2026-11-04 在 Compose 四服务环境（`000b364`，`http://localhost:8085`）按 [SEC-01 与 SEC-05 检查入口](security-precheck.md)抽查两项：未登录访问五个受保护接口，以及仓库明文密钥扫描。

## 判据与结果

| 检查 | 判据 | 2026-11-04 实测 |
| --- | --- | --- |
| SEC-01 未登录访问 | 五个受保护接口均返回 `401` | 五个均为 `401` |
| SEC-05 密钥扫描 | `git grep` 无匹配行，退出码为 `1` | 无匹配行，退出码为 `1` |

SEC-01 的复现输出：

```text
POST /documents -> 401
GET /documents/00000000-0000-0000-0000-000000000000 -> 401
GET /documents/00000000-0000-0000-0000-000000000000/extraction-candidates -> 401
POST /documents/00000000-0000-0000-0000-000000000000/qa -> 401
POST /documents/00000000-0000-0000-0000-000000000000/extract -> 401
```

## 复核与边界

**2026-12-01 人工复核，张钧剑。** 确认按上方历史记录引用五个 `401` 及零命中的结果，沿用 [401 接口矩阵](../apitest/cases/x-401-matrix.ps1)和 [SEC-05 扫描脚本](../scripts/check_security.ps1)作为提交前检查。2026-11-04 的摘录未署名，原独立复现人无法从现有记录追溯。这次确认的范围是历史证据及现行判据。

12 月 1 日脚本复测中，[401 矩阵](evidence/gates/model-renewed/make-check.txt)通过 8 项，[SEC-05](evidence/gates/model-renewed/make-check-security.txt)在 HEAD 和跟踪工作区零命中。当前脚本记录与 11 月 4 日的独立复现分开留档。归属授权另见[权限三查](risk-authz.md)，依赖审计另见 [review-02](review-02.md)。
