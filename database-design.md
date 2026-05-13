# 项目管理系统 — 数据库设计说明（Django + SQLite）

## 1. 文档说明

| 项 | 说明 |
|----|------|
| **数据库引擎** | SQLite（Django 默认 `django.db.backends.sqlite3`） |
| **ORM** | Django ORM |
| **字符编码** | UTF-8 |
| **设计依据** | `frontend/src/mock/data.js` 及各业务页面所用字段；统计类仪表盘数据由查询聚合得到，不单建统计表 |
| **维护约定** | 后续新增表、字段、索引须同步修改本文档（版本号与修订记录见文末） |

### 1.1 与前端 Mock 的对应关系（概要）

| 前端 Mock 结构 | 数据库落点 |
|----------------|------------|
| `mockUser` | `auth_user` + `accounts_user_profile` |
| `mockProjects` | `projects_project`（`member_count` 建议由成员表聚合或维护冗余字段） |
| `mockTasks` | `tasks_task`（评论数、附件数来自子表 COUNT 或冗余字段） |
| `mockFiles` | `files_project_file` + `files_file_category` |
| `mockFileTree`（分类树） | `files_file_category` |
| `mockLogs` | `audit_activity_log` |
| `mockNotifications` | `notifications_notification` |
| `mockDashboard` | 实时 SQL 聚合 / 接口计算，不固化宽表 |

---

## 2. ER 关系概览（逻辑）

```
auth_user 1 —— 1 accounts_user_profile
auth_user 1 —— N projects_project_member —— N projects_project
projects_project 1 —— N tasks_task —— N tasks_task_comment
projects_project 1 —— N files_project_file  —— N files_file_category（分类字典）
tasks_task   0 —— N files_project_file（可选：附件归属任务）
auth_user    1 —— N audit_activity_log（操作人）
auth_user    1 —— N notifications_notification
```

---

## 3. Django 内置：用户表 `auth_user`

Django 默认认证用户表，字段含义以 Django 官方文档为准。与本项目相关的常用字段说明如下（仅注释业务含义，不改变 Django 定义）。

| 字段名（Django） | 类型（SQLite 映射） | 约束 | 中文注释 |
|------------------|---------------------|------|----------|
| `id` | INTEGER | PK，自增 | 用户主键 |
| `username` | VARCHAR(150) | UNIQUE，非空 | 登录用户名 |
| `password` | VARCHAR(128) | 非空 | 密码哈希 |
| `email` | VARCHAR(254) | 可空 | 电子邮箱 |
| `first_name` | VARCHAR(150) | 可空 | 名（可与扩展表「显示姓名」二选一策略） |
| `last_name` | VARCHAR(150) | 可空 | 姓 |
| `is_active` | BOOLEAN | 非空，默认真 | 是否启用 |
| `is_staff` | BOOLEAN | 非空 | 是否可登录管理后台 |
| `is_superuser` | BOOLEAN | 非空 | 是否超级管理员 |
| `date_joined` | DATETIME | 非空 | 注册时间 |
| `last_login` | DATETIME | 可空 | 最近登录时间 |

> **实现建议**：业务展示「姓名」可与 `first_name` 合并使用，或在扩展表中单独存 `display_name`。

---

## 4. 应用 `accounts` — 用户扩展表 `accounts_user_profile`

与 `auth_user` **一对一**扩展，承载前端 `mockUser` 中的角色、头像等（密码仍在 `auth_user`）。

| 字段名 | 类型 | 约束 | 中文注释 |
|--------|------|------|----------|
| `id` | BIGINT | PK，自增 | 主键 |
| `user_id` | BIGINT | FK → `auth_user.id`，UNIQUE，级联删除 | 关联内置用户 |
| `display_name` | VARCHAR(64) | 可空 | 显示姓名（前端展示优先） |
| `platform_role` | VARCHAR(32) | 非空，默认 `member` | 平台级：`super_admin`（超级管理员）\| `member`（普通用户）；**注册恒为 `member`** |
| `role` | VARCHAR(32) | 可空 | 业务展示标签（非权限来源），如「开发」 |
| `avatar` | VARCHAR(512) | 可空 | 头像 URL 或存储路径 |
| `created_at` | DATETIME | 非空 | 创建时间 |
| `updated_at` | DATETIME | 非空 | 更新时间 |

