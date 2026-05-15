# 项目管理系统 — 后端接口文档（Django 3.2 + SQLite）

## 0. 文档依据与前端扫描说明

| 项 | 说明 |
|----|------|
| **前端工程** | `frontend/`（Vue 3 + Vite） |
| **前端开发约定** | `frontend_development_doc.md` §6.3（Base URL、响应结构、401/403、鉴权） |
| **数据模型** | `database-design.md` |
| **后端** | Python Django **3.2.23**，数据库 **SQLite** |

### 0.1 前端对接说明（HTTP 调用）

前端通过 `frontend/src/api/client.js`（Axios）、`frontend/src/api/paths.js`（路径前缀 **`VITE_API_PREFIX`**，默认 **`/api/v1`**）与各页面服务函数发起真实请求；鉴权与统一响应约定见下文 §1。

本文档所列路径与 **`database-design.md`** 字段（**snake_case**）及 `backend/core/urls_api.py` 路由一致。

---

## 1. 接口规则文档（全局约定）

本节为前后端必须共同遵守的规则；与 `frontend_development_doc.md` §6.3 一致部分不再重复赘述。

### 1.1 服务地址与版本前缀

| 环境 | Base URL（示例） | 说明 |
|------|------------------|------|
| 本地开发（Django 默认） | `http://127.0.0.1:8000` | `runserver` |
| API 根路径 | **`/api/v1/`** | 所有业务接口均挂在该前缀下（末尾斜杠与 Django `APPEND_SLASH` 保持一致） |

> **统一说明（避免 `/api/…` 与 `/api/v1/…` 混用）**  
> 本仓库 Django 仅在 `config/urls.py` 中挂载 **`path('api/v1/', include('core.urls_api'))`**。  
> 因此**不存在**无版本号的 **`/api/auth/login/`** 等路由；登录等接口的规范地址为 **`/api/v1/auth/login/`**。  
> 若其它项目使用 `/api/` 无前缀，属于该项目自有约定，需在该后端增加路由或在前端修改 `VITE_API_PREFIX`，**不在**本文档双轨维护。

**完整接口地址示例：**

```text
http://127.0.0.1:8000/api/v1/projects/
```

前端通过环境变量 **`VITE_API_BASE_URL`** 指向上述 Base URL（不带尾斜杠），请求路径拼接到 `/api/v1/...`。

### 1.2 协议与请求头

| 项 | 约定 |
|----|------|
| 协议 | HTTP/HTTPS |
| 字符编码 | UTF-8 |
| JSON 接口 `Content-Type` | `application/json` |
| 上传文件 | `multipart/form-data` |
| 语言（可选） | `Accept-Language: zh-CN` |

### 1.3 鉴权方式（二选一，团队固定一种）

**方案 A — Bearer Token（推荐 SPA）**

| 项 | 约定 |
|----|------|
| 请求头 | `Authorization: Bearer <access_token>` |
| 令牌获取 | 登录接口返回 `access`（短期）+ `refresh`（长期，可选） |
| 刷新 | `POST /api/v1/auth/token/refresh/` body `{ "refresh": "..." }` |
| 401 与刷新 | SPA 可在收到 **401** 时先调用刷新接口换取新 `access` 后**重试原请求**；刷新仍失败再清令牌并跳转登录（见 `frontend/src/api/client.js`） |
| 前端存储 | 优先内存 + `sessionStorage`；若用 `localStorage` 须评估 XSS（见前端开发文档） |

**方案 B — Session + CSRF（同源 Cookie）**

| 项 | 约定 |
|----|------|
| 会话 | `sessionid` Cookie（`HttpOnly`） |
| 写操作 | 携带 CSRF Token（Django `csrftoken` Cookie + `X-CSRFToken` 头） |
| 跨域 | 需 `CORS` + `SameSite` 等与部署域名一致 |

未登录或令牌失效访问需登录接口时，返回 **HTTP 401**。

### 1.4 统一响应结构

与前端约定一致，业务层使用 **`code` + `data` + `message`**（HTTP 状态码仍表示传输/鉴权层语义）。

**成功示例：**

