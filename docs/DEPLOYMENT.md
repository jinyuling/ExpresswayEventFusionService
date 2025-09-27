# 部署文档

## 概述

本文档详细说明了事件融合服务系统的部署方法，包括本地开发环境、Docker容器化部署和Kubernetes生产环境部署。

## 系统要求

### 硬件要求

**最低配置**:
- CPU: 4核心
- 内存: 8GB
- 存储: 50GB
- 网络: 1Gbps

**推荐配置**:
- CPU: 8核心或更多
- 内存: 16GB或更多
- 存储: 200GB SSD
- 网络: 10Gbps

### 软件要求

- **操作系统**: Linux (Ubuntu 20.04+, CentOS 8+) 或 Windows 10+
- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **Kubernetes**: 1.24+ (生产环境)
- **Python**: 3.11+ (开发环境)
- **FFmpeg**: 4.0+ (视频处理)

## 快速开始

### 使用自动化脚本（推荐）

```bash
# 1. 克隆项目
git clone <repository-url>
cd doubleT

# 2. 运行设置脚本
chmod +x scripts/setup.sh
./scripts/setup.sh setup

# 3. 运行演示
./scripts/setup.sh demo
```

### 手动部署

```bash
# 1. 构建镜像
docker-compose -f docker/docker-compose.yml build

# 2. 启动服务
docker-compose -f docker/docker-compose.yml up -d

# 3. 验证服务
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health
```

## 本地开发环境

### 1. 环境准备

```bash
# 安装Python依赖
cd services/event-fusion-service
pip install -r requirements.txt

cd ../video-service
pip install -r requirements.txt

cd ../event-receiver
pip install -r requirements.txt
```

### 2. 启动Redis

```bash
# 使用Docker启动Redis
docker run -d --name redis -p 6379:6379 redis:7-alpine
```

### 3. 启动服务

```bash
# 终端1: 启动事件融合服务
cd services/event-fusion-service
python -m app.main

# 终端2: 启动视频生成服务
cd services/video-service
python -m app.main

# 终端3: 启动事件接收服务
cd services/event-receiver
python -m app.main
```

### 4. 验证部署

```bash
# 运行演示脚本
cd scripts
python demo.py
```

## Docker容器化部署

### 1. 目录结构

```
docker/
├── docker-compose.yml      # 开发环境配置
└── docker-compose.prod.yml # 生产环境配置
```

### 2. 开发环境部署

```bash
# 进入Docker目录
cd docker

# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f event-fusion-service
```

**服务端口映射**:
- 事件融合服务: `http://localhost:8000`
- 视频生成服务: `http://localhost:8001`
- 事件接收服务: `http://localhost:8002`
- Redis: `localhost:6379`
- PostgreSQL: `localhost:5432`

### 3. 生产环境部署

```bash
# 使用生产环境配置
docker-compose -f docker-compose.prod.yml up -d

# 扩展事件融合服务
docker-compose -f docker-compose.prod.yml up -d --scale event-fusion-service=3
```

### 4. 监控和管理

```bash
# 查看资源使用情况
docker stats

# 备份数据卷
docker run --rm -v event-fusion_redis_data:/data -v $(pwd):/backup alpine tar czf /backup/redis_backup.tar.gz /data

# 更新服务
docker-compose pull
docker-compose up -d
```

## Kubernetes生产环境部署

### 1. 先决条件

```bash
# 确保Kubernetes集群可用
kubectl cluster-info

# 安装Nginx Ingress Controller（如果没有）
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.1/deploy/static/provider/cloud/deploy.yaml
```

### 2. 构建和推送镜像

```bash
# 构建镜像
docker build -t your-registry/event-fusion-service:v1.0.0 ./services/event-fusion-service/
docker build -t your-registry/video-service:v1.0.0 ./services/video-service/
docker build -t your-registry/event-receiver:v1.0.0 ./services/event-receiver/

# 推送到镜像仓库
docker push your-registry/event-fusion-service:v1.0.0
docker push your-registry/video-service:v1.0.0
docker push your-registry/event-receiver:v1.0.0
```

### 3. 部署基础设施

```bash
# 创建命名空间
kubectl apply -f k8s/namespace.yaml

# 部署ConfigMap和Secret
kubectl apply -f k8s/configmap.yaml

# 部署Redis
kubectl apply -f k8s/redis.yaml

# 部署PostgreSQL
kubectl apply -f k8s/postgres.yaml

# 等待基础设施就绪
kubectl wait --for=condition=ready pod -l app=redis -n event-fusion --timeout=300s
kubectl wait --for=condition=ready pod -l app=postgres -n event-fusion --timeout=300s
```

### 4. 部署应用服务

```bash
# 更新镜像标签（如果需要）
sed -i 's/image: event-fusion-service:latest/image: your-registry\/event-fusion-service:v1.0.0/g' k8s/event-fusion-service.yaml
sed -i 's/image: video-service:latest/image: your-registry\/video-service:v1.0.0/g' k8s/video-service.yaml
sed -i 's/image: event-receiver:latest/image: your-registry\/event-receiver:v1.0.0/g' k8s/event-receiver.yaml

# 部署应用
kubectl apply -f k8s/event-fusion-service.yaml
kubectl apply -f k8s/video-service.yaml
kubectl apply -f k8s/event-receiver.yaml

# 部署Ingress
kubectl apply -f k8s/ingress.yaml
```

### 5. 验证部署

```bash
# 检查Pod状态
kubectl get pods -n event-fusion

# 检查服务状态
kubectl get svc -n event-fusion

# 检查Ingress
kubectl get ingress -n event-fusion

# 查看日志
kubectl logs -f deployment/event-fusion-service -n event-fusion
```

