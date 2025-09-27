# GitHub部署说明

## 将项目部署到GitHub

### 1. 创建GitHub仓库

1. 登录GitHub账号
2. 点击"New repository"创建新仓库
3. 仓库名称：`highway-event-fusion-system`
4. 选择"Public"（公开）或"Private"（私有）
5. 不要初始化README（因为本地已有）

### 2. 连接远程仓库

```bash
# 添加远程仓库（替换YOUR_USERNAME为你的GitHub用户名）
git remote add origin https://github.com/YOUR_USERNAME/highway-event-fusion-system.git

# 推送代码到GitHub
git push -u origin main
```

### 3. 设置GitHub Actions（可选）

在`.github/workflows/`目录下创建CI/CD配置文件：

```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r services/event-fusion-service/requirements.txt
        pip install pytest requests
    
    - name: Run tests
      run: |
        python -m pytest tests/ -v
    
    - name: Build Docker images
      run: |
        docker build -t event-fusion-service ./services/event-fusion-service/
        docker build -t video-service ./services/video-service/
        docker build -t event-receiver ./services/event-receiver/
```

### 4. 更新README.md

添加项目徽章和GitHub仓库信息：

```markdown
# 高速公路事件融合服务系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/downloads/release/python-3110/)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/kubernetes-%23326ce5.svg?style=flat&logo=kubernetes&logoColor=white)](https://kubernetes.io/)

> 本项目是一个高并发的事件融合服务系统，专为高速公路道路监控设计。

## 🚀 快速开始

git clone https://github.com/YOUR_USERNAME/highway-event-fusion-system.git
cd highway-event-fusion-system
./scripts/setup.sh setup
```

### 5. 创建Release

1. 在GitHub仓库页面点击"Releases"
2. 点击"Create a new release"
3. Tag版本：`v1.0.0`
4. Release标题：`v1.0.0 - 初始发布`
5. 描述发布内容
6. 点击"Publish release"

### 6. 设置项目页面

1. 在GitHub仓库的Settings中
2. 找到"Pages"设置
3. 设置文档源为docs目录
4. 启用GitHub Pages

### 7. 添加项目标签

在GitHub仓库页面添加标签：
- `python`
- `fastapi`
- `docker`
- `kubernetes`
- `microservices`
- `event-processing`
- `traffic-monitoring`
- `high-concurrency`

## 🔗 仓库链接模板

完成设置后，你的项目将在以下地址可用：
- 仓库地址：`https://github.com/YOUR_USERNAME/highway-event-fusion-system`
- 文档地址：`https://YOUR_USERNAME.github.io/highway-event-fusion-system`
- Release页面：`https://github.com/YOUR_USERNAME/highway-event-fusion-system/releases`

## 📦 Docker Hub发布（可选）

```bash
# 登录Docker Hub
docker login

# 构建并推送镜像
docker build -t YOUR_DOCKERHUB_USERNAME/event-fusion-service:v1.0.0 ./services/event-fusion-service/
docker push YOUR_DOCKERHUB_USERNAME/event-fusion-service:v1.0.0

docker build -t YOUR_DOCKERHUB_USERNAME/video-service:v1.0.0 ./services/video-service/
docker push YOUR_DOCKERHUB_USERNAME/video-service:v1.0.0

docker build -t YOUR_DOCKERHUB_USERNAME/event-receiver:v1.0.0 ./services/event-receiver/
docker push YOUR_DOCKERHUB_USERNAME/event-receiver:v1.0.0
```

## ⚠️ 注意事项

1. 确保删除任何敏感信息（密码、密钥等）
2. 更新所有配置文件中的占位符
3. 检查所有URL和链接的正确性
4. 添加适当的LICENSE文件
5. 完善README.md文档