```json
{
  "code": 0,
  "message": "ok",
  "data": {}
}
```

**失败示例：**

```json
{
  "code": 40001,
  "message": "参数校验失败",
  "errors": {
    "name": ["该字段不能为空。"]
  }
}
```

| `code` | 含义（示例） |
|--------|----------------|
| `0` | 成功 |
| `40001` | 请求参数错误 / 校验失败 |
| `40101` | 未登录或令牌无效 |
| `40301` | 无权限 |
| `40401` | 资源不存在 |
| `40901` | 冲突（唯一约束等） |
| `50001` | 服务器内部错误 |

> 实现说明：也可在 **`code !== 0` 时仍返回 HTTP 200**，由前端只认 `code`；**推荐** 失败时仍使用 **4xx/5xx HTTP 状态码**，与 `code` 同时表达，便于网关与监控。

### 1.5 分页约定

列表类接口统一查询参数与响应字段：

| 查询参数 | 类型 | 默认 | 说明 |
|----------|------|------|------|
| `page` | integer | `1` | 页码，从 1 开始 |
| `page_size` | integer | `20` | 每页条数，上限如 `100` |

**响应 `data` 推荐结构：**

```json
{
  "count": 120,
  "next": "http://127.0.0.1:8000/api/v1/projects/?page=2",
  "previous": null,
  "results": []
}
```

若项目极简，也可用 `{ "total", "items" }`，但需在实现层与前端统一。

### 1.5.1 角色与数据范围（RBAC）

| 角色 | 存储位置 | 取值 | 能力摘要 |
|------|----------|------|----------|
| **平台超级管理员** | `UserProfile.platform_role` | `super_admin` | 查看**全部**项目；**创建 / 删除**项目；指定项目的**项目管理员**；可将成员设为 `project_admin` |
| **平台普通用户** | 同上 | `member`（**注册默认**） | 仅能看到**自己已加入**的项目及其中任务、文件、日志等 |
| **项目管理员** | `ProjectMember.project_role` | `project_admin` | 由超级管理员在**创建项目**时指定首任管理员，或由超级管理员在成员上调整；可**邀请**普通成员（新成员角色固定为 `member`）；可**移出**成员（不可移出自己、不可移出项目负责人；与 `super_admin` 能力边界见 §3.4） |
| **项目普通成员** | `ProjectMember.project_role` | `member` | 参与项目内协作；任意普通用户均可被提升为 `project_admin`（仅超级管理员可操作） |

实现参考：`backend/core/access.py`、`promote_super_admin` 管理命令。`GET /api/v1/users/me/` 返回 `platform_role` 供前端展示与按钮显隐。

### 1.6 日期与时间格式

| 类型 | 格式 | 示例 |
|------|------|------|
| 日期 | ISO 8601 日期 | `"2026-05-07"` |
| 日期时间 | ISO 8601，推荐 UTC 带 `Z` 或明确东八区 | `"2026-05-07T09:12:00+08:00"` |

### 1.7 枚举值（与 `database-design.md` §9 一致）

接口 JSON 中传递 **存储值**（非中文），前端负责展示中文：

- **项目状态** `status`：`planning` | `active` | `archived`
- **任务看板状态** `status`：`todo` | `doing` | `done` | `closed`
- **任务优先级** `priority`：`high` | `medium` | `low`
- **活动日志类型** `log_type`：`task` | `file` | `project` | `other`
- **平台角色** `platform_role`（仅 `users/me`）：`super_admin` | `member`
- **项目内角色** `project_role`（成员表）：`project_admin` | `member`

### 1.8 字段命名

- JSON **建议使用 snake_case**，与 Django 模型字段一致。  
- 若前端统一 camelCase，可在 Axios 拦截器做转换，本文档仍以 **snake_case** 为准。

### 1.9 CORS（前后端分离）

开发环境：Vite 代理 `'/api' -> 'http://127.0.0.1:8000'`。  
生产环境：由 Nginx 反代或 Django `django-cors-headers` 配置允许的前端 Origin。

---

## 2. 页面 — 接口对照总表

