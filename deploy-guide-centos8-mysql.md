# 项目管理系统 - CentOS 8 + Docker Compose 生产环境部署文档

---

## 目录

1. [服务器环境准备](#一-服务器环境准备)
2. [配置 Docker 环境](#二-配置-docker-环境)
3. [上传项目代码](#三-上传项目代码)
4. [一键启动服务](#四-一键启动服务)
5. [手动启动步骤（可选）](#五-手动启动步骤可选)
6. [配置 HTTPS（可选）](#六-配置-https可选)
7. [故障排除](#七-故障排除)
8. [常用命令](#八-常用命令)

---

## 一、服务器环境准备

### 1.1 登录服务器

```bash
ssh root@your-server-ip
```

### 1.2 更新系统

```bash
# 更新系统包
dnf update -y

# 安装基础工具
dnf install -y wget curl git zip unzip gcc gcc-c++ make
```

### 1.3 配置防火墙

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

---

## 二、配置 Docker 环境

### 2.1 安装 Docker 和 Docker Compose

```bash
# 安装 Docker
dnf config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
dnf install -y docker-ce docker-ce-cli containerd.io

# 启动 Docker
systemctl start docker
systemctl enable docker

# 安装 Docker Compose
curl -SL https://github.com/docker/compose/releases/download/v2.24.6/docker-compose-linux-x86_64 -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# 验证安装
docker --version
docker-compose --version
```

### 2.2 配置国内镜像源（解决拉取失败问题）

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

## 三、上传项目代码

### 3.1 创建项目目录

```bash
mkdir -p /opt/project_manager
cd /opt/project_manager
```

### 3.2 上传项目代码

```bash
# 方法1：使用 Git 克隆（推荐）
git clone <你的仓库地址> .

# 方法2：上传压缩包（如果使用 FTP/SCP）
# 先将项目压缩包上传到 /tmp 目录
unzip /tmp/project_manager.zip -d /opt/project_manager/
```

### 3.3 配置前端环境变量（可选）

```bash
cd /opt/project_manager/frontend

# 创建生产环境配置文件（如需自定义 API 地址）
cat > .env.production << 'EOF'
VITE_API_BASE_URL=https://your-domain.com
VITE_API_PREFIX=/api/v1
EOF
```

---

## 四、一键启动服务

### 4.1 执行一键启动脚本

```bash
cd /opt/project_manager

# 赋予脚本执行权限
chmod +x start.sh

# 执行一键启动（自动完成所有配置）
./start.sh
```

### 4.2 启动脚本说明

`start.sh` 脚本会自动完成以下操作：
1. 配置 Docker 国内镜像源（如未配置）
2. 拉取基础镜像（Python、Node、Nginx、MySQL）
3. 构建并启动容器（MySQL + Django + Vue）
4. 等待 MySQL 启动完成
5. 执行数据库迁移
6. 创建默认管理员用户

### 4.3 部署完成信息

启动成功后会显示：

```
==============================================
  部署完成！
==============================================

访问地址：
  前端页面: http://localhost
  API接口:  http://localhost/api/v1/
  管理后台: http://localhost/admin/

默认管理员账号：
  用户名: admin
  密码: admin

常用命令：
  查看日志: docker-compose logs -f
  停止服务: docker-compose down
  重启服务: docker-compose restart
==============================================
```

---

## 五、手动启动步骤（可选）

如果需要手动控制每一步，可以按以下步骤操作：

### 5.1 提前拉取基础镜像

```bash
# 拉取基础镜像
docker pull python:3.9-slim
docker pull node:20-alpine
docker pull nginx:alpine
docker pull mysql:8.0

# 查看本地镜像
docker images
```

### 5.2 构建并启动容器

```bash
cd /opt/project_manager

# 构建镜像并启动容器
docker-compose up -d --build

# 查看容器状态
docker-compose ps

# 查看日志（如有问题）
docker-compose logs -f
```

### 5.3 等待 MySQL 启动

```bash
# 等待 MySQL 启动（约 30-60 秒）
sleep 30

# 测试 MySQL 连接
docker exec project_manager_mysql mysql -u pm_user -pProjectManager@2026 -e "SELECT 1"
```

### 5.4 执行数据库迁移

```bash
# 进入后端容器执行迁移
docker-compose exec backend python manage.py migrate

# 创建管理员用户
docker-compose exec -e DJANGO_SUPERUSER_PASSWORD=admin backend python manage.py createsuperuser --username admin --email admin@example.com --noinput
```

### 5.5 验证服务

```bash
# 测试后端 API
curl http://localhost:8000/api/v1/users/me/

# 测试前端页面
curl http://localhost/
```

---

## 六、配置 HTTPS（可选）

### 6.1 安装 Certbot

```bash
# 安装 EPEL 源
dnf install -y epel-release

# 安装 Certbot
dnf install -y certbot python3-certbot-nginx
```

### 6.2 获取 SSL 证书

```bash
# 获取证书（自动配置 Nginx）
certbot --nginx -d your-domain.com -d www.your-domain.com

# 设置自动续期
echo "0 0,12 * * * root python -c 'import random; import time; time.sleep(random.random() * 3600)' && certbot renew -q" | tee -a /etc/crontab
```

### 6.3 更新前端配置

```bash
cd /opt/project_manager/frontend

# 更新 API 地址为 HTTPS
cat > .env.production << 'EOF'
VITE_API_BASE_URL=https://your-domain.com
VITE_API_PREFIX=/api/v1
EOF

# 重新构建前端容器
docker-compose up -d --build frontend
```

---

## 七、故障排除

### 7.1 常见问题

| 问题 | 原因 | 解决方法 |
|------|------|----------|
| MySQL 连接失败 | 数据库服务未启动 | 等待 MySQL 容器启动完成 |
| Docker 镜像拉取失败 | 网络问题或镜像源配置错误 | 配置国内镜像源 |
| Nginx 502 错误 | 后端服务未启动 | 检查后端容器状态 |
| 前端无法访问 API | 跨域问题 | 检查 CORS 配置 |
| 容器启动失败 | 端口被占用 | 检查端口 80 是否已被占用 |

### 7.2 查看日志

```bash
# 查看所有容器日志
docker-compose logs -f

# 查看单个服务日志
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f mysql

# 查看 Docker 系统日志
journalctl -u docker
```

### 7.3 测试命令

```bash
# 测试数据库连接
docker-compose exec mysql mysql -u pm_user -pProjectManager@2026 -e "SELECT 1"

# 测试后端服务
curl -I http://localhost:8000/api/v1/users/me/

# 测试前端服务
curl -I http://localhost/

# 查看端口监听
netstat -tlnp | grep -E '80|443|8000|3306'

# 查看容器状态
docker-compose ps

# 查看 Docker 资源使用
docker stats
```

### 7.4 重置数据（开发环境）

```bash
# 停止并删除容器（保留数据卷）
docker-compose down

# 删除数据卷（谨慎操作，会清除所有数据）
docker-compose down -v

# 重新启动
docker-compose up -d --build
```

---

## 八、常用命令

### 8.1 服务管理

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose down

# 重启服务
docker-compose restart

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 查看日志（最近 50 行）
docker-compose logs --tail=50
```

### 8.2 容器操作

```bash
# 进入后端容器
docker-compose exec backend bash

# 进入数据库容器
docker-compose exec mysql bash

# 进入前端容器
docker-compose exec frontend bash

# 查看容器日志（实时）
docker-compose logs -f backend
docker-compose logs -f mysql
```

### 8.3 数据库操作

```bash
# 进入 MySQL 命令行
docker-compose exec mysql mysql -u pm_user -pProjectManager@2026 project_manager

# 备份数据库
docker-compose exec mysql mysqldump -u pm_user -pProjectManager@2026 project_manager > /backup/db_backup_$(date +%Y%m%d).sql

# 恢复数据库
cat /backup/db_backup.sql | docker-compose exec -T mysql mysql -u pm_user -pProjectManager@2026 project_manager
```

### 8.4 Django 管理命令

```bash
# 执行数据库迁移
docker-compose exec backend python manage.py migrate

# 创建管理员用户
docker-compose exec backend python manage.py createsuperuser

# 收集静态文件
docker-compose exec backend python manage.py collectstatic

# 查看 Django 命令帮助
docker-compose exec backend python manage.py help
```

### 8.5 Docker 镜像管理

```bash
# 查看本地镜像
docker images

# 删除未使用的镜像
docker image prune

# 强制重新构建镜像
docker-compose up -d --build --force-recreate
```

---

## 部署清单

| 步骤 | 命令 | 状态 |
|------|------|------|
| 更新系统 | `dnf update -y` | [ ] |
| 安装 Docker | `dnf install -y docker-ce` | [ ] |
| 配置镜像源 | 创建 /etc/docker/daemon.json | [ ] |
| 上传项目代码 | `git clone` 或 `unzip` | [ ] |
| 一键启动 | `./start.sh` | [ ] |
| 验证服务 | 访问 http://localhost | [ ] |
| 配置 HTTPS | `certbot --nginx` | [ ] |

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
    └── nginx.conf         # 前端 Nginx 配置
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
| `VITE_API_BASE_URL` | `http://localhost` | API 基础地址 |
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

**文档版本**：v2.0  
**创建日期**：2026-05-11  
**适用环境**：CentOS 8 + Docker Compose + MySQL 8.0