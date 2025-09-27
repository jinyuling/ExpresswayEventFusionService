# 系统架构设计

## 1. 总体架构

### 1.1 架构概览

事件融合服务系统采用微服务架构，主要包含以下组件：

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端算法      │    │   事件融合服务   │    │   下游业务系统   │
│   (96路摄像头)  │───▶│                 │───▶│                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   视频生成服务   │
                       └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   存储与缓存     │
                       │   Redis/存储     │
                       └─────────────────┘
```

### 1.2 核心组件

1. **事件融合服务** (Event Fusion Service)
   - 核心业务逻辑处理
   - 事件去重和融合
   - 事件抑制规则
   - 高并发处理

2. **视频生成服务** (Video Service)
   - RTSP流录制
   - 视频片段生成
   - 存储管理

3. **事件接收服务** (Event Receiver)
   - 模拟下游业务系统
   - 事件数据接收
   - 业务逻辑处理

4. **缓存层** (Redis)
   - 事件状态缓存
   - 抑制规则缓存
   - 高速数据访问

## 2. 详细设计

### 2.1 事件融合服务架构

```
┌─────────────────────────────────────────────┐
│             事件融合服务                     │
├─────────────────────────────────────────────┤
│  API Layer (FastAPI)                        │
│  ├─ 事件接收接口                             │
│  ├─ 状态查询接口                             │
│  └─ 管理接口                                 │
├─────────────────────────────────────────────┤
│  Business Logic Layer                       │
│  ├─ 事件融合器 (EventFusionService)         │
│  ├─ 事件抑制器 (EventSuppressor)            │
│  └─ 事件缓存管理器 (EventCache)              │
├─────────────────────────────────────────────┤
│  Data Layer                                 │
│  ├─ Redis 缓存                              │
│  └─ 外部服务调用                             │
└─────────────────────────────────────────────┘
```

#### 2.1.1 核心类设计

**EventFusionService**: 事件融合核心逻辑
- `process_event()`: 主要事件处理入口
- `_process_fusion_event()`: 处理需要融合的事件
- `_handle_new_event()`: 处理新事件
- `_handle_fusion_update()`: 处理融合更新

**EventSuppressor**: 事件抑制器
- `should_suppress_event()`: 检查事件是否被抑制
- `apply_suppression_rules()`: 应用抑制规则
- `_apply_severe_jam_suppression()`: 严重拥堵抑制
- `_apply_construction_suppression()`: 施工占道抑制

**EventCache**: 事件缓存管理
- `store_event()`: 存储事件到缓存
- `get_cached_event()`: 获取缓存事件
- `set_suppression()`: 设置事件抑制
- `is_suppressed()`: 检查是否被抑制

### 2.2 事件融合算法

#### 2.2.1 融合键生成

```python
def get_fusion_key(event):
    stake_group = get_stake_group(event.stakeNum)
    return EventKey(
        eventType=event.eventType,
        direction=event.direction,
        stake_group=stake_group
    )
```

#### 2.2.2 时间窗口控制

```
事件时间线：
┌─────┬─────┬─────┬─────┬─────┬─────┬─────┬─────┐
│ T0  │ T1  │ T2  │ T3  │ T4  │ T5  │ T6  │ T7  │
└─────┴─────┴─────┴─────┴─────┴─────┴─────┴─────┘
  ▲     ▲                       ▲
  │     │                       │
事件1  静默窗口(60s)            新事件阈值(120s)
      │◄────────►│              │◄─────────►│
      忽略重复事件              作为新事件处理
```

#### 2.2.3 相邻桩号算法

```python
def get_stake_group(stake_num):
    """桩号分组算法"""
    stakes = ["K0+900", "K0+800", "K1+000", "K1+100", "K1+200"]
    index = stakes.index(stake_num)
    group_index = index // 2  # 每2个桩号为一组
    return f"group_{group_index}"
```

### 2.3 事件抑制设计

#### 2.3.1 抑制规则

1. **严重拥堵抑制规则**
   - 触发条件: `eventType=01 AND eventLevel=5`
   - 抑制事件: `07, 08, 09`
   - 影响范围: 当前桩号 + 相邻桩号
   - 抑制时长: 10分钟

2. **施工占道抑制规则**
   - 触发条件: `eventType=11`
   - 抑制事件: 除施工外的所有事件类型
   - 影响范围: 当前桩号 + 相邻桩号
   - 抑制时长: 30分钟

#### 2.3.2 抑制状态存储

```redis
# Redis键值设计
suppression:{stake_num} = ["07", "08", "09"]  # JSON数组
TTL = 600  # 10分钟过期
```

### 2.4 视频生成服务架构

```
┌─────────────────────────────────────────────┐
│             视频生成服务                     │
├─────────────────────────────────────────────┤
│  API Layer                                  │
│  ├─ 视频生成接口                             │
│  ├─ 流管理接口                               │
│  └─ 存储管理接口                             │
├─────────────────────────────────────────────┤
│  Video Processing Layer                     │
│  ├─ 视频生成器 (VideoGenerator)             │
│  ├─ 存储管理器 (VideoStorage)               │
│  └─ RTSP流管理器                            │
├─────────────────────────────────────────────┤
│  Storage Layer                              │
│  ├─ 临时存储 (/temp)                        │
│  ├─ 最终存储 (/final)                       │
│  └─ FFmpeg处理                              │
└─────────────────────────────────────────────┘
```

#### 2.4.1 视频生成流程

```
1. 接收视频生成请求
   ├─ event_id: 事件ID
   ├─ stake_num: 桩号
   ├─ event_time: 事件时间
   └─ duration: 视频时长

2. 计算录制时间
   ├─ start_time = event_time - 15秒
   └─ end_time = event_time + 15秒

