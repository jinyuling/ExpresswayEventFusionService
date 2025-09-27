import uuid
import httpx
from datetime import datetime, timedelta
from typing import Optional, Tuple
from ..models.event import Event, EventKey, EventResponse, CachedEvent
from ..utils.config import settings
from ..utils.logger import logger
from .event_cache import event_cache
from .event_suppressor import event_suppressor


class EventFusionService:
    """事件融合服务核心逻辑"""
    
    def __init__(self):
        self.silence_window = settings.SILENCE_WINDOW
        self.new_event_threshold = settings.NEW_EVENT_THRESHOLD
        self.fusion_event_types = settings.FUSION_EVENT_TYPES
    
    async def process_event(self, event: Event) -> EventResponse:
        """
        处理输入事件
        
        Args:
            event: 输入的事件数据
            
        Returns:
            EventResponse: 处理结果
        """
        logger.info(f"Processing event {event.alarmID} of type {event.eventType} "
                   f"at stake {event.stakeNum}")
        
        try:
            # 1. 检查事件抑制
            should_suppress, suppress_reason = event_suppressor.should_suppress_event(event)
            if should_suppress:
                logger.info(f"Event {event.alarmID} suppressed: {suppress_reason}")
                return EventResponse(
                    success=True,
                    message=f"Event suppressed: {suppress_reason}",
                    event_id=event.alarmID,
                    action="suppressed"
                )
            
            # 2. 检查是否需要融合
            if event.eventType.value in self.fusion_event_types:
                return await self._process_fusion_event(event)
            else:
                return await self._process_non_fusion_event(event)
                
        except Exception as e:
            logger.error(f"Error processing event {event.alarmID}: {str(e)}")
            return EventResponse(
                success=False,
                message=f"Error processing event: {str(e)}",
                event_id=event.alarmID,
                action="error"
            )
    
    async def _process_fusion_event(self, event: Event) -> EventResponse:
        """处理需要融合的事件"""
        
        # 获取事件融合键
        stake_group = event_cache.get_stake_group(event.stakeNum)
        event_key = EventKey(
            eventType=event.eventType,
            direction=event.direction,
            stake_group=stake_group
        )
        
        # 获取缓存的事件
        cached_event = event_cache.get_cached_event(event_key)
        
        if not cached_event:
            # 新事件，直接处理
            return await self._handle_new_event(event, event_key)
        
        # 检查时间窗口
        current_time = datetime.now()
        time_since_last = (current_time - cached_event.last_time).total_seconds()
        
        if time_since_last > self.new_event_threshold:
            # 超过新事件阈值，作为新事件处理
            event_cache.delete_cached_event(event_key)
            return await self._handle_new_event(event, event_key)
        
        if time_since_last < self.silence_window:
            # 在静默窗口内，忽略事件
            logger.info(f"Event {event.alarmID} ignored due to silence window")
            return EventResponse(
                success=True,
                message="Event ignored due to silence window",
                event_id=cached_event.event.alarmID,
                action="ignored"
            )
        
        # 融合事件
        return await self._handle_fusion_update(event, cached_event, event_key)
    
    async def _process_non_fusion_event(self, event: Event) -> EventResponse:
        """处理不需要融合的事件"""
        # 直接发送事件
        await self._generate_video_for_event(event)
        success = await self._send_event_to_receiver(event)
        
        if success:
            # 应用抑制规则
            event_suppressor.apply_suppression_rules(event)
            
            return EventResponse(
                success=True,
                message="Event processed and sent successfully",
                event_id=event.alarmID,
                action="created"
            )
        else:
            return EventResponse(
                success=False,
                message="Failed to send event to receiver",
                event_id=event.alarmID,
                action="error"
            )
    
    async def _handle_new_event(self, event: Event, event_key: EventKey) -> EventResponse:
        """处理新事件"""
        
        # 生成新的事件ID
        if not event.alarmID or event.alarmID.startswith("temp_"):
            event.alarmID = self._generate_event_id(event)
        
        # 生成视频
        await self._generate_video_for_event(event)
        
        # 存储到缓存
        event_cache.store_event(event)
        
        # 发送事件
        success = await self._send_event_to_receiver(event)
        
        if success:
            # 应用抑制规则
            event_suppressor.apply_suppression_rules(event)
            
            logger.info(f"New event {event.alarmID} processed and sent successfully")
            return EventResponse(
                success=True,
                message="New event processed and sent successfully",
                event_id=event.alarmID,
                action="created"
            )
        else:
            # 如果发送失败，从缓存中删除
            event_cache.delete_cached_event(event_key)
            return EventResponse(
                success=False,
                message="Failed to send new event to receiver",
                event_id=event.alarmID,
                action="error"
            )
    
    async def _handle_fusion_update(self, event: Event, cached_event: CachedEvent, 
                                   event_key: EventKey) -> EventResponse:
        """处理事件融合更新"""
        
        # 更新事件信息
        fused_event = cached_event.event.copy()
        fused_event.reportCount = cached_event.count + 1
        fused_event.eventTime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 如果有新的图片，更新图片URL
        if event.photoUrl and event.photoUrl != fused_event.photoUrl:
            fused_event.photoUrl = event.photoUrl
        
        # 生成新的视频
        await self._generate_video_for_event(fused_event)
        
        # 更新缓存
        event_cache.store_event(fused_event)
        
        # 发送更新的事件
        success = await self._send_event_to_receiver(fused_event)
        
        if success:
            logger.info(f"Fused event {fused_event.alarmID} updated and sent successfully "
                       f"(count: {fused_event.reportCount})")
            return EventResponse(
                success=True,
                message=f"Event fused and updated successfully (count: {fused_event.reportCount})",
                event_id=fused_event.alarmID,
                action="updated"
            )
        else:
            return EventResponse(
                success=False,
                message="Failed to send fused event to receiver",
                event_id=fused_event.alarmID,
                action="error"
            )
    
    def _generate_event_id(self, event: Event) -> str:
        """生成事件ID"""
        # 格式：K01001YYYYMMDDXXXX
        # K01001: 固定前缀
        # YYYYMMDD: 日期
        # XXXX: 4位序号
        
        date_str = datetime.now().strftime("%Y%m%d")
        unique_suffix = str(uuid.uuid4().hex)[:4].upper()
        
        return f"K01001{date_str}{unique_suffix}"
    
    async def _generate_video_for_event(self, event: Event) -> None:
        """为事件生成视频"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{settings.VIDEO_SERVICE_URL}/generate",
                    json={
                        "event_id": event.alarmID,
                        "stake_num": event.stakeNum,
                        "event_time": event.eventTime,
                        "duration": 30  # 30秒视频
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    event.videoUrl = result.get("video_url")
                    logger.info(f"Video generated for event {event.alarmID}: {event.videoUrl}")
                else:
                    logger.error(f"Failed to generate video for event {event.alarmID}: "
                               f"{response.status_code}")
                    
        except Exception as e:
            logger.error(f"Error generating video for event {event.alarmID}: {str(e)}")
    
    async def _send_event_to_receiver(self, event: Event) -> bool:
        """发送事件到接收服务"""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    f"{settings.EVENT_RECEIVER_URL}/receive",
                    json=event.dict()
                )
                
                if response.status_code == 200:
                    logger.info(f"Event {event.alarmID} sent to receiver successfully")
                    return True
                else:
                    logger.error(f"Failed to send event {event.alarmID} to receiver: "
                               f"{response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Error sending event {event.alarmID} to receiver: {str(e)}")
            return False
    
    async def get_fusion_status(self) -> dict:
        """获取融合状态信息"""
        cached_events = event_cache.get_all_cached_events()
        
        status = {
            "total_cached_events": len(cached_events),
            "events_by_type": {},
            "events_by_stake": {},
            "suppression_status": {}
        }
        
        # 统计事件类型分布
        for key, cached_event in cached_events.items():
            event_type = cached_event.event.eventType.value
            if event_type not in status["events_by_type"]:
                status["events_by_type"][event_type] = 0
            status["events_by_type"][event_type] += 1
        
        # 统计桩号分布
        for key, cached_event in cached_events.items():
            for stake in cached_event.stake_nums:
                if stake not in status["events_by_stake"]:
                    status["events_by_stake"][stake] = 0
                status["events_by_stake"][stake] += 1
        
        # 获取抑制状态
        for stake in settings.STAKES:
            status["suppression_status"][stake] = event_suppressor.get_suppression_status(stake)
        
        return status
    
    async def cleanup_expired_events(self) -> dict:
        """清理过期事件"""
        cleaned_count = event_cache.cleanup_expired_events()
        
        return {
            "cleaned_events": cleaned_count,
            "timestamp": datetime.now().isoformat()
        }


# 全局融合服务实例
event_fusion_service = EventFusionService()