| 前端路由/页面 | 源码位置 | 数据方式 | 主要接口（§3，前缀均为 `/api/v1/`） |
|---------------|----------|----------|-------------------------------------|
| `/login` | `views/Auth/Login.vue` | Pinia + HTTP | `POST .../auth/login/` |
| `/register` | `views/Auth/Register.vue` | HTTP | `POST .../auth/register/`；成功后前端可再调 `POST .../auth/login/` 自动登录 |
| `/` 仪表盘 | `views/Dashboard.vue` | Pinia + HTTP | `GET .../dashboard/summary/` |
| `/projects` | `views/Project/ProjectList.vue` | Pinia + HTTP | `GET/POST .../projects/` |
| `/projects/:id` | `views/Project/ProjectDetail.vue` | Pinia + HTTP | `GET/PATCH/DELETE .../projects/{id}/`、`GET/POST .../projects/{id}/members/`、`DELETE .../projects/{id}/members/{member_id}/` |
| `/tasks` | `views/Task/TaskBoardPage.vue` + `TaskBoard.vue` | Pinia + HTTP | `GET .../tasks/board/`、`GET/PATCH/DELETE .../tasks/{id}/`、评论 `GET/POST .../tasks/{id}/comments/` |
| `/files` | `views/File/FileCenter.vue` | Pinia + HTTP | `GET .../files/categories/`、`GET .../projects/{id}/files/`、`POST .../upload/`、`DELETE ...` |
| `/logs` | `views/Log/ActivityLogPage.vue` | Pinia + HTTP | `GET .../activity-logs/`、`POST .../activity-logs/export/` |
| `/profile` | `views/Profile.vue` | Pinia + HTTP | `GET/PATCH .../users/me/`、`POST .../auth/password/change/` |
| 顶栏通知 | `components/Layout/Header.vue` | Pinia + HTTP | `GET .../notifications/`、`PATCH` 已读 |
| 顶栏搜索 | `Header.vue` | HTTP | `GET .../search/`（结果跳转项目详情 / 任务看板带 `open_task` / 文件中心带 `file_id`） |

---

## 3. 接口明细

以下为 **真实 URL 路径**（相对 Base：`http://127.0.0.1:8000`）。`{id}` 为数值型主键，与 SQLite 自增 ID 一致。

### 3.1 认证 `auth`

#### `POST /api/v1/auth/register/` — 注册

| 项 | 说明 |
|----|------|
| 鉴权 | 不需要 |

**请求体**

| 字段 | 类型 | 必填 | 中文注释 |
|------|------|------|----------|
| `username` | string | 是 | 登录用户名 |
| `password` | string | 是 | 密码（明文经 HTTPS 传输；服务端哈希存储） |
| `email` | string | 否 | 邮箱 |
| `display_name` | string | 否 | 显示姓名（写入 `accounts_user_profile.display_name`） |

注册成功后 **`platform_role` 恒为 `member`**；平台超级管理员须由运维执行 `python manage.py promote_super_admin <用户名>` 等方式授予，不可通过注册自举。

**响应 `data`（示例）**

```json
{
  "user": {
    "id": 1,
    "username": "zhangsan",
    "email": "zhangsan@example.com",
    "display_name": "张三",
    "role": null
  }
}
```

---

#### `POST /api/v1/auth/login/` — 登录

| 项 | 说明 |
|----|------|
| 鉴权 | 不需要 |

**请求体**

| 字段 | 类型 | 必填 | 中文注释 |
|------|------|------|----------|
| `username` | string | 是 | 用户名 |
| `password` | string | 是 | 密码 |

**响应 `data`（方案 A JWT 示例）**

```json
{
  "access": "<jwt_access>",
  "refresh": "<jwt_refresh>",
  "user": {
    "id": 1,
    "username": "demo",
    "email": "demo@example.com",
    "display_name": "演示用户",
    "role": "项目经理",
    "avatar": ""
  }
}
```

---

#### `POST /api/v1/auth/logout/` — 登出（可选）

| 项 | 说明 |
|----|------|
| 鉴权 | 需要 |

服务端可将刷新令牌黑名单（若使用 JWT）或销毁 Session。

---