### 6. 访问服务

```bash
# 获取Ingress IP
kubectl get ingress -n event-fusion

# 配置本地hosts文件（如果使用域名）
echo "YOUR_INGRESS_IP event-fusion.local" >> /etc/hosts

# 测试访问
curl http://event-fusion.local/api/v1/event \
  -H "Content-Type: application/json" \
  -d '{"alarmID":"TEST001","stakeNum":"K1+000","eventTime":"2025-09-27 16:15:00","eventType":"01","direction":1,"photoUrl":"http://example.com/photo.jpg"}'
```

## 高可用部署

### 1. 多副本部署

```yaml
# 在各个服务配置中设置多副本
spec:
  replicas: 3  # 至少3个副本

# 配置Pod反亲和性
spec:
  template:
    spec:
      affinity:
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - event-fusion-service
              topologyKey: kubernetes.io/hostname
```

### 2. 数据备份

```bash
# Redis数据备份
kubectl exec -n event-fusion redis-pod-name -- redis-cli BGSAVE
kubectl cp event-fusion/redis-pod-name:/data/dump.rdb ./redis-backup-$(date +%Y%m%d).rdb

# PostgreSQL数据备份
kubectl exec -n event-fusion postgres-pod-name -- pg_dump -U postgres event_fusion > postgres-backup-$(date +%Y%m%d).sql
```

### 3. 滚动更新

```bash
# 更新镜像
kubectl set image deployment/event-fusion-service event-fusion-service=your-registry/event-fusion-service:v1.1.0 -n event-fusion

# 监控更新状态
kubectl rollout status deployment/event-fusion-service -n event-fusion

# 回滚（如果需要）
kubectl rollout undo deployment/event-fusion-service -n event-fusion
```

## 监控和日志

### 1. 日志收集

```bash
# 查看实时日志
kubectl logs -f deployment/event-fusion-service -n event-fusion

# 导出日志
kubectl logs deployment/event-fusion-service -n event-fusion > event-fusion-logs.txt
```

### 2. 监控指标

```bash
# 访问监控接口
curl http://localhost:8000/metrics
curl http://localhost:8001/storage/stats
curl http://localhost:8002/api/v1/statistics
```

### 3. 健康检查

```bash
# 检查所有服务健康状态
for port in 8000 8001 8002; do
  echo "Checking service on port $port:"
  curl -s http://localhost:$port/health | jq
done
```

## 故障排除

### 1. 常见问题

**问题1**: 服务启动失败
```bash
# 检查日志
docker-compose logs service-name

# 检查配置
docker-compose config

# 检查端口占用
netstat -tulpn | grep :8000
```

**问题2**: Redis连接失败
```bash
# 检查Redis状态
docker-compose exec redis redis-cli ping

# 检查网络连接
docker-compose exec event-fusion-service ping redis
```

**问题3**: 磁盘空间不足
```bash
# 清理旧的视频文件
curl -X POST http://localhost:8001/storage/cleanup

# 清理Docker镜像
docker system prune -f
```

### 2. 性能调优

**内存优化**:
```yaml
# 调整JVM参数（如果使用Java）
environment:
  - JAVA_OPTS=-Xmx2g -Xms1g

# 调整Redis内存限制
command: redis-server --maxmemory 1gb --maxmemory-policy allkeys-lru
```

**CPU优化**:
```yaml
# 增加worker进程数
environment:
  - WORKERS=4
  - WORKER_CLASS=uvicorn.workers.UvicornWorker
```

### 3. 数据恢复

```bash
# Redis数据恢复
docker-compose stop redis
docker cp redis-backup.rdb redis-container:/data/dump.rdb
docker-compose start redis

# PostgreSQL数据恢复
docker-compose exec postgres psql -U postgres -d event_fusion < postgres-backup.sql
```

## 安全配置

### 1. 网络安全

```yaml
# 使用内部网络
networks:
  internal:
    driver: bridge
    internal: true

# 只暴露必要端口
ports:
  - "8000:8000"  # 只暴露事件融合服务
```

### 2. 访问控制

```yaml
# 添加认证（生产环境）
environment:
  - JWT_SECRET=your-secret-key
  - API_KEY=your-api-key
```

### 3. TLS加密

```yaml
# 配置HTTPS
environment:
  - SSL_CERT=/etc/ssl/certs/server.crt
  - SSL_KEY=/etc/ssl/private/server.key
volumes:
  - ./certs:/etc/ssl/certs
  - ./keys:/etc/ssl/private
```

## 升级和维护

### 1. 版本升级

```bash
# 1. 备份数据
./scripts/setup.sh backup

# 2. 更新代码
git pull origin main

# 3. 重新构建镜像
docker-compose build

# 4. 滚动更新
docker-compose up -d
```

### 2. 定期维护

```bash
# 每日任务
curl -X POST http://localhost:8001/storage/cleanup
curl -X POST http://localhost:8000/api/v1/cleanup

# 每周任务
docker system prune -f
./scripts/setup.sh backup
```

### 3. 容量规划

**监控指标**:
- CPU使用率 < 70%
- 内存使用率 < 80%
- 磁盘使用率 < 85%
- 网络带宽 < 80%

**扩容策略**:
```bash
# 水平扩容
docker-compose up -d --scale event-fusion-service=5

# Kubernetes扩容
kubectl scale deployment event-fusion-service --replicas=5 -n event-fusion
```

## 联系支持

如果在部署过程中遇到问题，请：

1. 查看日志获取详细错误信息
2. 检查系统资源使用情况
3. 参考故障排除章节
4. 提交Issue到项目仓库