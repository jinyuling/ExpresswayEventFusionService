from typing import List, Optional
from ..models.event import Event, EventType, EventLevel
from ..utils.config import settings
from ..utils.logger import logger
from .event_cache import event_cache


class EventSuppressor:
    """事件抑制器"""
    
    def __init__(self):
        self.suppression_rules = settings.SUPPRESSION_RULES
    
    def should_suppress_event(self, event: Event) -> tuple[bool, Optional[str]]:
        """
        检查事件是否应该被抑制
        
        Returns:
            tuple: (是否抑制, 抑制原因)
        """
        # 检查是否被其他事件抑制
        if event_cache.is_suppressed(event.stakeNum, event.eventType.value):
            return True, "Event suppressed by active suppression rule"
        
        # 检查严重拥堵抑制规则
        if self._check_severe_jam_suppression(event):
            return True, "Event suppressed by severe traffic jam"
        
        # 检查施工占道抑制规则
        if self._check_construction_suppression(event):
            return True, "Event suppressed by construction activity"
        
        return False, None
    
    def apply_suppression_rules(self, event: Event) -> None:
        """应用抑制规则"""
        
        # 严重拥堵事件抑制其他事件
        if (event.eventType == EventType.TRAFFIC_JAM and 
            event.eventLevel == EventLevel.SEVERE):
            self._apply_severe_jam_suppression(event)
        
        # 施工占道事件抑制所有其他事件
        if event.eventType == EventType.CONSTRUCTION:
            self._apply_construction_suppression(event)
    
    def _check_severe_jam_suppression(self, event: Event) -> bool:
        """检查是否被严重拥堵抑制"""
        if event.eventType.value not in self.suppression_rules["severe_jam_suppresses"]:
            return False
        
        # 检查相邻桩号是否有严重拥堵事件
        adjacent_stakes = event_cache.get_adjacent_stakes(event.stakeNum)
        all_stakes = [event.stakeNum] + adjacent_stakes
        
        for stake in all_stakes:
            if event_cache.is_suppressed(stake, event.eventType.value):
                return True
        
        return False
    
    def _check_construction_suppression(self, event: Event) -> bool:
        """检查是否被施工占道抑制"""
        if not self.suppression_rules["construction_suppresses_all"]:
            return False
        
        if event.eventType == EventType.CONSTRUCTION:
            return False  # 施工事件本身不被抑制
        
        # 检查相邻桩号是否有施工占道事件
        adjacent_stakes = event_cache.get_adjacent_stakes(event.stakeNum)
        all_stakes = [event.stakeNum] + adjacent_stakes
        
        for stake in all_stakes:
            if event_cache.is_suppressed(stake, event.eventType.value):
                return True
        
        return False
    
    def _apply_severe_jam_suppression(self, event: Event) -> None:
        """应用严重拥堵抑制规则"""
        suppressed_types = self.suppression_rules["severe_jam_suppresses"]
        adjacent_stakes = event_cache.get_adjacent_stakes(event.stakeNum)
        all_stakes = [event.stakeNum] + adjacent_stakes
        
        # 对当前桩号和相邻桩号设置抑制
        for stake in all_stakes:
            for event_type in suppressed_types:
                event_cache.set_suppression(stake, event_type, duration=600)  # 10分钟抑制
        
        logger.info(f"Applied severe jam suppression for stakes {all_stakes}, "
                   f"suppressing event types {suppressed_types}")
    
    def _apply_construction_suppression(self, event: Event) -> None:
        """应用施工占道抑制规则"""
        if not self.suppression_rules["construction_suppresses_all"]:
            return
        
        adjacent_stakes = event_cache.get_adjacent_stakes(event.stakeNum)
        all_stakes = [event.stakeNum] + adjacent_stakes
        
        # 抑制所有其他事件类型（除了施工本身）
        all_event_types = [e.value for e in EventType if e != EventType.CONSTRUCTION]
        
        for stake in all_stakes:
            for event_type in all_event_types:
                event_cache.set_suppression(stake, event_type, duration=1800)  # 30分钟抑制
        
        logger.info(f"Applied construction suppression for stakes {all_stakes}, "
                   f"suppressing all event types except construction")
    
    def clear_suppression(self, stake_num: str) -> None:
        """清除指定桩号的抑制"""
        event_cache.clear_suppression(stake_num)
        logger.info(f"Cleared suppression for stake {stake_num}")
    
    def get_suppression_status(self, stake_num: str) -> dict:
        """获取桩号的抑制状态"""
        all_event_types = [e.value for e in EventType]
        suppression_status = {}
        
        for event_type in all_event_types:
            suppression_status[event_type] = event_cache.is_suppressed(stake_num, event_type)
        
        return suppression_status


# 全局抑制器实例
event_suppressor = EventSuppressor()