#### `POST /api/v1/auth/token/refresh/` — 刷新访问令牌

**请求体**：`{ "refresh": "..." }`  

**响应**：`{ "access": "..." }`（包装在统一 `data` 内）

---

#### `POST /api/v1/auth/password/change/` — 修改密码

| 项 | 说明 |
|----|------|
| 鉴权 | 需要（`Authorization: Bearer <access>`） |

**请求体**

| 字段 | 类型 | 必填 | 中文注释 |
|------|------|------|----------|
| `old_password` | string | 是 | 当前密码 |
| `new_password` | string | 是 | 新密码 |

**成功**：`data` 为空对象，`message` 如「密码已更新」。  
**失败**：原密码错误时返回校验错误（常见 HTTP **400**，字段 `old_password`）。

> 说明：修改密码后，旧 **access/refresh** 是否失效取决于 JWT 实现与黑名单策略；当前实现未强制吊销旧 refresh，生产环境可按安全要求扩展。

---

### 3.2 当前用户 `users`

#### `GET /api/v1/users/me/` — 个人资料（Profile 页）

**响应 `data`**

| 字段 | 类型 | 中文注释 |
|------|------|----------|
| `id` | integer | 用户 ID |
| `username` | string | 用户名 |
| `email` | string | 邮箱 |
| `display_name` | string | 显示姓名 |
| `platform_role` | string | `super_admin`（超级管理员）或 `member`（普通用户），注册恒为 `member` |
| `role` | string \| null | 业务展示标签（非权限来源） |
| `avatar` | string | 头像 URL 或路径 |

---

#### `PATCH /api/v1/users/me/` — 更新资料

**请求体（允许部分字段）**

| 字段 | 类型 | 中文注释 |
|------|------|----------|
| `display_name` | string | 显示姓名 |
| `email` | string | 邮箱 |
| `avatar` | string | 头像 URL 或空字符串（写入 `UserProfile.avatar`，最大长度与模型一致） |

---

### 3.2.1 平台管理 `admin`（仅 `platform_role=super_admin`）

用于**集中查看权限说明**与**维护用户平台角色**（`super_admin` / `member`）。与 Django Admin（`/admin/`）互补：业务权限以 `UserProfile.platform_role` 为准。

#### `GET /api/v1/admin/permission-catalog/`

**响应 `data`**：结构化说明（`platform_roles`、`project_roles`、`notes` 等），与当前后端实现同步；前端「平台权限」页用于展示。

#### `GET /api/v1/admin/users/`

**查询参数**：`page`、`page_size`、`search`（用户名 / 邮箱模糊）

**响应**：分页 `results`，单项含 `id`、`username`、`email`、`is_active`、`display_name`、`platform_role`、`date_joined`。

#### `GET /api/v1/admin/users/{id}/`

**响应 `data`**：同上单项。

#### `PATCH /api/v1/admin/users/{id}/`

**请求体（部分）**

| 字段 | 类型 | 说明 |
|------|------|------|
| `platform_role` | string | `super_admin` \| `member` |
| `is_active` | boolean | 是否允许登录；**不可将当前登录用户设为停用** |

**约束**：若系统中仅此一名 `super_admin`，**不可**将其降为 `member`（须先提拔其他用户）。

---

### 3.3 仪表盘 `dashboard`

#### `GET /api/v1/dashboard/summary/` — 仪表盘聚合数据

对应 `Dashboard.vue` 中统计卡片、饼图、成员负载、近期任务。

**响应 `data`（示例结构）**

```json
{
  "stats": {
    "project_count": 12,
    "task_count": 86,
    "completion_rate": 78
  },
  "task_status_pie": [
    { "name": "todo", "label": "待处理", "value": 18 },
    { "name": "doing", "label": "进行中", "value": 32 },
    { "name": "done", "label": "已完成", "value": 28 },
    { "name": "closed", "label": "已关闭", "value": 8 }
  ],
  "member_load": [
    { "user_id": 1, "name": "张三", "percent": 72 }
  ],
  "recent_tasks": [
    {
      "id": 502,
      "title": "看板列配置评审",
      "status": "doing",
      "status_label": "进行中",
      "project_id": 101,
      "project_name": "星云协作平台"
    }
  ]
}
```