**索引**

| 索引名 | 字段 | 说明 |
|--------|------|------|
| `uniq_accounts_user_profile_user` | `user_id` | 一对一约束 |

---

## 5. 应用 `projects` — 项目表 `projects_project`

对应前端 `mockProjects`。

| 字段名 | 类型 | 约束 | 中文注释 |
|--------|------|------|----------|
| `id` | BIGINT | PK，自增 | 项目主键 |
| `name` | VARCHAR(200) | 非空 | 项目名称 |
| `description` | TEXT | 可空 | 项目描述 |
| `status` | VARCHAR(20) | 非空，默认 `planning` | 项目状态，见 §9.1 |
| `member_count` | INTEGER | 非空，默认 0 | 成员数量（可由中间表同步更新，便于列表展示） |
| `owner_id` | BIGINT | FK → `auth_user.id`，可空，PROTECT | 项目负责人（可选） |
| `created_at` | DATETIME | 非空 | 创建时间 |
| `updated_at` | DATETIME | 非空 | 最近更新时间（对应前端 `updatedAt`） |

**索引**

| 索引名 | 字段 | 说明 |
|--------|------|------|
| `idx_projects_project_status` | `status` | 按状态筛选 |
| `idx_projects_project_updated` | `updated_at` | 排序 |

---

## 6. 应用 `projects` — 项目成员表 `projects_project_member`

表达用户与项目的多对多关系；`mockProjects.memberCount` 可由 `COUNT(*)` 按 `project_id` 聚合得到。

| 字段名 | 类型 | 约束 | 中文注释 |
|--------|------|------|----------|
| `id` | BIGINT | PK，自增 | 主键 |
| `project_id` | BIGINT | FK → `projects_project.id`，级联删除 | 所属项目 |
| `user_id` | BIGINT | FK → `auth_user.id`，级联删除 | 成员用户 |
| `joined_at` | DATETIME | 非空 | 加入项目时间 |
| `project_role` | VARCHAR(32) | 可空，建议存枚举 | 项目内：`project_admin`（项目管理员）\| `member`（普通成员）；由超级管理员创建项目时指定首任管理员，或由超级管理员在成员上调整 |

**索引与唯一约束**

| 名称 | 说明 |
|------|------|
| `uniq_project_member_project_user` | `UNIQUE(project_id, user_id)` 同一用户在同一项目仅一条 |

---

## 7. 应用 `tasks` — 任务表 `tasks_task`

对应前端 `mockTasks`（`projectId`、`title`、`description`、`status`、`priority`、`assignee`、`dueDate`）；卡片上的 **评论数 / 附件数** 与本表冗余字段 **`comments_count`**、**`attachments_count`** 对齐：在 Django 中分别由 **`tasks.signals`**（`TaskComment` 增删）与 **`pm_files.signals`**（`ProjectFile` 与 `task_id` 关联的增删改）维护，勿依赖仅种子数据的手动回填。

| 字段名 | 类型 | 约束 | 中文注释 |
|--------|------|------|----------|
| `id` | BIGINT | PK，自增 | 任务主键 |
| `project_id` | BIGINT | FK → `projects_project.id`，级联删除 | 所属项目 |
| `title` | VARCHAR(255) | 非空 | 任务标题 |
| `description` | TEXT | 可空 | 任务描述 |
| `status` | VARCHAR(20) | 非空，默认 `todo` | 看板状态，见 §9.2 |
| `priority` | VARCHAR(10) | 非空，默认 `medium` | 优先级，见 §9.3 |
| `assignee_id` | BIGINT | FK → `auth_user.id`，可空，SET_NULL | 负责人（替代 mock 中字符串姓名） |
| `due_date` | DATE | 可空 | 截止日期 |
| `comments_count` | INTEGER | 非空，默认 0 | 评论条数；由 **`tasks.signals`** 在 `TaskComment` 保存/删除后回写 |
| `attachments_count` | INTEGER | 非空，默认 0 | 附件数；`files_project_file.task_id` 指向本任务时由 **`pm_files.signals`** 在文件保存/删除/更换任务后回写 |
| `sort_order` | INTEGER | 非空，默认 0 | 同一状态下排序（看板拖拽） |
| `created_by_id` | BIGINT | FK → `auth_user.id`，可空 | 创建人 |
| `created_at` | DATETIME | 非空 | 创建时间 |
| `updated_at` | DATETIME | 非空 | 更新时间 |

