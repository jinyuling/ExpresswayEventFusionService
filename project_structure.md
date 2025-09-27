services/
├── event-fusion-service/          # 事件融合服务
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI应用主入口
│   │   ├── models/                # 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── event.py           # 事件数据模型
│   │   │   └── response.py        # 响应模型
│   │   ├── services/              # 业务逻辑
│   │   │   ├── __init__.py
│   │   │   ├── event_fusion.py    # 事件融合核心逻辑
│   │   │   ├── event_cache.py     # 事件缓存管理
│   │   │   └── event_suppressor.py # 事件抑制逻辑
│   │   ├── utils/                 # 工具类
│   │   │   ├── __init__.py
│   │   │   ├── logger.py          # 日志配置
│   │   │   └── config.py          # 配置管理
│   │   └── routers/               # API路由
│   │       ├── __init__.py
│   │       └── events.py          # 事件处理API
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
├── video-service/                 # 视频生成服务
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── video_generator.py # 视频生成逻辑
│   │   │   └── storage.py         # 存储管理
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── config.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
├── event-receiver/                # 事件接收服务（模拟）
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── routers/
│   │       ├── __init__.py
│   │       └── receiver.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
docker/
├── docker-compose.yml             # 本地开发环境
└── docker-compose.prod.yml        # 生产环境
k8s/
├── namespace.yaml
├── configmap.yaml
├── redis.yaml
├── postgres.yaml
├── event-fusion-service.yaml
├── video-service.yaml
├── event-receiver.yaml
└── ingress.yaml
tests/
├── __init__.py
├── test_event_fusion.py           # 事件融合测试
├── test_video_generation.py       # 视频生成测试
└── integration_test.py            # 集成测试
scripts/
├── demo.py                        # 演示脚本
├── load_test.py                   # 负载测试
└── setup.sh                       # 环境设置脚本
docs/
├── API.md                         # API文档
├── ARCHITECTURE.md                # 架构设计文档
└── DEPLOYMENT.md                  # 部署文档