> `completion_rate` 等业务口径需在实现时与产品确认（与 `database-design.md` §14 一致）。

---

### 3.4 项目 `projects`

#### `GET /api/v1/projects/` — 项目列表

**可见范围**：`super_admin` 返回库中全部项目；`member` 仅返回当前用户**已加入**的项目。

**查询参数**

| 参数 | 类型 | 中文注释 |
|------|------|----------|
| `search` | string | 按名称、描述模糊搜索 |
| `status` | string | 过滤项目状态 |
| `page` | integer | 分页 |
| `page_size` | integer | 每页条数 |

**`results` 单项字段**

| 字段 | 类型 | 中文注释 |
|------|------|----------|
| `id` | integer | 项目 ID |
| `name` | string | 项目名称 |
| `description` | string | 描述 |
| `status` | string | 状态存储值 |
| `status_label` | string | 可选，中文展示 |
| `member_count` | integer | 成员数 |
| `member_names` | string[] | 成员展示名列表（`display_name` 优先，否则 `username`），按加入时间排序 |
| `my_project_role` | string \| null | **当前登录用户**在本项目中的角色：`super_admin`（平台超管）\| `project_admin` \| `member`；若未加入且非超管则为 `null` |
| `updated_at` | string | 最近更新时间 |

---

#### `POST /api/v1/projects/` — 新建项目

**权限**：仅 **`platform_role=super_admin`** 可调。

**请求体**

| 字段 | 类型 | 必填 | 中文注释 |
|------|------|------|----------|
| `name` | string | 是 | 项目名称 |
| `description` | string | 否 | 描述 |
| `status` | string | 否 | 默认 `planning` |
| `project_admin_user_id` | integer | 是 | 被指定为**项目管理员**的用户 ID；该用户会自动加入项目且 `project_role=project_admin`，同时写入 `owner_id` |

**响应 `data`**：新建项目对象（含 `id`）。

---

#### `GET /api/v1/projects/{id}/` — 项目详情

**响应 `data`**：单项目完整字段；可扩展 `members` 预览数组。

---

#### `PATCH /api/v1/projects/{id}/` — 更新项目

**权限**：`super_admin` 或该项目的 **`project_admin`**。  
部分更新：`name`、`description`、`status`、`owner_id` 等（与模型对齐）。

#### `DELETE /api/v1/projects/{id}/` — 删除项目

**权限**：仅 **`super_admin`**。

**成功**：HTTP **200**，`data` 为空，`message` 如「已删除」。

---

#### `GET /api/v1/projects/{id}/members/` — 项目成员列表

**权限**：当前用户须能访问该项目（已加入成员或平台超管）。

**响应 `data`**：**数组**（非分页 `results` 包裹），每项字段如下。

| 字段 | 类型 | 中文注释 |
|------|------|----------|
| `id` | integer | **成员关系主键**（`ProjectMember.id`），邀请/移出等接口使用该 ID |
| `user_id` | integer | 用户 ID |
| `username` | string | 用户名 |
| `display_name` | string | 显示名 |
| `joined_at` | string | 加入时间 |
| `project_role` | string | `project_admin` \| `member` |

---

#### `GET /api/v1/projects/{id}/invite-candidates/` — 可邀请用户（选择用）

**权限**：`super_admin` 或该项目的 **`project_admin`**。

**查询参数**

| 参数 | 说明 |
|------|------|
| `q` | 可选；按登录名、显示名模糊匹配；不传则返回至多 **30** 条尚未加入本项目的活跃用户 |

**响应 `data.results`**：`{ id, username, display_name }[]`（不含已是本项目成员的用户）

---

#### `POST /api/v1/projects/{id}/members/` — 邀请成员

**权限**：`super_admin`（任意项目）或该项目的 **`project_admin`**。

