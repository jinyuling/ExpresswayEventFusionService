import os
from typing import List


class Settings:
    """应用配置"""
    
    # 应用配置
    APP_NAME: str = "Event Fusion Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = bool(os.getenv("DEBUG", False))
    
    # 服务端口
    PORT: int = int(os.getenv("PORT", 8000))
    HOST: str = os.getenv("HOST", "0.0.0.0")
    
    # Redis配置
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))
    REDIS_DB: int = int(os.getenv("REDIS_DB", 0))
    REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "")
    
    # 事件融合配置
    SILENCE_WINDOW: int = int(os.getenv("SILENCE_WINDOW", 60))  # 静默窗口（秒）
    NEW_EVENT_THRESHOLD: int = int(os.getenv("NEW_EVENT_THRESHOLD", 120))  # 新事件阈值（秒）
    
    # 桩号配置
    STAKES: List[str] = ["K0+900", "K0+800", "K1+000", "K1+100", "K1+200"]
    
    # 视频服务配置
    VIDEO_SERVICE_URL: str = os.getenv("VIDEO_SERVICE_URL", "http://localhost:8001")
    
    # 事件接收服务配置
    EVENT_RECEIVER_URL: str = os.getenv("EVENT_RECEIVER_URL", "http://localhost:8002")
    
    # 事件抑制规则配置
    SUPPRESSION_RULES: dict = {
        "severe_jam_suppresses": ["07", "08", "09"],  # 严重拥堵抑制的事件类型
        "construction_suppresses_all": True,  # 施工占道抑制所有其他事件
    }
    
    # 相邻事件融合的事件类型
    FUSION_EVENT_TYPES: List[str] = ["01", "04", "05", "06", "07", "08", "09", "15"]
    
    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


settings = Settings()