**索引**

| 索引名 | 字段 | 说明 |
|--------|------|------|
| `idx_tasks_task_project_status` | `project_id`, `status` | 看板按项目+状态查询 |

---

## 8. 应用 `tasks` — 任务评论表 `tasks_task_comment`

对应任务卡片上的「评论数」来源（前端 mock 为聚合数字）。

| 字段名 | 类型 | 约束 | 中文注释 |
|--------|------|------|----------|
| `id` | BIGINT | PK，自增 | 主键 |
| `task_id` | BIGINT | FK → `tasks_task.id`，级联删除 | 所属任务 |
| `author_id` | BIGINT | FK → `auth_user.id`，可空 | 评论人 |
| `content` | TEXT | 非空 | 评论内容 |
| `created_at` | DATETIME | 非空 | 评论时间 |

**索引**

| 索引名 | 字段 | 说明 |
|--------|------|------|
| `idx_tasks_task_comment_task` | `task_id` | 按任务加载评论 |

---

## 9. 枚举与字典

### 9.1 项目状态 `projects_project.status`（对应前端中文）

| 存储值 | 中文（前端展示） |
|--------|------------------|
| `planning` | 规划中 |
| `active` | 进行中 |
| `archived` | 已归档 |

### 9.2 任务看板状态 `tasks_task.status`

| 存储值 | 中文（看板列） |
|--------|----------------|
| `todo` | 待处理 |
| `doing` | 进行中 |
| `done` | 已完成 |
| `closed` | 已关闭 |

### 9.3 任务优先级 `tasks_task.priority`

| 存储值 | 中文 |
|--------|------|
| `high` | 高 |
| `medium` | 中 |
| `low` | 低 |

### 9.4 活动日志类型 `audit_activity_log.log_type`

| 存储值 | 中文 |
|--------|------|
| `task` | 任务 |
| `file` | 文件 |
| `project` | 项目 |
| `other` | 其他 |

---

## 10. 应用 `files` — 文件分类字典表 `files_file_category`

对应前端 `mockFileTree` 子节点（需求文档、设计稿、计划、技术资料）；「全部文件」为前端虚拟根，可不落库。

| 字段名 | 类型 | 约束 | 中文注释 |
|--------|------|------|----------|
| `id` | BIGINT | PK，自增 | 主键 |
| `name` | VARCHAR(64) | UNIQUE，非空 | 分类名称 |
| `slug` | VARCHAR(64) | UNIQUE，非空 | 英文标识（可选，便于接口） |
| `sort_order` | INTEGER | 非空，默认 0 | 排序 |

---

## 11. 应用 `files` — 项目文件表 `files_project_file`

对应前端 `mockFiles`；`size_label` 可由 `size_bytes` 格式化生成接口字段。  
**与任务附件计数**：当 **`task_id`** 非空或从非空改为空/更换任务时，Django 应用 **`pm_files.signals`** 会回写对应 **`tasks_task.attachments_count`**（见 §7）。

| 字段名 | 类型 | 约束 | 中文注释 |
|--------|------|------|----------|
| `id` | BIGINT | PK，自增 | 主键 |
| `project_id` | BIGINT | FK → `projects_project.id`，级联删除 | 所属项目 |
| `category_id` | BIGINT | FK → `files_file_category.id`，可空，PROTECT | 文件分类 |
| `task_id` | BIGINT | FK → `tasks_task.id`，可空，SET_NULL | 若作为任务附件则关联任务 |
| `original_name` | VARCHAR(255) | 非空 | 原始文件名（对应前端 `name`） |
| `storage_path` | VARCHAR(512) | 非空 | 服务器存储相对路径或对象存储键 |
| `size_bytes` | BIGINT | 非空，默认 0 | 文件大小（字节） |
| `mime_type` | VARCHAR(128) | 可空 | MIME 类型 |
| `uploaded_by_id` | BIGINT | FK → `auth_user.id`，可空 | 上传人 |
| `uploaded_at` | DATETIME | 非空 | 上传时间 |

