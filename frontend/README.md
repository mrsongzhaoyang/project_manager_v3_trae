# 项目管理系统 · 前端（Vue 3 + Vite）

本目录为 SPA 源码，与仓库根目录 **`api-documentation.md`**（接口契约）、**`frontend_development_doc.md`**（前端设计/工程约定）配套使用。

## 环境变量

| 变量 | 说明 |
|------|------|
| `VITE_API_BASE_URL` | 后端站点根，**不含** `/api` 或 `/api/v1`（生产填完整域名；本地可留空走 Vite 代理） |
| `VITE_API_PREFIX` | API 版本前缀，默认 **`/api/v1`** |

可选路径覆盖（对接分叉后端时）：`VITE_PATH_ME`、`VITE_PATH_DASHBOARD` 等，见 `src/api/paths.js`。

## 常用命令

```bash
npm install
npm run dev
npm run build
```

## 鉴权与 HTTP

- 令牌与拦截器：**`src/api/client.js`**（含 access 过期时 **refresh 队列**与失败登出）。
- 业务请求封装：**`src/api/services.js`**，路径：**`src/api/paths.js`**。

完整路径、请求体与 RBAC 以 **`api-documentation.md`** 为准；字段命名以 **`database-design.md`**（snake_case）为准。

## 设计文档

- 页面与组件约定、§6.3 接口与错误处理：**`../frontend_development_doc.md`**
- 数据库与冗余字段说明：**`../database-design.md`**

---

以下为 Vite 模板保留的 Vue 3 文档链接，可作框架参考：

- [script setup](https://v3.vuejs.org/api/sfc-script-setup.html#sfc-script-setup)
- [Vue 工具链与 IDE](https://vuejs.org/guide/scaling-up/tooling.html#ide-support)
