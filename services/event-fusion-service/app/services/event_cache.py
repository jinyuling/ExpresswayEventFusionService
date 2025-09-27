import json
import redis
from typing import Optional, List, Dict
from datetime import datetime, timedelta
from ..models.event import Event, CachedEvent, EventKey
from ..utils.config import settings
from ..utils.logger import logger


class EventCache:
    """事件缓存管理器"""
    
    def __init__(self):
        self.redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD or None,
            decode_responses=True
        )
        
    def _get_event_key(self, event_key: EventKey) -> str:
        """生成事件缓存键"""
        return f"event:{event_key.eventType}:{event_key.direction}:{event_key.stake_group}"
    
    def _get_suppression_key(self, stake_num: str) -> str:
        """生成抑制缓存键"""
        return f"suppression:{stake_num}"
    
    def get_stake_group(self, stake_num: str) -> str:
        """获取桩号所属的组"""
        # 简单的相邻桩号分组逻辑
        # 实际项目中可能需要更复杂的地理位置计算
        stakes = settings.STAKES
        try:
            index = stakes.index(stake_num)
            # 将相邻的桩号分为一组
            group_index = index // 2
            return f"group_{group_index}"
        except ValueError:
            # 如果桩号不在配置列表中，使用桩号本身作为组
            return stake_num
    
    def get_adjacent_stakes(self, stake_num: str) -> List[str]:
        """获取相邻的桩号"""
        stakes = settings.STAKES
        try:
            index = stakes.index(stake_num)
            adjacent = []
            
            # 添加前一个桩号
            if index > 0:
                adjacent.append(stakes[index - 1])
            
            # 添加后一个桩号
            if index < len(stakes) - 1:
                adjacent.append(stakes[index + 1])
                
            return adjacent
        except ValueError:
            return []
    
    def store_event(self, event: Event) -> None:
        """存储事件到缓存"""
        stake_group = self.get_stake_group(event.stakeNum)
        event_key = EventKey(
            eventType=event.eventType,
            direction=event.direction,
            stake_group=stake_group
        )
        
        cache_key = self._get_event_key(event_key)
        
        # 获取现有缓存事件
        existing = self.get_cached_event(event_key)
        
        if existing:
            # 更新现有事件
            existing.event = event
            existing.last_time = datetime.now()
            existing.count += 1
            if event.stakeNum not in existing.stake_nums:
                existing.stake_nums.append(event.stakeNum)
        else:
            # 创建新的缓存事件
            existing = CachedEvent(
                event=event,
                first_time=datetime.now(),
                last_time=datetime.now(),
                count=1,
                stake_nums=[event.stakeNum]
            )
        
        # 序列化存储
        cache_data = {
            "event": event.dict(),
            "first_time": existing.first_time.isoformat(),
            "last_time": existing.last_time.isoformat(),
            "count": existing.count,
            "stake_nums": existing.stake_nums
        }
        
        # 设置过期时间为新事件阈值的2倍
        expiry_seconds = settings.NEW_EVENT_THRESHOLD * 2
        self.redis_client.setex(cache_key, expiry_seconds, json.dumps(cache_data))
        
        logger.info(f"Stored event {event.alarmID} in cache with key {cache_key}")
    
    def get_cached_event(self, event_key: EventKey) -> Optional[CachedEvent]:
        """获取缓存的事件"""
        cache_key = self._get_event_key(event_key)
        cached_data = self.redis_client.get(cache_key)
        
        if not cached_data:
            return None
        
        try:
            data = json.loads(cached_data)
            event = Event(**data["event"])
            
            return CachedEvent(
                event=event,
                first_time=datetime.fromisoformat(data["first_time"]),
                last_time=datetime.fromisoformat(data["last_time"]),
                count=data["count"],
                stake_nums=data["stake_nums"]
            )
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            logger.error(f"Error parsing cached event data: {e}")
            # 删除损坏的缓存数据
            self.redis_client.delete(cache_key)
            return None
    
    def delete_cached_event(self, event_key: EventKey) -> None:
        """删除缓存的事件"""
        cache_key = self._get_event_key(event_key)
        self.redis_client.delete(cache_key)
        logger.info(f"Deleted cached event with key {cache_key}")
    
    def set_suppression(self, stake_num: str, event_type: str, duration: int = 300) -> None:
        """设置事件抑制"""
        suppression_key = self._get_suppression_key(stake_num)
        
        # 获取现有抑制列表
        existing = self.redis_client.get(suppression_key)
        suppressed_types = []
        
        if existing:
            try:
                suppressed_types = json.loads(existing)
            except json.JSONDecodeError:
                suppressed_types = []
        
        if event_type not in suppressed_types:
            suppressed_types.append(event_type)
        
        # 设置抑制列表
        self.redis_client.setex(suppression_key, duration, json.dumps(suppressed_types))
        logger.info(f"Set suppression for stake {stake_num}, event type {event_type}")
    
    def is_suppressed(self, stake_num: str, event_type: str) -> bool:
        """检查事件是否被抑制"""
        suppression_key = self._get_suppression_key(stake_num)
        suppressed_data = self.redis_client.get(suppression_key)
        
        if not suppressed_data:
            return False
        
        try:
            suppressed_types = json.loads(suppressed_data)
            return event_type in suppressed_types
        except json.JSONDecodeError:
            return False
    
    def clear_suppression(self, stake_num: str) -> None:
        """清除事件抑制"""
        suppression_key = self._get_suppression_key(stake_num)
        self.redis_client.delete(suppression_key)
        logger.info(f"Cleared suppression for stake {stake_num}")
    
    def get_all_cached_events(self) -> Dict[str, CachedEvent]:
        """获取所有缓存的事件"""
        pattern = "event:*"
        keys = self.redis_client.keys(pattern)
        events = {}
        
        for key in keys:
            cached_data = self.redis_client.get(key)
            if cached_data:
                try:
                    data = json.loads(cached_data)
                    event = Event(**data["event"])
                    
                    cached_event = CachedEvent(
                        event=event,
                        first_time=datetime.fromisoformat(data["first_time"]),
                        last_time=datetime.fromisoformat(data["last_time"]),
                        count=data["count"],
                        stake_nums=data["stake_nums"]
                    )
                    events[key] = cached_event
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    logger.error(f"Error parsing cached event data for key {key}: {e}")
        
        return events
    
    def cleanup_expired_events(self) -> int:
        """清理过期的事件缓存"""
        pattern = "event:*"
        keys = self.redis_client.keys(pattern)
        cleaned_count = 0
        
        current_time = datetime.now()
        
        for key in keys:
            cached_data = self.redis_client.get(key)
            if cached_data:
                try:
                    data = json.loads(cached_data)
                    last_time = datetime.fromisoformat(data["last_time"])
                    
                    # 如果事件超过阈值时间未更新，则删除
                    if (current_time - last_time).seconds > settings.NEW_EVENT_THRESHOLD:
                        self.redis_client.delete(key)
                        cleaned_count += 1
                        logger.info(f"Cleaned expired event cache: {key}")
                except (json.JSONDecodeError, KeyError, ValueError):
                    # 删除损坏的缓存数据
                    self.redis_client.delete(key)
                    cleaned_count += 1
        
        return cleaned_count


# 全局缓存实例
event_cache = EventCache()