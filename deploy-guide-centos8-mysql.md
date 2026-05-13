# 项目管理系统 - CentOS 8 + Docker Compose 生产环境部署文档

---

## 目录

1. [预部署准备](#一-预部署准备)
2. [服务器环境准备](#二-服务器环境准备)
3. [配置 Docker 环境](#三-配置-docker-环境)
4. [上传项目代码](#四-上传项目代码)
5. [配置项目](#五-配置项目)
6. [一键启动服务](#六-一键启动服务)
7. [手动启动步骤（可选）](#七-手动启动步骤可选)
8. [配置 HTTPS（可选）](#八-配置-https可选)
9. [故障排除](#九-故障排除)
10. [常用命令](#十-常用命令)

---

## 一、预部署准备

### 1.1 需要准备的信息

在开始部署前，请准备好以下信息：

| 信息项 | 示例值 | 说明 |
|--------|--------|------|
| 服务器 IP 地址 | `175.178.28.60` | 腾讯云服务器的公网 IP |
| 域名（可选） | `your-domain.com` | 用于 HTTPS 访问 |
| GitHub 仓库地址 | `https://github.com/your-username/project-manager.git` | 项目代码仓库 |

### 1.2 配置清单

在部署过程中，需要替换以下配置项：

| 配置文件 | 需要替换的内容 | 示例值 |
|----------|----------------|--------|
| `frontend/.env.production` | `VITE_API_BASE_URL` | `http://175.178.28.60` |
| `backend/config/settings_production.py` | `ALLOWED_HOSTS` | `['your-domain.com', '1.2.3.4']` |
| 腾讯云安全组 | 入站规则 | 允许 22, 80, 443 端口 |

---

## 二、服务器环境准备

### 2.1 登录服务器

```bash
# 替换为你的服务器 IP 地址
ssh root@1.2.3.4
```

### 2.2 更新系统

```bash
# 更新系统包
dnf update -y

# 安装基础工具
dnf install -y wget curl git zip unzip gcc gcc-c++ make
```

### 2.3 配置防火墙

```bash
# 启动防火墙
systemctl start firewalld
systemctl enable firewalld

# 允许 SSH、HTTP、HTTPS
firewall-cmd --add-service=ssh --permanent
firewall-cmd --add-service=http --permanent
firewall-cmd --add-service=https --permanent

# 重新加载防火墙规则
firewall-cmd --reload

# 查看规则
firewall-cmd --list-all
```

### 2.4 配置腾讯云安全组（重要）

登录 [腾讯云控制台](https://console.cloud.tencent.com/)，配置安全组规则：

| 协议 | 端口 | 来源 | 说明 |
|------|------|------|------|
| TCP | 22 | 你的 IP 或 0.0.0.0/0 | SSH 登录 |
| TCP | 80 | 0.0.0.0/0 | HTTP 访问 |
| TCP | 443 | 0.0.0.0/0 | HTTPS 访问 |

---

## 三、配置 Docker 环境

### 3.1 安装 Docker 和 Docker Compose

```bash
# 安装 Docker
dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
dnf install -y docker-ce docker-ce-cli containerd.io

# 启动 Docker
systemctl start docker
systemctl enable docker

# 验证 Docker 安装
docker --version

# 验证 Docker Compose（Docker 2.x 内置）
docker compose version
```

### 3.2 配置国内镜像源（解决拉取失败问题）

```bash
# 创建 Docker daemon 配置文件
cat > /etc/docker/daemon.json << 'EOF'
{
  "registry-mirrors": [
    "https://registry.cn-hangzhou.aliyuncs.com",
    "https://mirror.ccs.tencentyun.com",
    "https://docker.mirrors.ustc.edu.cn"
  ]
}
EOF

# 重启 Docker 服务
systemctl daemon-reload
systemctl restart docker

# 验证配置
docker info | grep "Registry Mirrors"
```

---

## 四、上传项目代码

### 4.1 创建项目目录

```bash
mkdir -p /opt/project_manager
cd /opt/project_manager
```

### 4.2 上传项目代码

```bash
# 方法1：使用 Git 克隆（推荐）
# 替换为你的仓库地址
git clone https://github.com/your-username/project-manager.git .

# 方法2：上传压缩包（如果使用 FTP/SCP）
# 先将项目压缩包上传到 /tmp 目录
unzip /tmp/project_manager.zip -d /opt/project_manager/
```

---

## 五、配置项目

### 5.1 配置前端环境变量

```bash
cd /opt/project_manager/frontend

# 创建生产环境配置文件
# 替换为你的域名或服务器 IP
cat > .env.production << 'EOF'
VITE_API_BASE_URL=http://175.178.28.60
VITE_API_PREFIX=/api/v1
EOF
```

### 5.2 配置后端 Django 设置（可选）

```bash
cd /opt/project_manager/backend/config

# 查看当前配置
cat settings_production.py

# 如果需要修改 ALLOWED_HOSTS，可以编辑文件
# vim settings_production.py
```

### 5.3 配置说明

| 配置项 | 默认值 | 是否需要修改 |
|--------|--------|--------------|
| `VITE_API_BASE_URL` | `http://localhost` | **是**，改为你的域名 |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | **是**，添加你的域名/IP |
| `SECRET_KEY` | 预设值 | **推荐**，生产环境修改 |
| 数据库密码 | 预设值 | **推荐**，生产环境修改 |

---

## 六、一键启动服务

### 6.1 执行一键启动脚本

```bash
cd /opt/project_manager

# 赋予脚本执行权限
chmod +x start.sh

# 执行一键启动（自动完成所有配置）
./start.sh
```

### 6.2 启动脚本说明

`start.sh` 脚本会自动完成以下操作：
1. 配置 Docker 国内镜像源（如未配置）
2. 拉取基础镜像（Python、Node、Nginx、MySQL）
3. 构建并启动容器（MySQL + Django + Vue）
4. 等待 MySQL 启动完成
5. 执行数据库迁移
6. 创建默认管理员用户

### 6.3 部署完成信息

启动成功后会显示：

```
==============================================
  部署完成！
==============================================

访问地址：
  前端页面: http://你的服务器IP或域名
  API接口:  http://你的服务器IP或域名/api/v1/
  管理后台: http://你的服务器IP或域名/admin/

默认管理员账号：
  用户名: admin
  密码: admin

常用命令：
  查看日志: docker compose logs -f
  停止服务: docker compose down
  重启服务: docker compose restart
==============================================
```

---

## 七、手动启动步骤（可选）

如果需要手动控制每一步，可以按以下步骤操作：

### 7.1 提前拉取基础镜像

```bash
# 拉取基础镜像
docker pull python:3.9-slim
docker pull node:20-alpine
docker pull nginx:alpine
docker pull mysql:8.0

# 查看本地镜像
docker images
```

### 7.2 构建并启动容器

```bash
cd /opt/project_manager

# 构建镜像并启动容器
docker compose up -d --build

# 查看容器状态
docker compose ps

# 查看日志（如有问题）
docker compose logs -f
```

### 7.3 等待 MySQL 启动

```bash
# 等待 MySQL 启动（约 30-60 秒）
sleep 30

# 测试 MySQL 连接
docker exec project_manager_mysql mysql -u pm_user -pProjectManager@2026 -e "SELECT 1"
```

### 7.4 执行数据库迁移

```bash
# 进入后端容器执行迁移
docker compose exec backend python manage.py migrate

# 创建管理员用户
docker compose exec -e DJANGO_SUPERUSER_PASSWORD=admin backend python manage.py createsuperuser --username admin --email admin@example.com --noinput
```

### 7.5 验证服务

```bash
# 测试后端 API（替换为你的服务器 IP）
# 说明：/users/me/ 需携带登录后的 Bearer access；未带令牌将返回 401
curl -s -o /dev/null -w "%{http_code}" -H "Authorization: Bearer <access_token>" http://1.2.3.4:8000/api/v1/users/me/

# 可选：验证刷新令牌（返回新 access，见 api-documentation.md §3.1）
# curl -s -X POST http://1.2.3.4:8000/api/v1/auth/token/refresh/ -H "Content-Type: application/json" -d '{"refresh":"<refresh_token>"}'

# 测试前端页面（替换为你的服务器 IP）
curl http://1.2.3.4/
```

---

## 八、配置 HTTPS（可选）

### 8.1 安装 Certbot

```bash
# 安装 EPEL 源
dnf install -y epel-release

# 安装 Certbot
dnf install -y certbot python3-certbot-nginx
```

### 8.2 获取 SSL 证书

```bash
# 获取证书（替换为你的域名）
certbot --nginx -d your-domain.com -d www.your-domain.com

# 设置自动续期
echo "0 0,12 * * * root python -c 'import random; import time; time.sleep(random.random() * 3600)' && certbot renew -q" | tee -a /etc/crontab
```

### 8.3 更新前端配置

```bash
cd /opt/project_manager/frontend

# 更新 API 地址为 HTTPS（替换为你的域名）
cat > .env.production << 'EOF'
VITE_API_BASE_URL=http://175.178.28.60
VITE_API_PREFIX=/api/v1
EOF

# 重新构建前端容器
docker compose up -d --build frontend
```

---

## 九、故障排除

### 9.1 常见问题

| 问题 | 原因 | 解决方法 |
|------|------|----------|
| MySQL 连接失败 | 数据库服务未启动 | 等待 MySQL 容器启动完成 |
| Docker 镜像拉取失败 | 网络问题或镜像源配置错误 | 配置国内镜像源 |
| Nginx 502 错误 | 后端服务未启动 | 检查后端容器状态 |
| 前端无法访问 API | 跨域问题 | 检查 CORS 配置 |
| 容器启动失败 | 端口被占用 | 检查端口 80 是否已被占用 |

### 9.2 查看日志

```bash
# 查看所有容器日志
docker compose logs -f

# 查看单个服务日志
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f mysql

# 查看 Docker 系统日志
journalctl -u docker
```

### 9.3 测试命令

```bash
# 测试数据库连接
docker compose exec mysql mysql -u pm_user -pProjectManager@2026 -e "SELECT 1"

# 测试后端服务（替换为你的服务器 IP）
curl -I http://1.2.3.4:8000/api/v1/users/me/

# 测试前端服务（替换为你的服务器 IP）
curl -I http://1.2.3.4/

# 查看端口监听
netstat -tlnp | grep -E '80|443|8000|3306'

# 查看容器状态
docker compose ps

# 查看 Docker 资源使用
docker stats
```

### 9.4 重置数据（开发环境）

```bash
# 停止并删除容器（保留数据卷）
docker compose down

# 删除数据卷（谨慎操作，会清除所有数据）
docker compose down -v

# 重新启动
docker compose up -d --build
```

---

## 十、常用命令

### 10.1 服务管理

```bash
# 启动服务
docker compose up -d

# 停止服务
docker compose down

# 重启服务
docker compose restart

# 查看服务状态
docker compose ps

# 查看日志
docker compose logs -f

# 查看日志（最近 50 行）
docker compose logs --tail=50
```

### 10.2 容器操作

```bash
# 进入后端容器
docker compose exec backend bash

# 进入数据库容器
docker compose exec mysql bash

# 进入前端容器
docker compose exec frontend bash

# 查看容器日志（实时）
docker compose logs -f backend
docker compose logs -f mysql
```

### 10.3 数据库操作

```bash
# 进入 MySQL 命令行
docker compose exec mysql mysql -u pm_user -pProjectManager@2026 project_manager

# 备份数据库
docker compose exec mysql mysqldump -u pm_user -pProjectManager@2026 project_manager > /backup/db_backup_$(date +%Y%m%d).sql

# 恢复数据库
cat /backup/db_backup.sql | docker compose exec -T mysql mysql -u pm_user -pProjectManager@2026 project_manager
```

### 10.4 Django 管理命令

```bash
# 执行数据库迁移
docker compose exec backend python manage.py migrate

# 创建管理员用户
docker compose exec backend python manage.py createsuperuser

# 收集静态文件
docker compose exec backend python manage.py collectstatic

# 查看 Django 命令帮助
docker compose exec backend python manage.py help
```

### 10.5 Docker 镜像管理

```bash
# 查看本地镜像
docker images

# 删除未使用的镜像
docker image prune

# 强制重新构建镜像
docker compose up -d --build --force-recreate
```

---

## 部署清单

| 步骤 | 命令 | 需要替换的内容 | 状态 |
|------|------|----------------|------|
| 登录服务器 | `ssh root@1.2.3.4` | 服务器 IP | [ ] |
| 更新系统 | `dnf update -y` | 无 | [ ] |
| 配置安全组 | 腾讯云控制台操作 | 无 | [ ] |
| 安装 Docker | `dnf install -y docker-ce` | 无 | [ ] |
| 配置镜像源 | 创建 /etc/docker/daemon.json | 无 | [ ] |
| 上传项目代码 | `git clone <仓库地址>` | 仓库地址 | [ ] |
| 配置前端 | 创建 .env.production | 域名/IP | [ ] |
| 一键启动 | `./start.sh` | 无 | [ ] |
| 验证服务 | 访问 http://你的IP | 服务器 IP | [ ] |
| 配置 HTTPS | `certbot --nginx` | 域名 | [ ] |

---

## 项目结构

```
project_manager/
├── docker-compose.yml      # Docker Compose 配置
├── start.sh               # 一键启动脚本
├── backend/
│   ├── Dockerfile         # 后端镜像配置
│   ├── requirements.txt   # Python 依赖
│   └── config/
│       └── settings_production.py  # 生产环境配置
└── frontend/
    ├── Dockerfile         # 前端镜像配置
    ├── nginx.conf         # 前端 Nginx 配置
    └── .env.production    # 前端环境变量
```

---

## 环境变量说明

### Docker Compose 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `MYSQL_ROOT_PASSWORD` | `ProjectManager@2026` | MySQL root 密码 |
| `MYSQL_DATABASE` | `project_manager` | 数据库名称 |
| `MYSQL_USER` | `pm_user` | 数据库用户名 |
| `MYSQL_PASSWORD` | `ProjectManager@2026` | 数据库密码 |
| `SECRET_KEY` | `project-manager-django-secret-key-change-in-production-2026` | Django 密钥 |

### 前端环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `VITE_API_BASE_URL` | `http://localhost` | **需要修改**，API 基础地址 |
| `VITE_API_PREFIX` | `/api/v1` | API 路径前缀 |

---

## 安全建议

1. **修改默认密码**：生产环境请修改以下默认密码
   - MySQL root 密码
   - 数据库用户密码
   - Django SECRET_KEY
   - 管理员密码

2. **禁用 SSH 密码登录**：使用密钥登录

3. **配置防火墙**：只开放必要的端口（22、80、443）

4. **启用 HTTPS**：使用 Let's Encrypt 免费证书

5. **定期备份**：定期备份数据库和代码

6. **更新系统**：定期更新系统和依赖包

7. **限制容器权限**：生产环境使用非 root 用户运行容器

---

## 性能优化建议

1. **调整容器资源限制**：根据服务器配置调整 CPU 和内存限制
2. **配置 MySQL 缓存**：根据内存大小调整 innodb_buffer_pool_size
3. **启用 Gzip 压缩**：在 Nginx 中配置 gzip 压缩
4. **配置静态文件缓存**：设置合理的缓存时间
5. **使用 CDN**：将静态资源托管到 CDN

---

**文档版本**：v2.2  
**创建日期**：2026-05-11  
**适用环境**：CentOS 8 + Docker Compose + MySQL 8.0  

**v2.2 修订**：§7.5 验证后端 API 时补充 `Authorization: Bearer` 说明及可选 `auth/token/refresh/` 示例，与 `api-documentation.md` 鉴权约定一致。