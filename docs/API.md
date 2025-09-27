# API 文档

## 概述

事件融合服务提供REST API接口，用于接收前端算法上报的事件、进行融合处理，并转发至下游业务系统。

## 基础信息

- **基础URL**: `http://localhost:8000`
- **API版本**: `v1`
- **数据格式**: JSON
- **字符编码**: UTF-8

## 认证

当前版本不需要认证，生产环境中应添加适当的认证机制。

## 事件融合服务 API

### 1. 事件处理

**接口**: `POST /api/v1/event`

**描述**: 接收前端算法上报的事件，进行融合处理后发送至下游服务

**请求体**:
```json
{
    "alarmID": "K01001202509160001",
    "stakeNum": "K0+100",
    "reportCount": 1,
    "eventTime": "2025-09-16 10:26:00",
    "eventType": "01",
    "direction": 1,
    "eventLevel": "1",
    "photoUrl": "http://example.com/p.jpg",
    "videoUrl": "http://example.com/v.mp4",
    "remark1": null,
    "remark2": null,
    "remark3": null
}
```

**请求参数说明**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| alarmID | string | 是 | 事件唯一ID |
| stakeNum | string | 是 | 摄像头桩号 |
| reportCount | integer | 否 | 报警次数，默认1 |
| eventTime | string | 是 | 事件发生时间 |
| eventType | string | 是 | 事件类型编码 |
| direction | integer | 是 | 方向：0进，1出，2双向 |
| eventLevel | string | 否 | 拥堵等级（仅拥堵事件） |
| photoUrl | string | 是 | 事件图片URL |
| videoUrl | string | 否 | 事件视频URL |
| remark1-3 | string | 否 | 备用字段 |

**事件类型编码**:

| 编码 | 说明 |
|------|------|
| 01 | 交通拥堵 |
| 02 | 车流量检测 |
| 03 | 车速检测 |
| 04 | 抛洒物事件检测 |
| 05 | 逆行事件检测 |
| 06 | 机动车违法事件 |
| 07 | 异常停车事件 |
| 08 | 行人行走驻留事件 |
| 09 | 行人闯入事件检测 |
| 10 | 非机动车闯入事件检测 |
| 11 | 施工占道事件检测 |
| 12 | 起火/烟雾事件检测 |
| 13 | 车道路面检测 |
| 14 | 基础及周边设施检测 |
| 15 | 交通事故 |

**响应示例**:
```json
{
    "success": true,
    "message": "Event processed and sent successfully",
    "event_id": "K01001202509160001",
    "action": "created"
}
```

**响应参数说明**:

| 参数 | 类型 | 说明 |
|------|------|------|
| success | boolean | 处理是否成功 |
| message | string | 处理结果消息 |
| event_id | string | 事件ID |
| action | string | 处理动作：created/updated/suppressed/ignored |

### 2. 获取融合状态

**接口**: `GET /api/v1/status`

**描述**: 获取当前事件融合状态统计信息

**响应示例**:
```json
{
    "success": true,
    "message": "Fusion status retrieved successfully",
    "data": {
        "total_cached_events": 15,
        "events_by_type": {
            "01": 5,
            "07": 3,
            "15": 2
        },
        "events_by_stake": {
            "K1+000": 4,
            "K1+100": 3,
            "K0+800": 2
        },
        "suppression_status": {
            "K0+800": {
                "01": false,
                "07": true,
                "08": true
            }
        }
    }
}
```

### 3. 清理过期事件

**接口**: `POST /api/v1/cleanup`

**描述**: 手动清理过期的缓存事件

**响应示例**:
```json
{
    "success": true,
    "message": "Cleanup completed successfully",
    "data": {
        "cleaned_events": 5,
        "timestamp": "2025-09-27T16:15:00"
    }
}
```

### 4. 健康检查

**接口**: `GET /health`

**描述**: 检查服务健康状态

**响应示例**:
```json
{
    "status": "healthy",
    "timestamp": "2025-09-27T16:15:00",
    "service": "event-fusion-service",
    "version": "1.0.0"
}
```

### 5. 服务指标

**接口**: `GET /metrics`

**描述**: 获取服务运行指标

