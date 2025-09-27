from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import logging

logger = logging.getLogger("event_receiver")

router = APIRouter()

# 存储接收到的事件（在实际项目中应该使用数据库）
received_events: List[Dict[str, Any]] = []
event_statistics = {
    "total_received": 0,
    "events_by_type": {},
    "events_by_stake": {},
    "last_received": None
}


class EventData(BaseModel):
    alarmID: str
    stakeNum: str
    reportCount: int
    eventTime: str
    eventType: str
    direction: int
    eventLevel: Optional[str] = None
    photoUrl: str
    videoUrl: Optional[str] = None
    remark1: Optional[str] = None
    remark2: Optional[str] = None
    remark3: Optional[str] = None


class EventResponse(BaseModel):
    success: bool
    message: str
    event_id: str
    received_at: str


@router.post("/receive", response_model=EventResponse)
async def receive_event(event: EventData):
    """
    接收事件数据
    
    模拟下游业务系统接收融合后的事件数据
    """
    try:
        logger.info(f"Received event {event.alarmID} of type {event.eventType} "
                   f"from stake {event.stakeNum}")
        
        # 记录接收时间
        received_at = datetime.now().isoformat()
        
        # 存储事件数据
        event_data = event.dict()
        event_data["received_at"] = received_at
        received_events.append(event_data)
        
        # 更新统计信息
        _update_statistics(event, received_at)
        
        # 模拟业务处理（可以添加更复杂的业务逻辑）
        await _process_business_logic(event)
        
        logger.info(f"Event {event.alarmID} processed successfully")
        
        return EventResponse(
            success=True,
            message="Event received and processed successfully",
            event_id=event.alarmID,
            received_at=received_at
        )
        
    except Exception as e:
        logger.error(f"Error processing event {event.alarmID}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/events")
async def get_received_events(limit: int = 100, event_type: Optional[str] = None, 
                            stake_num: Optional[str] = None):
    """
    获取接收到的事件列表
    
    支持按事件类型和桩号过滤
    """
    try:
        filtered_events = received_events.copy()
        
        # 按事件类型过滤
        if event_type:
            filtered_events = [e for e in filtered_events if e["eventType"] == event_type]
        
        # 按桩号过滤
        if stake_num:
            filtered_events = [e for e in filtered_events if e["stakeNum"] == stake_num]
        
        # 按接收时间倒序排序并限制数量
        filtered_events.sort(key=lambda x: x["received_at"], reverse=True)
        filtered_events = filtered_events[:limit]
        
        return {
            "success": True,
            "events": filtered_events,
            "total": len(filtered_events),
            "filters": {
                "event_type": event_type,
                "stake_num": stake_num,
                "limit": limit
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting events: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/events/{event_id}")
async def get_event_by_id(event_id: str):
    """根据事件ID获取事件详情"""
    try:
        event = next((e for e in received_events if e["alarmID"] == event_id), None)
        
        if not event:
            raise HTTPException(status_code=404, detail="Event not found")
        
        return {
            "success": True,
            "event": event
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting event {event_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_statistics():
    """获取事件接收统计信息"""
    try:
        return {
            "success": True,
            "statistics": event_statistics,
            "recent_events": received_events[-10:] if received_events else []
        }
        
    except Exception as e:
        logger.error(f"Error getting statistics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/events")
async def clear_events():
    """清空接收到的事件数据"""
    try:
        global received_events, event_statistics
        
        cleared_count = len(received_events)
        received_events.clear()
        
        # 重置统计信息
        event_statistics = {
            "total_received": 0,
            "events_by_type": {},
            "events_by_stake": {},
            "last_received": None
        }
        
        logger.info(f"Cleared {cleared_count} events")
        
        return {
            "success": True,
            "message": f"Cleared {cleared_count} events",
            "cleared_count": cleared_count
        }
        
    except Exception as e:
        logger.error(f"Error clearing events: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/export")
async def export_events(format: str = "json"):
    """导出事件数据"""
    try:
        if format.lower() == "json":
            return {
                "success": True,
                "format": "json",
                "data": received_events,
                "export_time": datetime.now().isoformat(),
                "total_events": len(received_events)
            }
        else:
            raise HTTPException(status_code=400, detail="Unsupported export format")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting events: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


def _update_statistics(event: EventData, received_at: str):
    """更新统计信息"""
    global event_statistics
    
    event_statistics["total_received"] += 1
    event_statistics["last_received"] = received_at
    
    # 更新事件类型统计
    event_type = event.eventType
    if event_type not in event_statistics["events_by_type"]:
        event_statistics["events_by_type"][event_type] = 0
    event_statistics["events_by_type"][event_type] += 1
    
    # 更新桩号统计
    stake_num = event.stakeNum
    if stake_num not in event_statistics["events_by_stake"]:
        event_statistics["events_by_stake"][stake_num] = 0
    event_statistics["events_by_stake"][stake_num] += 1


async def _process_business_logic(event: EventData):
    """模拟业务逻辑处理"""
    
    # 根据事件类型执行不同的业务逻辑
    if event.eventType == "01":  # 交通拥堵
        await _handle_traffic_jam(event)
    elif event.eventType == "15":  # 交通事故
        await _handle_traffic_accident(event)
    elif event.eventType == "11":  # 施工占道
        await _handle_construction(event)
    
    # 可以添加更多业务逻辑，如：
    # - 发送通知
    # - 更新交通管制措施
    # - 调用第三方系统
    # - 生成报警
    
    logger.info(f"Business logic processed for event {event.alarmID}")


async def _handle_traffic_jam(event: EventData):
    """处理交通拥堵事件"""
    logger.info(f"Processing traffic jam event {event.alarmID} at {event.stakeNum}")
    
    # 模拟业务处理
    if event.eventLevel == "5":  # 严重拥堵
        logger.warning(f"Severe traffic jam detected at {event.stakeNum}")
        # 可以触发紧急措施


async def _handle_traffic_accident(event: EventData):
    """处理交通事故事件"""
    logger.info(f"Processing traffic accident event {event.alarmID} at {event.stakeNum}")
    
    # 模拟紧急响应
    logger.warning(f"Traffic accident reported at {event.stakeNum}")
    # 可以自动通知救援部门


async def _handle_construction(event: EventData):
    """处理施工占道事件"""
    logger.info(f"Processing construction event {event.alarmID} at {event.stakeNum}")
    
    # 模拟交通管制更新
    logger.info(f"Construction activity detected at {event.stakeNum}")
    # 可以更新交通引导信息