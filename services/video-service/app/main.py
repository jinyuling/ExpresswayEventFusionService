from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn
from .services.video_generator import video_generator
from .services.storage import video_storage
from .utils.config import video_settings
import logging

# 设置日志
logging.basicConfig(level=getattr(logging, video_settings.LOG_LEVEL))
logger = logging.getLogger("video_service")

# 创建FastAPI应用
app = FastAPI(
    title=video_settings.APP_NAME,
    version=video_settings.APP_VERSION,
    description="视频生成服务 - 负责生成事件相关的视频片段"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录
app.mount("/static/videos", StaticFiles(directory=video_storage.final_path), name="videos")


# 请求模型
class VideoGenerateRequest(BaseModel):
    event_id: str
    stake_num: str
    event_time: str
    duration: Optional[int] = 30


class VideoResponse(BaseModel):
    success: bool
    message: str
    video_url: Optional[str] = None
    duration: Optional[int] = None
    file_size: Optional[int] = None
    error: Optional[str] = None


@app.post("/generate", response_model=VideoResponse)
async def generate_video(request: VideoGenerateRequest, background_tasks: BackgroundTasks):
    """
    生成事件视频
    
    为指定事件生成30秒视频片段（事件前15秒 + 后15秒）
    """
    try:
        logger.info(f"Received video generation request for event {request.event_id}")
        
        result = await video_generator.generate_video(
            event_id=request.event_id,
            stake_num=request.stake_num,
            event_time=request.event_time,
            duration=request.duration
        )
        
        if result["success"]:
            # 在后台执行清理任务
            background_tasks.add_task(video_storage.cleanup_old_videos, 7)
            
            return VideoResponse(
                success=True,
                message="Video generated successfully",
                video_url=result["video_url"],
                duration=result.get("duration"),
                file_size=result.get("file_size")
            )
        else:
            return VideoResponse(
                success=False,
                message="Failed to generate video",
                error=result.get("error")
            )
            
    except Exception as e:
        logger.error(f"Error generating video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/streams")
async def get_available_streams():
    """获取可用的RTSP流列表"""
    try:
        streams = video_generator.get_available_streams()
        return {
            "success": True,
            "streams": streams,
            "count": len(streams)
        }
    except Exception as e:
        logger.error(f"Error getting streams: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/test-stream/{stake_num}")
async def test_stream(stake_num: str):
    """测试RTSP流连接"""
    try:
        result = await video_generator.test_stream_connectivity(stake_num)
        return result
    except Exception as e:
        logger.error(f"Error testing stream: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/storage/stats")
async def get_storage_stats():
    """获取存储统计信息"""
    try:
        stats = video_storage.get_storage_stats()
        return {
            "success": True,
            "stats": stats
        }
    except Exception as e:
        logger.error(f"Error getting storage stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/storage/cleanup")
async def cleanup_old_videos(days: int = 7):
    """清理旧视频文件"""
    try:
        cleaned_count = video_storage.cleanup_old_videos(days)
        return {
            "success": True,
            "message": f"Cleaned {cleaned_count} old video files",
            "cleaned_count": cleaned_count
        }
    except Exception as e:
        logger.error(f"Error cleaning up videos: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/video/{event_id}")
async def delete_video(event_id: str):
    """删除指定事件的视频"""
    try:
        success = video_storage.delete_video(event_id)
        if success:
            return {
                "success": True,
                "message": f"Video for event {event_id} deleted successfully"
            }
        else:
            raise HTTPException(status_code=404, detail="Video not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting video: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        # 检查存储目录
        stats = video_storage.get_storage_stats()
        
        return {
            "status": "healthy",
            "timestamp": "2025-09-27T16:15:00",
            "service": "video-service",
            "version": video_settings.APP_VERSION,
            "storage": stats
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service unhealthy")


@app.get("/")
async def root():
    """根路径"""
    return {
        "service": video_settings.APP_NAME,
        "version": video_settings.APP_VERSION,
        "status": "running",
        "endpoints": {
            "generate": "/generate",
            "streams": "/streams",
            "health": "/health"
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=video_settings.HOST,
        port=video_settings.PORT,
        reload=video_settings.DEBUG
    )