**响应示例**:
```json
{
    "events_processed_total": 1234,
    "events_by_type": {
        "01": 456,
        "07": 234
    },
    "events_by_stake": {
        "K1+000": 123
    },
    "active_suppressions": 5,
    "timestamp": "2025-09-27T16:15:00"
}
```

## 视频生成服务 API

### 基础URL: `http://localhost:8001`

### 1. 生成视频

**接口**: `POST /generate`

**描述**: 为指定事件生成视频片段

**请求体**:
```json
{
    "event_id": "K01001202509160001",
    "stake_num": "K1+000",
    "event_time": "2025-09-16 10:26:00",
    "duration": 30
}
```

**响应示例**:
```json
{
    "success": true,
    "message": "Video generated successfully",
    "video_url": "http://localhost:8001/static/videos/K01001202509160001.mp4",
    "duration": 30,
    "file_size": 5242880
}
```

### 2. 获取可用流

**接口**: `GET /streams`

**描述**: 获取可用的RTSP流列表

**响应示例**:
```json
{
    "success": true,
    "streams": {
        "K0+900": "rtsp://localhost:554/stream/cam01",
        "K0+800": "rtsp://localhost:554/stream/cam02"
    },
    "count": 5
}
```

### 3. 存储统计

**接口**: `GET /storage/stats`

**描述**: 获取视频存储统计信息

**响应示例**:
```json
{
    "success": true,
    "stats": {
        "final_videos": 123,
        "temp_videos": 5,
        "final_size_mb": 1024.50,
        "temp_size_mb": 50.25,
        "total_size_mb": 1074.75
    }
}
```

## 事件接收服务 API

### 基础URL: `http://localhost:8002`

### 1. 接收事件

**接口**: `POST /api/v1/receive`

**描述**: 接收融合后的事件数据

**请求体**: 与事件融合服务的事件格式相同

**响应示例**:
```json
{
    "success": true,
    "message": "Event received and processed successfully",
    "event_id": "K01001202509160001",
    "received_at": "2025-09-27T16:15:00"
}
```

### 2. 获取事件列表

**接口**: `GET /api/v1/events`

**描述**: 获取接收到的事件列表

**查询参数**:
- `limit`: 限制返回数量（默认100）
- `event_type`: 按事件类型过滤
- `stake_num`: 按桩号过滤

**响应示例**:
```json
{
    "success": true,
    "events": [...],
    "total": 50,
    "filters": {
        "event_type": "01",
        "stake_num": null,
        "limit": 100
    }
}
```

### 3. 获取统计信息

**接口**: `GET /api/v1/statistics`

**描述**: 获取事件接收统计信息

**响应示例**:
```json
{
    "success": true,
    "statistics": {
        "total_received": 1234,
        "events_by_type": {
            "01": 456,
            "07": 234
        },
        "events_by_stake": {
            "K1+000": 123
        },
        "last_received": "2025-09-27T16:15:00"
    },
    "recent_events": [...]
}
```

## 错误响应

所有API在发生错误时都会返回统一的错误格式：

```json
{
    "success": false,
    "message": "错误描述",
    "error": "详细错误信息"
}
```

常见HTTP状态码：
- `200`: 成功
- `400`: 请求参数错误
- `404`: 资源未找到
- `500`: 服务器内部错误
- `503`: 服务不可用

## 使用示例

### Python示例

```python
import requests

# 发送事件
event_data = {
    "alarmID": "TEST001",
    "stakeNum": "K1+000",
    "reportCount": 1,
    "eventTime": "2025-09-27 16:15:00",
    "eventType": "01",
    "direction": 1,
    "eventLevel": "3",
    "photoUrl": "http://example.com/photo.jpg"
}

response = requests.post(
    "http://localhost:8000/api/v1/event",
    json=event_data
)

print(response.json())
```

### curl示例

```bash
# 发送事件
curl -X POST "http://localhost:8000/api/v1/event" \
     -H "Content-Type: application/json" \
     -d '{
       "alarmID": "TEST001",
       "stakeNum": "K1+000",
       "eventTime": "2025-09-27 16:15:00",
       "eventType": "01",
       "direction": 1,
       "photoUrl": "http://example.com/photo.jpg"
     }'

# 获取状态
curl "http://localhost:8000/api/v1/status"
```