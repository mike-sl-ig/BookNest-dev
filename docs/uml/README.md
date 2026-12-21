# BookNest UML 设计图

作者：王家浩　学号：2024214372　日期：2026-12-21

三张图与代码同仓库维护，`build_diagrams.py` 生成 SVG 源文件，随后使用 Microsoft Edge 无头模式栅格化为高分辨率 PNG（文档嵌入 PNG，仓库同时保留可编辑的 SVG 源）。

| 图 | PNG | 源文件 | 关键验收点 |
|---|---|---|---|
| 用例图 | `use-case.png` | `use-case.svg` | 3 个参与者（未登录访客、读者、管理员），15 个用例；管理员泛化读者；借阅/续借/归还用例包含资格校验；筛选借阅扩展“查看我的借阅” |
| 类图 | `class-diagram.png` | `class-diagram.svg` | 7 个领域类 + 1 个应用服务；`Account` 抽象父类，`Administrator` 继承 `Reader`；`Category 1—0..* Book`；`Reader *—* Book` 经关联类 `Favorite` 实现多对多；`Loan` 连接借阅人与图书；`LibraryService` 依赖领域对象 |
| 状态图 | `state-diagram.png` | `state-diagram.svg` | 对象 `Loan` 的 4 个命名状态（借阅中、已续借、已逾期、已归还），7 条状态迁移加终止迁移；事件、守卫条件、动作在编号迁移表中可追溯 |

## 用例图（Use Case Diagram）

![BookNest 用例图](use-case.png)

- `«include»`：`UC-05 借阅图书` 必然执行 `UC-12 校验库存与借阅资格`；`UC-06 续借图书` 必然执行 `UC-13 校验续借资格`；`UC-07 归还图书` 必然执行 `UC-14 回补可借库存`。
- `«extend»`：`UC-15 按关键词或状态筛选借阅记录` 在 `{已输入关键词或选择状态}` 条件成立时扩展 `UC-08 查看我的借阅`。

## 类图（Class Diagram）

![BookNest 类图](class-diagram.png)

类图用于描述领域概念与数据模型；实际实现用 SQLite 表落地：`users(role)` 表示账户及角色，`categories`、`books`、`loans`、`favorites(user_id, book_id)` 分别对应其余实体/关联。`Administrator` 继承 `Reader`，因此同样可以做借阅、续借与归还；管理能力在角色鉴权后开放。

## 状态图（State Machine Diagram）

![BookNest 借阅状态图](state-diagram.png)

状态由 `app.domain.loan_state(loan, now)` 按 `returned_at`、`due_at`、`renewed_count` 派生。数据库 `loans.status` 只存 `active / returned`；“已续借”“已逾期”是业务状态名，不是静态存储值。

## 重新生成

```powershell
python -X utf8 docs/uml/build_diagrams.py
# 使用 Edge 将每个 SVG 按原始画布尺寸截图/栅格化为 PNG（设备像素比 1.5）
```
