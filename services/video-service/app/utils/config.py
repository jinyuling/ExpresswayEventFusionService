import os
from typing import Optional


class VideoSettings:
    """视频生成服务配置"""
    
    # 应用配置
    APP_NAME: str = "Video Generation Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = bool(os.getenv("DEBUG", False))
    
    # 服务端口
    PORT: int = int(os.getenv("PORT", 8001))
    HOST: str = os.getenv("HOST", "0.0.0.0")
    
    # 视频配置
    VIDEO_DURATION: int = int(os.getenv("VIDEO_DURATION", 30))  # 视频时长（秒）
    VIDEO_BEFORE: int = int(os.getenv("VIDEO_BEFORE", 15))  # 事件前时长（秒）
    VIDEO_AFTER: int = int(os.getenv("VIDEO_AFTER", 15))   # 事件后时长（秒）
    
    # 存储配置
    STORAGE_PATH: str = os.getenv("STORAGE_PATH", "/app/videos")
    STATIC_URL_PREFIX: str = os.getenv("STATIC_URL_PREFIX", "http://localhost:8001/static")
    
    # RTSP流配置 (模拟)
    RTSP_BASE_URL: str = os.getenv("RTSP_BASE_URL", "rtsp://localhost:554/stream")
    
    # FFmpeg配置
    FFMPEG_PATH: str = os.getenv("FFMPEG_PATH", "ffmpeg")
    VIDEO_CODEC: str = os.getenv("VIDEO_CODEC", "libx264")
    VIDEO_BITRATE: str = os.getenv("VIDEO_BITRATE", "2000k")
    VIDEO_FPS: int = int(os.getenv("VIDEO_FPS", 25))
    
    # 日志配置
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


video_settings = VideoSettings()