**请求体**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `username` | string | 与 `user_id` 二选一 | 被邀请用户的**登录用户名**（忽略大小写）；若登录名未命中，则按**显示姓名**在全局**唯一**时解析到用户 |
| `user_id` | integer | 与 `username` 二选一 | 兼容旧客户端 |
| `project_role` | string | 否 | 仅 **`super_admin`** 可写 `project_admin`（用于指定/调整项目管理员）；**项目管理员**邀请时忽略此字段，恒为 `member` |

---

#### `DELETE /api/v1/projects/{project_id}/members/{member_id}/` — 移出项目成员

| 项 | 说明 |
|----|------|
| 鉴权 | 需要 |
| **权限** | **`super_admin`**（任意可访问项目）或该项目的 **`project_admin`** |

路径中的 **`member_id`** 为 **`ProjectMember` 主键**（与 `GET .../members/` 返回项中的 `id` 一致），**不是** `user_id`。

**约束**

- 不能移出**当前登录用户**自己。
- **非超管**的项目管理员：不能移出本项目的 **负责人**（`Project.owner`，与 `owner_id` 对应用户）。

**成功**：HTTP **200**，`data` 为空，`message` 如「已移出」。  
**失败**：无权限、违反约束或成员不存在时返回 **403** / **404**（与实现一致，以前端解析 `message` 为准）。

---

### 3.5 任务 `tasks`

#### `GET /api/v1/tasks/board/` — 看板专用聚合（推荐）

对应 `TaskBoardPage.vue`：一次按项目返回四列任务，减少请求次数。

**查询参数**

| 参数 | 类型 | 必填 | 中文注释 |
|------|------|------|----------|
| `project_id` | integer | 是 | 当前看板项目 |
| `assignee_q` | string | 否 | 负责人**模糊**匹配：登录名 `username` 或资料 **`display_name`**（`icontains`）；不传则不过滤 |
| `due_from` | string (YYYY-MM-DD) | 否 | 截止日期**下限**（含当日）；与 `due_to` 组合为闭区间 |
| `due_to` | string (YYYY-MM-DD) | 否 | 截止日期**上限**（含当日） |

若传入 **`due_from` 和/或 `due_to`**，仅返回 **`due_date` 非空**且落在区间内的任务（无截止日的任务不显示）。

---

```json
{
  "project_id": 101,
  "columns": [
    {
      "status": "todo",
      "title": "待处理",
      "tasks": []
    },
    {
      "status": "doing",
      "title": "进行中",
      "tasks": []
    },
    {
      "status": "done",
      "title": "已完成",
      "tasks": []
    },
    {
      "status": "closed",
      "title": "已关闭",
      "tasks": []
    }
  ]
}
```

**`tasks[]` 单项字段**

| 字段 | 类型 | 中文注释 |
|------|------|----------|
| `id` | integer | 任务 ID |
| `project_id` | integer | 项目 ID |
| `title` | string | 标题 |
| `description` | string | 描述 |
| `status` | string | 看板状态 |
| `priority` | string | 优先级 |
| `assignee_id` | integer \| null | 负责人用户 ID |
| `assignee_name` | string \| null | 负责人展示名（冗余） |
| `due_date` | string \| null | 截止日期 |
| `comments_count` | integer | 评论数（由 `tasks` 应用信号维护） |
| `attachments_count` | integer | 附件数（关联 `ProjectFile.task` 时由 `pm_files` 信号在文件增删/改任务时维护） |
| `sort_order` | integer | 列内排序 |

---

#### `GET /api/v1/tasks/` — 任务列表（备选）

**查询参数**：`project_id`、`status`、`assignee_id`、**`assignee_q`**（与看板一致）、**`due_from` / `due_to`**（与看板一致）、`page`、`page_size`。

---

#### `POST /api/v1/tasks/` — 新建任务（可选）

**请求体**：`project_id`、`title`、`description`、`status`、`priority`、`assignee_id`、`due_date`。

---

#### `GET /api/v1/tasks/{id}/` — 任务详情

| 项 | 说明 |
|----|------|
| 鉴权 | 需要 |

**响应 `data`**：与看板中 `TaskSerializer` 一致的单任务对象（含 `comments_count`、`attachments_count` 等）。用于编辑抽屉等场景。

---

看板拖拽后调用：**更新 `status`**，必要时更新 **`sort_order`**。

