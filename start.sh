#!/bin/bash

set -e

echo "=============================================="
echo "  项目管理系统 - Docker Compose 一键启动脚本"
echo "=============================================="

# 1. 配置 Docker 国内镜像源（解决拉取失败问题）
echo ""
echo "[1/5] 配置 Docker 国内镜像源..."
if [ ! -f /etc/docker/daemon.json ]; then
    cat > /etc/docker/daemon.json << 'EOF'
{
  "registry-mirrors": [
    "https://registry.cn-hangzhou.aliyuncs.com",
    "https://mirror.ccs.tencentyun.com",
    "https://docker.mirrors.ustc.edu.cn"
  ]
}
EOF
    echo "✅ 已配置 Docker 镜像源"
    systemctl daemon-reload
    systemctl restart docker
    echo "✅ Docker 服务已重启"
else
    echo "ℹ️ Docker 镜像源已配置"
fi

# 2. 提前拉取基础镜像（避免构建时失败）
echo ""
echo "[2/5] 拉取基础镜像..."
docker pull python:3.9-slim 2>/dev/null || echo "⚠️ Python 镜像拉取失败，将在构建时尝试"
docker pull node:20-alpine 2>/dev/null || echo "⚠️ Node 镜像拉取失败，将在构建时尝试"
docker pull nginx:alpine 2>/dev/null || echo "⚠️ Nginx 镜像拉取失败，将在构建时尝试"
docker pull mysql:8.0 2>/dev/null || echo "⚠️ MySQL 镜像拉取失败，将在构建时尝试"
echo "✅ 基础镜像拉取完成"

# 3. 构建并启动容器
echo ""
echo "[3/5] 构建并启动容器..."
cd "$(dirname "$0")"
docker compose up -d --build
echo "✅ 容器启动完成"

# 4. 等待 MySQL 启动
echo ""
echo "[4/5] 等待 MySQL 启动..."
MAX_WAIT=60
COUNT=0
while ! docker exec project_manager_mysql mysql -u pm_user -pProjectManager@2026 -e "SELECT 1" 2>/dev/null; do
    sleep 3
    COUNT=$((COUNT+3))
    if [ $COUNT -ge $MAX_WAIT ]; then
        echo "❌ MySQL 启动超时"
        exit 1
    fi
    echo "等待中... ($COUNT/$MAX_WAIT 秒)"
done
echo "✅ MySQL 启动成功"

# 5. 执行数据库迁移
echo ""
echo "[5/5] 执行数据库迁移..."
docker compose exec backend python manage.py migrate
echo "✅ 数据库迁移完成"

# 6. 创建管理员用户（如果不存在）
echo ""
echo "创建管理员用户..."
docker compose exec -e DJANGO_SUPERUSER_PASSWORD=admin backend python manage.py createsuperuser --username admin --email admin@example.com --noinput 2>/dev/null || echo "ℹ️ 管理员用户已存在"
echo "✅ 管理员用户创建完成"

# 显示完成信息
echo ""
echo "=============================================="
echo "  部署完成！"
echo "=============================================="
echo ""
echo "访问地址："
echo "  前端页面: http://localhost"
echo "  API接口:  http://localhost/api/v1/"
echo "  管理后台: http://localhost/admin/"
echo ""
echo "默认管理员账号："
echo "  用户名: admin"
echo "  密码: admin"
echo ""
echo "常用命令："
echo "  查看日志: docker compose logs -f"
echo "  停止服务: docker compose down"
echo "  重启服务: docker compose restart"
echo "=============================================="