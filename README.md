# BookNest 栖书 · 图书借阅管理系统

> **实验2 DevCloud｜基于项目管理平台的软件系统完整开发实践**
> 作者：**王家浩**　学号：**2024214372**　班级：13002403　日期：2026-12-21

**BookNest** 是一个面向校园阅读场景的轻量图书借阅 Web 应用：读者可以搜索馆藏、收藏、借阅、续借、归还并查看自己的阅读记录；管理员可以维护馆藏并查看流通数据。项目从需求、UML、Git 分支冲突、项目管理、编码测试一直到公网部署形成完整闭环。

[项目仓库](https://github.com/mike-sl-ig/BookNest-dev) · [Sprint 1 工作项](https://github.com/mike-sl-ig/BookNest-dev/milestone/1) · [UML 图集](docs/uml/README.md) · [真实界面截图](docs/evidence/screenshots) · [系统设计说明](wiki/系统设计说明.md) · [开发记录](wiki/开发记录.md)

> **公网验收地址（报告成稿时在线）**：<https://szl43g-ip-125-86-165-170.tunnelmole.net> （**Tunnelmole 免费临时 HTTPS 隧道**，真实浏览器可直接进入 BookNest。此前首次公网全流程验收使用 Serveo 匿名 HTTPS 隧道，10 分钟自动过期后已迁移；两者均为临时地址，若已回收请按下方“运行”在本机启动，限制说明见实验报告。）

![BookNest 馆藏发现](docs/evidence/screenshots/22-catalog-final.png)

<table>
<tr>
<td width="50%"><img src="docs/evidence/screenshots/04-borrow-success.png" alt="借阅成功回执"></td>
<td width="50%"><img src="docs/evidence/screenshots/09-loans-mixed.png" alt="我的借阅：借阅中、已续借、已归还"></td>
</tr>
<tr>
<td><img src="docs/evidence/screenshots/23-admin-final-dashboard.png" alt="馆藏运营中心"></td>
<td><img src="docs/evidence/screenshots/12-book-new-modal.png" alt="新增馆藏图书表单"></td>
</tr>
</table>

## 功能亮点

- **账号与权限**：注册 / 登录 / 退出；PBKDF2-HMAC-SHA256 密码摘要（随机盐 210,000 次）；随机会话令牌 + HttpOnly Cookie；读者与管理员服务端强制鉴权。
- **馆藏发现**：按书名、作者、ISBN、出版社搜索；按 6 大分类筛选；仅看可借；推荐 / 书名 / 出版年排序；响应式书卡、收藏爱心与库存徽标。
- **借阅闭环**：30 天借期；最多同时借 5 本；每笔最多续借 1 次、在原到期日上 +15 天；逾期不可续借；确认归还后回补库存；重复借阅/重复归还/无库存均有清晰提示。
- **我的借阅**：借阅中、已续借、已逾期、已归还四状态徽标与剩余天数提示；续借、确认归还；关键词搜索 + 状态筛选，含结果计数与空状态。
- **馆藏运营中心**：馆藏品种、在借数、注册读者、逾期提醒；馆藏可借率进度；新增 / 编辑 / 下架 / 恢复图书；全部借阅动态；修改总册数不得低于在借数。
- **数据持久化**：SQLite 六表 + WAL + 外键 + 部分唯一索引；真实事务写入；重启后用户/借阅/馆藏仍保留；种子数据只在空库首次写入。
- **无第三方运行依赖**：后端仅 Python 3.11+ 标准库，前端原生 HTML/CSS/JS，不用安装数据库或 npm 包。

## 技术栈

| 层次 | 技术 |
|---|---|
| 前端 | HTML5、CSS3（墨绿 + 暖纸 + 琥珀设计系统）、原生 ES2020 SPA |
| 后端 | Python 3.11 `ThreadingHTTPServer`、REST/JSON、Cookie 会话、PBKDF2 |
| 数据库 | SQLite 3（WAL 模式、外键约束、事务） |
| 测试 | `unittest` 36 项；Playwright Core + Microsoft Edge 无头浏览器端到端 |
| 版本控制 | Git 2.54、GitHub 公共仓库 `mike-sl-ig/BookNest-dev` |
| 项目管理 | GitHub Issues + Sprint 1 Milestone + 类型/状态标签 + 指派 |
| 构建/部署 | `scripts/build_check.py` 零依赖自检与 ZIP；Tunnelmole / Serveo 免费临时 HTTPS 隧道 |

## 快速开始

环境：**Python 3.11+**；可选 **Node.js 22+**（仅用于 `node --check` 与浏览器验收脚本）。Windows / Linux / macOS 命令一致。

```powershell
# 在仓库根目录（Windows PowerShell）
python -X utf8 run.py --host 127.0.0.1 --port 8877
# 浏览器打开 http://127.0.0.1:8877
```

```bash
# Linux / macOS 等价命令
python3 -X utf8 run.py --host 127.0.0.1 --port 8877
```

首次启动自动创建 `data/booknest.db` 并写入 16 本馆藏、6 个分类和演示账户。可选环境变量：`HOST`、`PORT`、`BOOKNEST_DB`（例如 `BOOKNEST_DB=/var/lib/booknest/booknest.db`）。

### 演示账号

| 角色 | 学号 / 账号 | 密码 | 说明 |
|---|---|---|---|
| 管理员 | `2024214372` | `BookNest@2026` | 王家浩；具备读者全部能力 + 图书管理与统计 |
| 示例读者 | `2024000001` | `Reader@2026` | 用于体验读者视角、借空最后一本演示库存 |

> 登录页“课程演示通道”可一键填入。以上仅为课程演示凭据，不用于生产。注册的新用户默认是读者角色。

## 界面预览

| 登录与注册 | 我的借阅（借阅中 / 已续借 / 已归还） |
|---|---|
| ![登录页](docs/evidence/screenshots/00-login.png) | ![借阅记录](docs/evidence/screenshots/09-loans-mixed.png) |
| **馆藏运营中心** | **编辑图书** |
| ![管理后台](docs/evidence/screenshots/23-admin-final-dashboard.png) | ![编辑图书](docs/evidence/screenshots/14-book-edit-modal.png) |
| **阅读记录筛选** | **注册新读者** |
| ![借阅筛选](docs/evidence/screenshots/28-loan-filters-final.png) | ![注册表单](docs/evidence/screenshots/20-register-form.png) |

全部真实截图（含登录、搜索、借阅成功回执、归还确认、新增/下架/恢复、示例读者缺货、退出等）见 [`docs/evidence/screenshots/`](docs/evidence/screenshots)。

## 项目结构

```text
BookNest-dev/
├── app/
│   ├── domain.py          # 借期/续借规则/状态派生（纯函数，可单测）
│   ├── security.py        # PBKDF2 密码哈希、随机会话令牌、摘要
│   ├── database.py        # SQLite 模式、索引、WAL、外键连接
│   ├── seed.py            # 6 分类 / 16 本书 / 演示账号
│   ├── service.py         # LibraryService：认证、馆藏、借阅、收藏、统计
│   └── server.py          # ThreadingHTTPServer、路由、Cookie、统一错误
├── static/
│   ├── index.html         # 登录注册 + 应用壳（语义化结构）
│   ├── styles.css         # 响应式设计、封面配色、组件样式
│   ├── app.js             # SPA 状态、API、模板、表单、弹窗、toast
│   └── favicon.svg
├── tests/
│   ├── test_domain.py     # 领域规则 9 项
│   ├── test_security.py   # 密码/令牌 3 项
│   ├── test_service.py    # 临时 SQLite 服务集成 16 项
│   └── test_http_api.py   # 真实本地 HTTP 往返 8 项
├── scripts/build_check.py # 编译/JS 语法/36 项测试/证据校验/ZIP 打包
├── wiki/                  # GitHub Wiki 两篇 Markdown 源文档
├── docs/
│   ├── uml/               # 用例图、类图、状态图（SVG 源 + PNG + 生成脚本）
│   ├── evidence/git/      # 分支图、冲突原文/diff、解决后的双亲合并
│   ├── evidence/pm/       # GitHub Issues/Milestone 各阶段 API 快照
│   ├── evidence/build/    # 构建报告与完整日志
│   ├── evidence/test/     # 36 项 unittest 原始日志
│   ├── evidence/screenshots/ # Playwright 真实浏览器截图
│   └── superpowers/       # 设计说明与实施计划
├── run.py                 # 启动入口
└── requirements.txt       # 说明：运行依赖为空（仅标准库）
```

## 关键业务规则

| 规则 | 值 / 行为 | 代码位置 |
|---|---|---|
| 借期 | 借出时刻 + 30 天 | `app.domain.LOAN_PERIOD_DAYS` |
| 续借 | 每笔最多 1 次；未逾期时在原 `due_at` 上 +15 天 | `app.domain.renewal_decision` / `renew_due_date` |
| 在借上限 | 每个用户同时最多 5 笔 active | `app.service.borrow_book` |
| 库存 | 借出事务扣 1；归还事务 +1 且不超过总册数 | `borrow_book` / `return_loan` |
| 状态 | 已归还；未到期且续借次数 0=借阅中；未到期且已续借=已续借；`now > due_at`=已逾期 | `app.domain.loan_state` |
| 权限 | 管理员可代归还；仅本人可续借；管理接口要求 admin | `app.service` / `app.server` |
| 下架 | 软下架保留借阅历史；恢复后重新可见；已下架不可借/收藏 | `archive_book` / `restore_book` |

## API 摘要

| 方法 | 路径 | 权限 | 说明 |
|---|---|---|---|
| GET | `/api/health` | 公开 | 健康检查，返回服务名、版本、UTC 时间 |
| POST | `/api/auth/register` | 公开 | 注册读者并自动建立会话（201） |
| POST | `/api/auth/login` | 公开 | 学号密码登录，设置 HttpOnly Cookie |
| POST | `/api/auth/logout` | 公开 | 删除会话并清 Cookie |
| GET | `/api/auth/me` | 公开 | 当前用户或 `null` |
| GET | `/api/overview` | 公开 | 馆藏概览与借阅政策 |
| GET | `/api/categories` | 公开 | 分类及馆藏数量 |
| GET | `/api/books?q=&category=&availability=&sort=` | 公开 | 搜索、分类、仅可借筛选、排序；管理员加 `include_archived=1` 可见下架 |
| GET | `/api/books/<id>` | 公开 | 单本详情 |
| POST / PUT / DELETE | `/api/books`、`/api/books/<id>` | 管理员 | 新增 / 编辑 / 下架 |
| POST | `/api/books/<id>/restore` | 管理员 | 恢复上架 |
| GET | `/api/loans/my` | 登录 | 我的借阅及派生状态、剩余天数、是否可续借 |
| POST | `/api/loans` | 登录 | 借阅 `{book_id}` |
| POST | `/api/loans/<id>/renew` | 借阅人 | 续借 |
| POST | `/api/loans/<id>/return` | 借阅人 / 管理员 | 归还 |
| GET / POST / DELETE | `/api/favorites`、`/api/favorites/<id>` | 登录 | 查看 / 添加 / 取消收藏 |
| GET | `/api/admin/stats` | 管理员 | 馆藏运营统计 |
| GET | `/api/admin/loans` | 管理员 | 全部借阅记录 |

错误示例：`409 {"error":{"code":"OUT_OF_STOCK","message":"馆藏复本已全部借出，请稍后再试"}}`；未登录 401，越权 403，参数问题 422，资源不存在 404，非法 JSON 400。

## 测试与构建

```powershell
# 全部自动化测试（领域 + 安全 + 服务事务 + 真实 HTTP）
python -X utf8 -m unittest discover -s tests -v

# 可复现构建自检：Python 语法 → JS 语法 → 36 项测试 → PNG/源文件校验 → ZIP
python -X utf8 scripts/build_check.py
```

- 当前基线：**36 / 36 通过**（约 8 秒）；构建退出码 0，产物 `dist/booknest-1.0.0.zip`。
- 结果留存：[unittest.txt](docs/evidence/test/unittest.txt)、[build-report.json](docs/evidence/build/build-report.json)、[build.log](docs/evidence/build/build.log)。
- 浏览器测试使用本机 Playwright Core + Microsoft Edge 无头模式驱动真实页面与网络请求；共完成 30+ 断言，无 console error，原始截图在 `docs/evidence/screenshots/`。
- 构建覆盖范围说明：GitHub CLI 当前令牌只有 `repo/read:org/gist`，不含 `workflow`，故未启用 GitHub Actions 工作流；以仓库内可重复执行的构建脚本与日志作为构建证据，不用伪造的流水线截图。

## Git 工作流与冲突演练

```text
*   5ececb3 (main, origin/main) merge: 合并我的借阅筛选与搜索功能
|\
| * de399e4 (feature/loan-history-filters) feat: 我的借阅支持关键词搜索与状态筛选
* | 8f16c42 fix: 为我的借阅导航补充可访问性标签
|/
* ad9a6fb feat: 完成BookNest馆藏借阅管理响应式界面
* 9bc8e99 fix: 修正种子图书简介与封面配色列顺序
* 0879a4f feat: 提供可测试的HTTP JSON服务与权限路由
* 97d8447 feat: 实现SQLite馆藏借阅收藏与统计服务
* 0ca81f5 feat: 建立借阅领域策略与密码安全基础
* d18e88d docs: 编写BookNest设计说明与实施计划
* 61375bd Initial commit
```

- 分支图、带作者/日期的完整日志、冲突原文与 diff 见 [`docs/evidence/git/history.txt`](docs/evidence/git/history.txt) 等文件。
- 主分支 `8f16c42` 与功能分支 `de399e4` 都修改了 `static/index.html` 中“我的借阅”导航按钮同一行。`git merge --no-ff feature/loan-history-filters` 产生 `CONFLICT (content)`；人工同时保留主分支的 `aria-label` 与功能分支的 `title`、`aria-controls`，删除标记，重跑测试与浏览器后提交双亲合并 `5ececb3`。
- 所有提交作者为 `王家浩 <mike-sl-ig@users.noreply.github.com>`，已推送 `main` 与 `feature/loan-history-filters` 分支到 GitHub。

## 项目管理与 Wiki

- **迭代 Sprint 1 · 从设计到公网交付**：GitHub Milestone #1，开始 2026-12-21，结束 2026-12-27，包含 6 个 Task/Issue，全部指派给本人 `mike-sl-ig`。
- **状态流转**：`status:待办` → `status:进行中` → `status:已完成`，每个工作项有开始评论与完成证据评论；GitHub 关闭状态与标签同步。原始 API 快照：[backlog](docs/evidence/pm/01-backlog-created.json)、[in-progress](docs/evidence/pm/02-in-progress.json)、[dev-complete](docs/evidence/pm/03-dev-complete-design-running.json)，最终快照由交付时更新。
- **范围说明**：创建 GitHub Projects v2 / Actions 工作流需要 `project` / `workflow` OAuth scope，本机令牌无此权限且刷新被账户两步验证阻断；因此实际使用同一平台的 Issues + Milestone + 标签作为可审计的 Scrum 工作项与迭代跟踪，并如实记录限制。
- **Wiki 文档**：两篇完整文档的仓库源文件为 [`wiki/系统设计说明.md`](wiki/系统设计说明.md) 与 [`wiki/开发记录.md`](wiki/开发记录.md)。GitHub Wiki 的首个页面只能由已登录网页端初始化，命令行令牌无法创建；如 Wiki 标签页未发布，请直接阅读源码文档，限制与后续同步步骤已写入开发记录。
- **扩展体验**：本地零依赖构建、自动测试、PNG 证据校验、ZIP 打包已完成；未宣称存在未启用的流水线。

## UML 建模

| 用例图 | 类图 | 状态图 |
|---|---|---|
| ![用例图](docs/uml/use-case.png) | ![类图](docs/uml/class-diagram.png) | ![状态图](docs/uml/state-diagram.png) |

- 用例图：**3 个参与者、15 个用例**，管理员泛化读者，3 条 `«include»` 与 1 条 `«extend»`。
- 类图：**7 个领域类 + LibraryService**，含泛化、1 对多、多对多关联类 `Favorite`、依赖。
- 状态图：`Loan` 的 **4 个命名状态、7 条迁移 + 终止**，事件 [守卫] / 动作表格与实现规则一一对应。

三图均为独立绘制，SVG 源、高分辨率 PNG 与生成脚本在 [`docs/uml/`](docs/uml/README.md)。

## 与 `LibrarySystem` 半成品的关系

用户提供的 [LibrarySystem](https://github.com/mike-sl-ig/LibrarySystem) 是 Java/JSP/Servlet + MySQL + Tomcat 的课程半成品，包含图书、读者、借阅、罚款等业务。本项目保留其校园图书借阅领域与管理员/读者双角色目标，但架构、代码、界面均独立重构为 Python 标准库 + SQLite + 原生 SPA：

- 不再依赖外部 MySQL/Tomcat，启动更轻、更便于自动测试与临时公网部署；
- 重新梳理数据模型、权限边界、库存事务与状态机，新增借阅搜索筛选、逾期派生等能力；
- 未复制半成品代码；罚款模块列为后续方向，不在本期范围。

重构决策详见 [`wiki/开发记录.md`](wiki/开发记录.md) 问题 5。

## 公网部署说明

验证环境使用本机持久化 SQLite 实例，通过免费临时 HTTPS 隧道映射 `http://127.0.0.1:8877`。Cloudflare Quick Tunnel 两次申请均返回 429；随后采用 **Serveo 匿名 SSH 反向隧道** `https://ff007440bfe324d2-125-86-165-170.serveousercontent.com` 完成首次公网全流程验收（免费浏览器首次出现 “Continue to Site” 提示，点击后进入）。Serveo 匿名隧道在约 10 分钟后提示过期，因此切换至 **Tunnelmole**，报告成稿时在线入口为 **https://szl43g-ip-125-86-165-170.tunnelmole.net**；已重新确认公网 `/api/health` 返回 200 与 `service=BookNest`、首页 200，并在真实无头 Edge 登录既有验收读者，馆藏 17 本、“我的借阅”显示已归还《百年孤独》，无 console error。Tunnelmole 为只读复核，避免再次写入业务数据；完整借阅/归还库存回补证据保留于首次 Serveo 公网验收（`public-browser-result.json` 与 public-01…05 截图）。Tunnelmole 证据为 `public-tunnelmole-health.json`、`public-tunnelmole-check.json`、`tunnelmole-live-reader.png`。这些都是实验要求允许的临时公网方案，不等同于生产级 SLA：仅在本机服务与隧道进程存活时有效，地址可能回收；报告明确注明。生产部署可把同一仓库放到任意云主机/容器：

```bash
BOOKNEST_DB=/var/lib/booknest/booknest.db HOST=0.0.0.0 PORT=8877 python3 run.py
# 前置 Nginx/Caddy 反向代理与 HTTPS 证书
```

公网验收实测：`GET /api/health` 经公网 HTTPS 返回 200 与 `{"status":"ok","service":"BookNest","version":"1.0.0",...}`；通过公网 URL 登录测试读者“课程验收读者”，借阅《百年孤独》后库存由 2 → 1，续看“我的借阅”出现“借阅中”记录，再经确认归还后库存回补 2、状态变“已归还”。公网请求真实命中同一 SQLite 并持久化。证据见 `docs/evidence/deploy/` 的报告、响应头与五张公网截图。

---

**作者：王家浩　学号：2024214372　重庆邮电大学 · 软件工程学院**
实验2 DevCloud｜基于项目管理平台的软件系统完整开发实践｜2026-12-21