**请求体（部分）**

| 字段 | 类型 | 中文注释 |
|------|------|----------|
| `status` | string | 新列状态 |
| `sort_order` | integer | 列内顺序 |

---

#### `DELETE /api/v1/tasks/{id}/` — 删除任务

| 项 | 说明 |
|----|------|
| 鉴权 | 需要 |
| **权限** | 用户须对任务所属项目有访问权限；具体写权限与创建/编辑任务一致（见后端 `TaskDetailView`） |

**成功**：HTTP **200**，`data` 为空，`message` 如「已删除」。  
删除后，关联文件的 `task` 外键为 **`SET_NULL`**（若模型如此）；**`Task.attachments_count`** 由 `pm_files` 信号在文件增删时维护。

---

#### `GET /api/v1/tasks/{id}/comments/` — 任务评论列表

#### `POST /api/v1/tasks/{id}/comments/` — 发表评论

**请求体**：`{ "content": "评论内容" }`

---

### 3.6 文件 `files`

#### `GET /api/v1/files/categories/` — 文件分类树/列表

对应左侧分类（`mockFileTree`）；可返回扁平列表由前端组树。

**`results` 单项**：`id`、`name`、`slug`、`sort_order`。

---

#### `GET /api/v1/projects/{project_id}/files/` — 某项目文件列表

**响应 `data`**：分页结构 `{ "count", "next", "previous", "results" }`（与 §1.5 一致）。

**查询参数**

| 参数 | 类型 | 中文注释 |
|------|------|----------|
| `category_id` | integer | 按分类过滤 |
| `search` | string | 按文件名 |

**`results` 单项**

| 字段 | 类型 | 中文注释 |
|------|------|----------|
| `id` | integer | 文件记录 ID |
| `original_name` | string | 原始文件名 |
| `size_bytes` | integer | 字节大小 |
| `size_label` | string | 可选，人类可读大小 |
| `category_id` | integer \| null | 分类 |
| `category_name` | string \| null | 分类名称 |
| `task_id` | integer \| null | 关联任务 |
| `mime_type` | string | MIME 类型（便于前端预览/展示） |
| `uploaded_at` | string | 上传时间 |
| `uploaded_by_name` | string \| null | 上传人 |

---

#### `POST /api/v1/projects/{project_id}/files/upload/` — 上传文件

| 项 | 说明 |
|----|------|
| Content-Type | `multipart/form-data` |

**表单字段**

| 字段 | 类型 | 必填 | 中文注释 |
|------|------|------|----------|
| `file` | file | 是 | 文件二进制 |
| `category_id` | integer | 否 | 分类 |
| `task_id` | integer | 否 | 关联任务 |

**响应 `data`**：新建的文件记录。

---

#### `GET /api/v1/files/{id}/download/` — 下载（重定向或流式）

返回文件流或签名 URL；权限：仅能下载有权限的项目文件。

---

#### `DELETE /api/v1/files/{id}/` — 删除文件记录

删除存储对象与数据库行（按权限）。

---

### 3.7 活动日志 `activity-logs`

#### `GET /api/v1/activity-logs/` — 日志列表

**查询参数**

| 参数 | 类型 | 中文注释 |
|------|------|----------|
| `project_id` | integer | 按项目 |
| `keyword` | string | 操作人/内容/类型模糊搜 |
| `log_type` | string | 类型过滤 |
| `from` | string | 开始时间 |
| `to` | string | 结束时间 |
| `page` | integer | 分页 |

**`results` 单项**

| 字段 | 类型 | 中文注释 |
|------|------|----------|
| `id` | integer | 日志 ID |
| `project_id` | integer \| null | 项目 |
| `actor_id` | integer \| null | 操作人 |
| `actor_name` | string | 展示姓名（可用快照） |
| `action` | string | 描述 |
| `log_type` | string | 类型 |
| `occurred_at` | string | 发生时间 |

---

#### `POST /api/v1/activity-logs/export/` — 导出 Excel / PDF

**请求体（示例）**：与列表相同筛选条件 + `format`: `xlsx` | `pdf`。