**索引**

| 索引名 | 字段 | 说明 |
|--------|------|------|
| `idx_files_project_file_project` | `project_id` | 按项目列文件 |
| `idx_files_project_file_task` | `task_id` | 按任务列附件 |

---

## 12. 应用 `audit` — 活动日志表 `audit_activity_log`

对应前端 `mockLogs`；`actor_name_snapshot` 用于保留历史显示名（用户改名后仍可审计）。

| 字段名 | 类型 | 约束 | 中文注释 |
|--------|------|------|----------|
| `id` | BIGINT | PK，自增 | 主键 |
| `project_id` | BIGINT | FK → `projects_project.id`，可空，SET_NULL | 关联项目（全局日志可空） |
| `actor_id` | BIGINT | FK → `auth_user.id`，可空 | 操作人 |
| `actor_name_snapshot` | VARCHAR(64) | 可空 | 操作人姓名快照（对应前端 `actor` 展示） |
| `action` | VARCHAR(500) | 非空 | 操作描述文案 |
| `log_type` | VARCHAR(20) | 非空 | 日志类型，见 §9.4 |
| `occurred_at` | DATETIME | 非空 | 发生时间（对应前端 `time`） |
| `metadata` | TEXT | 可空 | JSON 扩展字段（可选，存对象 ID 等） |

**索引**

| 索引名 | 字段 | 说明 |
|--------|------|------|
| `idx_audit_log_project_time` | `project_id`, `occurred_at` | 按项目+时间筛选 |

---

## 13. 应用 `notifications` — 通知表 `notifications_notification`

对应前端 `mockNotifications`。

| 字段名 | 类型 | 约束 | 中文注释 |
|--------|------|------|----------|
| `id` | BIGINT | PK，自增 | 主键 |
| `user_id` | BIGINT | FK → `auth_user.id`，级联删除 | 接收用户 |
| `text` | VARCHAR(500) | 非空 | 通知正文 |
| `is_read` | BOOLEAN | 非空，默认假 | 是否已读 |
| `created_at` | DATETIME | 非空 | 创建时间 |

**索引**

| 索引名 | 字段 | 说明 |
|--------|------|------|
| `idx_notifications_user_read` | `user_id`, `is_read` | 未读筛选 |

---

## 14. 仪表盘统计（无独立表）

以下由查询实时计算即可，与前端 `mockDashboard` 对齐：

| 指标 | 计算方式示例 |
|------|----------------|
| `projectCount` | `COUNT`(`projects_project`) 按权限过滤 |
| `taskCount` | `COUNT`(`tasks_task`) |
| `completionRate` | `done+closed` / 总任务 * 100（定义需与产品一致） |
| 任务状态饼图 | 按 `tasks_task.status` 分组 `COUNT` |
| 成员负载 | 按 `assignee_id` 分组统计任务数或加权后再归一化为百分比（产品定义） |
| 近期任务列表 | 按 `updated_at` 排序 `LIMIT` |

---

## 15. 附录：与前端字段命名对照

| 前端字段 | 数据库字段（主表） |
|----------|---------------------|
| `projectId` | `tasks_task.project_id` / `files_project_file.project_id` |
| `updatedAt` | `projects_project.updated_at` |
| `dueDate` | `tasks_task.due_date` |
| `assignee`（字符串） | `tasks_task.assignee_id` → `auth_user` |
| `uploadedAt` | `files_project_file.uploaded_at` |
| `category`（字符串） | `files_file_category.name` 或 `category_id` |
| `sizeLabel` | 由 `size_bytes` 在接口层格式化 |
| `time`（日志） | `audit_activity_log.occurred_at` |

---

## 16. 修订记录

| 版本 | 日期 | 说明 |
|------|------|------|
| v1.1 | 2026-05-13 | §7 与 §11：`comments_count` / `attachments_count` 及带 `task_id` 的文件与任务附件计数；注明由 `tasks.signals`、`pm_files.signals` 维护 |
| v1.0 | 2026-05-07 | 初版：依据 `frontend/src/mock/data.js` 与页面结构整理表结构、字段中文注释及枚举 |

---

**维护提示**：新增或变更表/字段时，请在本文件对应章节增补表格行，并更新 §16 修订记录与版本号。
