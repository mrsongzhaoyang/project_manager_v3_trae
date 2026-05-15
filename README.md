

# 项目管理系统 (Project Manager V3)

基于 Django 3.2 + Vue 3 + Vite 构建的项目管理前后端分离系统，支持项目管理、任务看板、文件管理、活动日志等功能。

## 技术栈

### 后端
- **Django 3.2** - Python Web 框架
- **SQLite** - 开发环境数据库（生产可切换 MySQL）
- **djangorestframework** - RESTful API
- **Simple JWT** - Token 认证

### 前端
- **Vue 3** - 渐进式前端框架
- **Vite** - 构建工具
- **Pinia** - 状态管理
- **Vue Router** - 路由管理
- **Tailwind CSS** - 样式框架

## 功能特性

| 模块 | 功能 |
|------|------|
| 🔐 认证 | 注册、登录、登出、Token 刷新、修改密码 |
| 👤 用户 | 个人资料管理、头像更新 |
| 📊 仪表盘 | 项目统计、任务概览、近期活动 |
| 📁 项目 | 项目 CRUD、成员管理、邀请成员 |
| 📋 任务 | 看板视图、列表视图、任务评论 |
| 📂 文件 | 文件上传下载、分类管理 |
| 📝 日志 | 活动记录、导出 Excel/PDF |
| 🔔 通知 | 站内通知、已读状态 |
| ⚙️ 管理 | 平台权限管理、用户管理（超级管理员） |

## 项目结构

```
├── backend/                 # Django 后端
│   ├── accounts/          # 用户认证模块
│   ├── projects/          # 项目管理模块
│   ├── tasks/            # 任务管理模块
│   ├── pm_files/         # 文件管理模块
│   ├── notifications/   # 通知模块
│   ├── auditlog/         # 活动日志模块
│   ├── core/            # 核心功能（仪表盘、搜索、权限）
│   └── config/          # 配置文件
│
├── frontend/              # Vue 3 前端
│   ├── src/
│   │   ├── api/         # API 客户端
│   │   ├── components/  # 公共组件
│   │   ├── views/       # 页面视图
│   │   ├── stores/     # Pinia 状态
│   │   ├── router/     # 路由配置
│   │   └── utils/      # 工具函数
│   └── public/          # 静态资源
│
├── docker-compose.yml    # Docker Compose 配置
├── start.sh             # 一键启动脚本
└── deploy-guide-centos8-mysql.md  # 部署文档
```

## 快速开始

### 前置要求

- Python 3.9+
- Node.js 20+
- Git

### 后端启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 执行迁移
python manage.py migrate

# 创建超级管理员
python manage.py createsuperuser

# 启动开发服务器
python manage.py runserver
```

后端服务运行在 http://localhost:8000

### 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务运行在 http://localhost:5173

### Docker 启动（推荐）

```bash
# 一键启动
chmod +x start.sh
./start.sh
```

访问 http://localhost 查看系统。

## 环境变量

### 后端 `.env`

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_ENGINE=django.db.backends.sqlite3
```

### 前端 `.env.development`

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## API 文档

详细接口说明请参考 [api-documentation.md](api-documentation.md)

数据库设计说明请参考 [database-design.md](database-design.md)

前端开发文档请参考 [frontend_development_doc.md](frontend_development_doc.md)

## 部署说明

开发环境使用 SQLite，生产环境建议使用 MySQL。

详细部署步骤请参考 [deploy-guide-centos8-mysql.md](deploy-guide-centos8-mysql.md)

### Docker 生产部署

```bash
# 构建镜像
docker build -t pm-v3 backend/

# 使用 Docker Compose 启动
docker compose up -d
```

## 测试

```bash
# 后端测试
cd backend
python manage.py test

# 前端测试
cd frontend
npm run test
```

## 许可证

MIT License

## 贡献指南

欢迎提交 Issue 和 Pull Request！

---

快速开始项目管理你的团队协作吧！🚀