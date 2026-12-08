# 评审记录 · review-03 · 注入类自审

**状态**　AI 自审、隔离回归及 Compose 专项复跑已完成。张钧剑于 2026-12-01 确认拒绝判据。

## 手段与检查范围

AI 自审对照[安全规范 S01、S10、S11](../docs/standards/3-security.md)、[当前请求校验](../backend/app/main.py)和 [INJ-03 脚本](../apitest/cases/inj03-csrf-origin-and-tokens.ps1)。本条聚焦 Origin/CSRF 的拒绝判据。SQL 搜索和标题文本展示的历史证据见 [INJ-01/02](security-precheck.md)。

## 判据

在有效会话和合法请求体下，无效 Origin 应返回 `403 INVALID_ORIGIN`。Origin 合法而 CSRF 校验失败时，应返回 `403 INVALID_CSRF_TOKEN`。两条请求均须保持目标资源无变化。

## 发现与结果

- [历史记录](security-precheck.md)记录异源分支返回 `422`，旧脚本以 `状态码 ≠ 200`判绿。该断言也接受参数校验失败或服务端错误。历史 `422` 缺少能确认拒绝原因的业务错误码，原记录关于触发原因的推断待验证。
- 2026-11-25，基于 `b677447` 的隔离 SQLite 环境，复跑 [test_authenticated_writes_need_csrf_and_origin](../backend/tests/test_auth.py#L96)所在的四项定向回归，4 项通过，退出码 `0`。此用例验证资料写接口因无效 Origin 或缺失、无效 CSRF 返回 `403`，资料保持不变。另在使用 `21c5a5c` 后端源码的专用 Compose MySQL 8.4.11 环境复跑文献 PATCH 用例。结果为 `GREEN 9/9`，退出码 `0`。缺失和无效 Origin 均返回 `403 INVALID_ORIGIN`，合法 Origin 缺少 CSRF token 返回 `403 INVALID_CSRF_TOKEN`，标题和版本均保持原值。证据见 [SQLite 定向回归](evidence/reviews/isolated-pytest.txt)和 [Compose 原始输出](evidence/reviews/inj03-csrf-origin-and-tokens.txt)。

复跑命令（先按 [apitest/README.md](../apitest/README.md)配置隔离环境与账号）：

~~~powershell
powershell -NoProfile -ExecutionPolicy Bypass -File apitest/cases/inj03-csrf-origin-and-tokens.ps1
~~~

## 人工复核

**2026-12-01，张钧剑。** 确认按 `403`、对应业务错误码和资源保持不变判定，并将强化后的 [INJ-03](../apitest/cases/inj03-csrf-origin-and-tokens.ps1)保留为常驻回归。拒绝后核对文献标题和版本。历史 `422` 的具体触发原因无法从摘录确定，原样保留。

12 月 1 日完整安全门禁中，该项在隔离 MySQL Compose 再次通过 9/9，见[命令和用例输出](evidence/gates/model-renewed/make-check-security.txt)。
