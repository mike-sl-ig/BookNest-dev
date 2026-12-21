# BookNest Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 交付一个可在公网验证的 BookNest 图书借阅 Web 系统，并留下 UML、Git、项目管理和部署的真实过程证据。

**Architecture:** Python 标准库 HTTP 服务提供静态 SPA 和 JSON API，SQLite 进行事务持久化；纯函数领域策略负责借阅期限、状态与续借规则。

**Tech Stack:** Python 3.11、SQLite、HTML/CSS/JavaScript、Git/GitHub、unittest、Playwright。

---

### Task 1: 项目骨架与领域策略

**Files:** `app/__init__.py`, `app/domain.py`, `tests/test_domain.py`

- [ ] 写测试：`add_days` 跨月/跨年；`loan_state` 在到期前后与已归还时分别返回借阅中/已逾期/已归还；`renewal_decision` 拒绝已续借、已逾期和已归还的借阅。
- [ ] 运行 `python -m unittest tests.test_domain -v`，确认导入失败（红灯）。
- [ ] 实现 `LOAN_PERIOD_DAYS=30`、`RENEW_PERIOD_DAYS=15`、`MAX_RENEWALS=1`、`MAX_ACTIVE_LOANS=5`，实现 `compute_due_date`、`loan_state`、`renewal_decision`。
- [ ] 再运行测试，期望全部通过；提交 `feat: 建立借阅领域策略与单元测试`。

### Task 2: 认证、馆藏与借阅服务

**Files:** `app/security.py`, `app/database.py`, `app/service.py`, `app/seed.py`

- [ ] 用 `unittest` 建立临时数据库的 API 级测试夹具，覆盖未登录 401、读者访问管理接口 403。
- [ ] 实现 PBKDF2 密码摘要、会话表、注册/登录/退出；默认管理员为 2024214372，仅用于演示。
- [ ] 创建 `users/categories/books/loans/favorites/sessions` 表并开启外键。种子至少 6 个分类、12 本图书。
- [ ] 实现分类/搜索、管理员新增编辑上下架；`total_copies` 修改不得低于在借数。
- [ ] 实现借阅、续借、归还、收藏；借阅在同一事务里检查库存/上限/重复，扣库存并写流水；归还在事务里回补库存。
- [ ] 运行 `python -m unittest discover -s tests -v`；提交 `feat: 实现认证馆藏与借阅服务`。

### Task 3: HTTP 服务与前端界面

**Files:** `app/server.py`, `run.py`, `static/index.html`, `static/styles.css`, `static/app.js`

- [ ] 配置 `/api/health`、静态文件与 JSON 路由；错误统一映射 HTTP 状态与中文 message。
- [ ] 完成响应式登录/注册、馆藏发现、我的借阅、我的收藏、管理后台视图；左下角始终展示王家浩 2024214372。
- [ ] 启动 `python run.py`，用浏览器完成注册→登录→搜索→借阅→续借→归还→管理员新增/编辑/下架恢复。
- [ ] 运行 `python -m compileall app` 与完整测试；提交 `feat: 完成 BookNest 交互界面`。

### Task 4: 分支、合并与冲突

**Files:** `static/index.html`（或 `static/app.js` 的导航区域）、`docs/开发记录.md`

- [ ] 在 `feature/borrow-flow` 功能分支完成借阅端到端界面与接口测试；提交 `feat: 完成图书借阅续借归还闭环`。
- [ ] 在 `main` 对同一导航行做另一处合理修改并提交，制造同文件同位置的分歧。
- [ ] `git merge --no-ff feature/borrow-flow`，确认 `CONFLICT (content)`，保存 `git diff --cc` 证据；人工合并双方导航功能。
- [ ] 冲突解决后重跑全部测试，`git add` + `git commit` 生成双亲合并提交并推送。

### Task 5: GitHub 项目管理与 Wiki

- [ ] 创建至少 3 个任务 Issue，正文含验收标准、指派人 `mike-sl-ig`，标签区分类型。
- [ ] 创建一个 Sprint（Milestone，或 GitHub Project 迭代字段），任务纳入迭代，设置开始/结束日期。
- [ ] 将任务从待办更新为进行中、已完成并在 Issue/看板留下真实状态记录。
- [ ] 在 GitHub Wiki 建《系统设计说明》《开发记录》，写入学号姓名、技术选型、UML 用法、问题与解决。

### Task 6: 构建、部署与公网验证

- [ ] 推送完整代码与 UML/截图到 GitHub；若令牌具备 workflow 权限则启用 Actions，否则记录权限限制并用可复现的本地构建脚本。
- [ ] 启动生产进程监听 `127.0.0.1:8765`（持久化数据库为 `data/booknest.db`）；运行 `python scripts/build_check.py`。
- [ ] 启动公网 HTTPS 临时隧道（Cloudflare Quick Tunnel 两次 429；Serveo 匿名隧道完成首次全流程验收，10 分钟过期后切换 Tunnelmole 并复核），保存当前/历史公网 URL；从公网返回 200 健康检查和页面标题。
- [ ] 用公网地址完成借阅/归还的浏览器验证并截图，确认写入数据库，报告注明临时隧道性质。

### Task 7: 证据、报告与最终核验

- [ ] 导出用例图、类图、状态图 PNG；核对参与者/用例/关系、实体/多重性、状态/事件数量。
- [ ] 保存 Git 提交历史、分支图、冲突、GitHub Issues/Milestone/Wiki、CI/部署、公网功能截图。
- [ ] 生成含封面、目的、环境、内容步骤、结果、问题解决、总结、真实截图的实验报告 DOCX 与 PDF。
- [ ] 按原始要求逐项核验，列出未能完成项及客观原因；仅在证据通过后宣称完成。