**响应**：文件下载流，或 `202` + 异步任务 ID（按实现选型）。

---

### 3.8 通知 `notifications`

#### `GET /api/v1/notifications/` — 通知列表

**查询参数**：`is_read`、`page`。

**`results` 单项**：`id`、`text`（或 `title`+`body`）、`is_read`、`created_at`。

---

#### `PATCH /api/v1/notifications/{id}/` — 标记已读

**请求体**：`{ "is_read": true }`

---

#### `POST /api/v1/notifications/read-all/` — 全部已读（可选）

---

### 3.9 全局搜索 `search`

#### `GET /api/v1/search/`

**查询参数**

| 参数 | 类型 | 中文注释 |
|------|------|----------|
| `q` | string | 关键词；**空或仅空白**时返回三组空数组 |
| `type` | string | `project` \| `task` \| `file` \| `all`（默认 `all`） |

**响应 `data`**：分组结果，结构如下。

| 键 | 类型 | 说明 |
|----|------|------|
| `projects` | array | 至多 20 条 |
| `tasks` | array | 至多 20 条 |
| `files` | array | 至多 20 条 |

**`projects[]` 单项**

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | integer | 项目 ID |
| `name` | string | 项目名称 |
| `status` | string | 项目状态存储值 |

**`tasks[]` 单项**

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | integer | 任务 ID |
| `title` | string | 标题 |
| `project_id` | integer | 所属项目 |
| `project_name` | string | 所属项目名称 |

**`files[]` 单项**

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | integer | 文件记录 ID |
| `original_name` | string | 原始文件名 |
| `project_id` | integer | 所属项目 |

**前端路由衔接（约定）**

- 项目：`/projects/{id}`
- 任务：`/tasks?project_id={project_id}&open_task={id}`（进入看板后打开编辑抽屉）
- 文件：`/files?project_id={project_id}&file_id={id}`（文件中心高亮该行）

---

## 4. HTTP 状态码与前端处理（对齐前端开发文档）

| HTTP | 场景 | 前端建议 |
|------|------|----------|
| 200 / 201 | 成功 | 解析 `code === 0` |
| 400 | 参数错误 | 展示 `message` / `errors` |
| 401 | 未认证 / access 过期 | 若有 **refresh**，可先 `POST .../auth/token/refresh/` 换 **access** 并重试；仍失败再清 token、跳转登录 |
| 403 | 无权限 | Toast |
| 404 | 资源不存在 | 提示或跳转 |
| 409 | 冲突 | 提示 |
| 500 | 服务端错误 | 通用错误页或 Toast |

---

## 5. Django 路由命名建议（实现参考）

可将 §3 中路径映射到 Django URLconf，例如：

- `path('api/v1/', include('api.v1.urls'))`
- 应用分包：`auth`、`users`、`dashboard`、`projects`、`tasks`、`files`、`audit`、`notifications`

具体 View 可使用 **Django REST framework**（需选择与 Django 3.2 兼容的 DRF 版本）或 Django `JsonResponse` 手写统一信封。

---

## 6. 修订记录

| 版本 | 日期 | 说明 |
|------|------|------|
| v1.2 | 2026-05-13 | `GET tasks/board/`、`GET tasks/`：可选查询参数 **`assignee_q`**、**`due_from`**、**`due_to`**（截止日期闭区间筛选，与前端任务管理页一致） |
| v1.1 | 2026-05-13 | 同步实现：`POST auth/password/change/`；`PATCH users/me` 增加 `avatar`；`DELETE projects/{project_id}/members/{member_id}/`；`DELETE tasks/{id}/`；`GET tasks/{id}/`；成员列表 `data` 为数组及 `id` 字段；全局搜索返回字段与前端路由约定；JWT 401 刷新重试说明；`mime_type` 与删除项目成功体说明 |
| v1.0 | 2026-05-07 | 初版：扫描 `frontend/src` 无真实调用；按页面+`database-design.md`+`frontend_development_doc.md` §6.3 推导接口与全局规则 |

---

**维护约定**：新增页面或后端资源时，同步更新 §2、§3，并在 §6 追加修订记录。
