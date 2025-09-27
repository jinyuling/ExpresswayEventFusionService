from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class EventType(str, Enum):
    TRAFFIC_JAM = "01"          # 交通拥堵
    VEHICLE_FLOW = "02"         # 车流量检测
    VEHICLE_SPEED = "03"        # 车速检测
    DEBRIS = "04"               # 抛洒物事件检测
    WRONG_WAY = "05"            # 逆行事件检测
    VEHICLE_VIOLATION = "06"    # 机动车违法事件
    ABNORMAL_PARKING = "07"     # 异常停车事件
    PEDESTRIAN_WALK = "08"      # 行人行走驻留事件
    PEDESTRIAN_INTRUSION = "09" # 行人闯入事件检测
    NON_MOTOR_INTRUSION = "10"  # 非机动车闯入事件检测
    CONSTRUCTION = "11"         # 施工占道事件检测
    FIRE_SMOKE = "12"           # 起火/烟雾事件检测
    LANE_SURFACE = "13"         # 车道路面检测
    FACILITY_DETECTION = "14"   # 基础及周边设施检测
    TRAFFIC_ACCIDENT = "15"     # 交通事故


class Direction(int, Enum):
    IN = 0          # 进
    OUT = 1         # 出
    BIDIRECTIONAL = 2  # 双向


class EventLevel(str, Enum):
    SMOOTH = "1"      # 畅通
    SLOW = "2"        # 缓行
    LIGHT = "3"       # 轻度
    MEDIUM = "4"      # 中度
    SEVERE = "5"      # 严重


class Event(BaseModel):
    alarmID: str = Field(..., description="事件唯一 ID")
    stakeNum: str = Field(..., description="摄像头桩号")
    reportCount: int = Field(default=1, description="报警次数")
    eventTime: str = Field(..., description="事件发生时间")
    eventType: EventType = Field(..., description="事件类型")
    direction: Direction = Field(..., description="方向")
    eventLevel: Optional[EventLevel] = Field(default=None, description="拥堵等级")
    photoUrl: str = Field(..., description="事件图片")
    videoUrl: Optional[str] = Field(default=None, description="事件视频地址")
    remark1: Optional[str] = Field(default=None, description="备用字段1")
    remark2: Optional[str] = Field(default=None, description="备用字段2")
    remark3: Optional[str] = Field(default=None, description="备用字段3")

    class Config:
        use_enum_values = True


class EventKey(BaseModel):
    """事件融合的唯一键"""
    eventType: EventType
    direction: Direction
    stake_group: str  # 相邻桩号组


class CachedEvent(BaseModel):
    """缓存的事件数据"""
    event: Event
    first_time: datetime
    last_time: datetime
    count: int
    stake_nums: List[str]  # 参与融合的桩号列表

    class Config:
        arbitrary_types_allowed = True


class EventResponse(BaseModel):
    """事件处理响应"""
    success: bool
    message: str
    event_id: Optional[str] = None
    action: str  # "created", "updated", "suppressed", "ignored"