3. 从RTSP流录制
   ├─ 获取桩号对应的RTSP URL
   ├─ 使用FFmpeg录制30秒视频
   └─ 保存到临时目录

4. 视频后处理
   ├─ 检查视频完整性
   ├─ 移动到最终目录
   └─ 生成访问URL

5. 返回结果
   └─ video_url: 视频访问地址
```

### 2.5 数据模型设计

#### 2.5.1 事件数据模型

```python
class Event(BaseModel):
    alarmID: str              # 事件唯一ID
    stakeNum: str             # 桩号
    reportCount: int          # 报警次数
    eventTime: str            # 事件时间
    eventType: EventType      # 事件类型枚举
    direction: Direction      # 方向枚举
    eventLevel: Optional[str] # 拥堵等级
    photoUrl: str             # 图片URL
    videoUrl: Optional[str]   # 视频URL
    remark1-3: Optional[str]  # 备用字段
```

#### 2.5.2 缓存数据模型

```python
class CachedEvent(BaseModel):
    event: Event              # 事件数据
    first_time: datetime      # 首次时间
    last_time: datetime       # 最后时间
    count: int                # 融合次数
    stake_nums: List[str]     # 参与桩号
```

## 3. 高并发设计

### 3.1 性能目标

- **并发支持**: 96路视频流并发
- **响应时间**: P95 < 100ms
- **吞吐量**: > 1000 req/s
- **可用性**: 99.9%

### 3.2 性能优化策略

#### 3.2.1 异步处理

```python
# 使用FastAPI的异步特性
@router.post("/event")
async def process_event(event: Event):
    result = await event_fusion_service.process_event(event)
    return result

# 异步HTTP客户端
async def _send_event_to_receiver(event: Event):
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=event.dict())
```

#### 3.2.2 缓存优化

```python
# Redis连接池
redis_client = redis.ConnectionPool(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    max_connections=50
)

# 批量操作
def batch_get_events(keys: List[str]):
    with redis_client.pipeline() as pipe:
        for key in keys:
            pipe.get(key)
        return pipe.execute()
```

#### 3.2.3 资源限制

```yaml
# Kubernetes资源限制
resources:
  requests:
    memory: "256Mi"
    cpu: "200m"
  limits:
    memory: "1Gi"
    cpu: "1000m"
```

### 3.3 扩展性设计

#### 3.3.1 水平扩展

```yaml
# HPA配置
spec:
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

#### 3.3.2 负载均衡

```yaml
# Service配置
spec:
  type: ClusterIP
  ports:
  - port: 8000
    targetPort: 8000
  selector:
    app: event-fusion-service
```

## 4. 容错设计

### 4.1 故障类型

1. **服务故障**
   - 事件融合服务不可用
   - 视频生成服务故障
   - 下游接收服务故障

2. **基础设施故障**
   - Redis缓存故障
   - 网络分区
   - 存储故障

3. **业务故障**
   - 无效事件数据
   - RTSP流中断
   - 磁盘空间不足

### 4.2 容错机制

#### 4.2.1 重试机制

```python
import asyncio
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10)
)
async def send_with_retry(url, data):
    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=data)
        response.raise_for_status()
        return response
```

#### 4.2.2 熔断器

```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
```

#### 4.2.3 降级策略

```python
async def send_event_with_fallback(event):
    try:
        return await send_to_primary_receiver(event)
    except Exception:
        # 降级：存储到本地队列
        await store_to_local_queue(event)
        return {"success": True, "fallback": True}
```

### 4.3 监控告警

#### 4.3.1 健康检查

```python
@app.get("/health")
async def health_check():
    checks = {
        "redis": await check_redis_connection(),
        "video_service": await check_video_service(),
        "receiver_service": await check_receiver_service()
    }
    
    healthy = all(checks.values())
    status_code = 200 if healthy else 503
    
    return JSONResponse(
        status_code=status_code,
        content={
            "status": "healthy" if healthy else "unhealthy",
            "checks": checks
        }
    )
```

#### 4.3.2 指标收集

```python
# Prometheus指标
from prometheus_client import Counter, Histogram, Gauge

events_processed = Counter('events_processed_total', 'Total processed events')
response_time = Histogram('response_time_seconds', 'Response time')
active_events = Gauge('active_cached_events', 'Active cached events')
```

## 5. 安全设计

### 5.1 网络安全

```yaml
# 网络策略
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: event-fusion-network-policy
spec:
  podSelector:
    matchLabels:
      app: event-fusion-service
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: allowed-client
    ports:
    - protocol: TCP
      port: 8000
```

### 5.2 数据安全

```python
# 数据验证
from pydantic import validator

class Event(BaseModel):
    alarmID: str
    
    @validator('alarmID')
    def validate_alarm_id(cls, v):
        if not re.match(r'^[A-Z0-9]+$', v):
            raise ValueError('Invalid alarm ID format')
        return v
```

### 5.3 访问控制

```python
# JWT认证（生产环境）
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import JWTAuthentication

jwt_authentication = JWTAuthentication(
    secret=SECRET_KEY,
    lifetime_seconds=3600,
    tokenUrl="auth/jwt/login"
)
```

## 6. 部署架构

### 6.1 容器化部署

```dockerfile
# 多阶段构建
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --user -r requirements.txt

FROM python:3.11-slim
COPY --from=builder /root/.local /root/.local
WORKDIR /app
COPY app/ ./app/
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]
```

### 6.2 Kubernetes部署

```yaml
# 部署策略
spec:
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
  replicas: 3
```

### 6.3 服务发现

```yaml
# Service配置
apiVersion: v1
kind: Service
metadata:
  name: event-fusion-service
spec:
  selector:
    app: event-fusion-service
  ports:
  - port: 8000
    targetPort: 8000
  type: ClusterIP
```