from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Any
from ..models.event import Event, EventResponse
from ..models.response import APIResponse
from ..services.event_fusion import event_fusion_service
from ..utils.logger import logger

router = APIRouter()


@router.post("/event", response_model=EventResponse)
async def process_event(event: Event, background_tasks: BackgroundTasks):
    """
    处理事件接口
    
    接收前端算法上报的事件，进行融合处理后发送至下游服务
    """
    try:
        logger.info(f"Received event: {event.alarmID}")
        
        # 处理事件
        result = await event_fusion_service.process_event(event)
        
        # 在后台清理过期事件
        background_tasks.add_task(event_fusion_service.cleanup_expired_events)
        
        return result
        
    except Exception as e:
        logger.error(f"Error processing event: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status", response_model=APIResponse)
async def get_fusion_status():
    """
    获取事件融合状态
    
    返回当前缓存的事件统计信息和抑制状态
    """
    try:
        status = await event_fusion_service.get_fusion_status()
        
        return APIResponse(
            success=True,
            message="Fusion status retrieved successfully",
            data=status
        )
        
    except Exception as e:
        logger.error(f"Error getting fusion status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cleanup", response_model=APIResponse)
async def cleanup_expired_events():
    """
    手动清理过期事件
    
    清理超过阈值时间的缓存事件
    """
    try:
        result = await event_fusion_service.cleanup_expired_events()
        
        return APIResponse(
            success=True,
            message="Cleanup completed successfully",
            data=result
        )
        
    except Exception as e:
        logger.error(f"Error during cleanup: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """健康检查接口"""
    try:
        # 简单的健康检查
        from ..services.event_cache import event_cache
        
        # 测试Redis连接
        event_cache.redis_client.ping()
        
        return {
            "status": "healthy",
            "timestamp": "2025-09-27T16:15:00",
            "service": "event-fusion-service",
            "version": "1.0.0"
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service unhealthy")


@router.get("/metrics")
async def get_metrics():
    """获取服务指标"""
    try:
        status = await event_fusion_service.get_fusion_status()
        
        metrics = {
            "events_processed_total": sum(status["events_by_type"].values()),
            "events_by_type": status["events_by_type"],
            "events_by_stake": status["events_by_stake"],
            "active_suppressions": sum(
                sum(1 for suppressed in stake_status.values() if suppressed)
                for stake_status in status["suppression_status"].values()
            ),
            "timestamp": "2025-09-27T16:15:00"
        }
        
        return metrics
        
    except Exception as e:
        logger.error(f"Error getting metrics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))