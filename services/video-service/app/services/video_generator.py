import asyncio
import subprocess
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from pathlib import Path
import logging
from ..utils.config import video_settings
from .storage import video_storage

logger = logging.getLogger("video_generator")


class VideoGenerator:
    """视频生成器"""
    
    def __init__(self):
        self.ffmpeg_path = video_settings.FFMPEG_PATH
        self.storage = video_storage
        
        # 桩号到RTSP流的映射 (模拟)
        self.stake_to_rtsp = {
            "K0+900": f"{video_settings.RTSP_BASE_URL}/cam01",
            "K0+800": f"{video_settings.RTSP_BASE_URL}/cam02", 
            "K1+000": f"{video_settings.RTSP_BASE_URL}/cam03",
            "K1+100": f"{video_settings.RTSP_BASE_URL}/cam04",
            "K1+200": f"{video_settings.RTSP_BASE_URL}/cam05"
        }
    
    async def generate_video(self, event_id: str, stake_num: str, 
                           event_time: str, duration: int = 30) -> Dict[str, Any]:
        """
        生成事件视频
        
        Args:
            event_id: 事件ID
            stake_num: 桩号
            event_time: 事件时间
            duration: 视频时长（秒）
            
        Returns:
            Dict: 生成结果
        """
        logger.info(f"Starting video generation for event {event_id}")
        
        try:
            # 获取对应的RTSP流URL
            rtsp_url = self.stake_to_rtsp.get(stake_num)
            if not rtsp_url:
                logger.error(f"No RTSP stream found for stake {stake_num}")
                return {
                    "success": False,
                    "error": f"No RTSP stream configured for stake {stake_num}",
                    "video_url": None
                }
            
            # 计算录制开始时间
            record_start_time = self._calculate_record_start_time(event_time)
            
            # 生成视频文件
            result = await self._generate_video_file(
                event_id, rtsp_url, record_start_time, duration
            )
            
            if result["success"]:
                # 移动到最终目录
                if self.storage.move_temp_to_final(event_id):
                    video_url = self.storage.get_video_url(event_id)
                    logger.info(f"Video generated successfully for event {event_id}: {video_url}")
                    
                    return {
                        "success": True,
                        "video_url": video_url,
                        "duration": duration,
                        "file_size": result.get("file_size", 0)
                    }
                else:
                    logger.error(f"Failed to move video file for event {event_id}")
                    return {
                        "success": False,
                        "error": "Failed to finalize video file",
                        "video_url": None
                    }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error generating video for event {event_id}: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "video_url": None
            }
    
    def _calculate_record_start_time(self, event_time: str) -> datetime:
        """计算录制开始时间"""
        try:
            event_dt = datetime.strptime(event_time, "%Y-%m-%d %H:%M:%S")
            # 事件前15秒开始录制
            return event_dt - timedelta(seconds=video_settings.VIDEO_BEFORE)
        except ValueError:
            # 如果时间格式错误，使用当前时间前15秒
            logger.warning(f"Invalid event time format: {event_time}, using current time")
            return datetime.now() - timedelta(seconds=video_settings.VIDEO_BEFORE)
    
    async def _generate_video_file(self, event_id: str, rtsp_url: str, 
                                 start_time: datetime, duration: int) -> Dict[str, Any]:
        """生成视频文件"""
        
        temp_file = self.storage.get_temp_file_path(event_id)
        
        # 由于这是演示项目，我们模拟视频生成过程
        # 在实际项目中，这里会从RTSP流录制真实视频
        result = await self._simulate_video_generation(temp_file, duration)
        
        return result
    
    async def _simulate_video_generation(self, output_path: Path, duration: int) -> Dict[str, Any]:
        """模拟视频生成过程"""
        
        try:
            # 生成一个测试视频文件（彩色条纹模式）
            cmd = [
                self.ffmpeg_path,
                "-f", "lavfi",
                "-i", f"testsrc=duration={duration}:size=1920x1080:rate={video_settings.VIDEO_FPS}",
                "-c:v", video_settings.VIDEO_CODEC,
                "-b:v", video_settings.VIDEO_BITRATE,
                "-y",  # 覆盖输出文件
                str(output_path)
            ]
            
            logger.info(f"Executing FFmpeg command: {' '.join(cmd)}")
            
            # 异步执行FFmpeg命令
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                # 获取文件大小
                file_size = output_path.stat().st_size if output_path.exists() else 0
                
                logger.info(f"Video generation completed: {output_path}")
                return {
                    "success": True,
                    "file_size": file_size
                }
            else:
                error_msg = stderr.decode() if stderr else "Unknown FFmpeg error"
                logger.error(f"FFmpeg failed: {error_msg}")
                return {
                    "success": False,
                    "error": f"FFmpeg error: {error_msg}"
                }
                
        except Exception as e:
            logger.error(f"Error in video generation: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _record_from_rtsp(self, rtsp_url: str, output_path: Path, 
                              start_time: datetime, duration: int) -> Dict[str, Any]:
        """从RTSP流录制视频（实际实现）"""
        
        # 这个方法在实际项目中用于从真实的RTSP流录制视频
        # 目前作为示例保留
        
        try:
            # 计算时间偏移
            now = datetime.now()
            time_offset = (start_time - now).total_seconds()
            
            cmd = [
                self.ffmpeg_path,
                "-i", rtsp_url,
                "-ss", str(max(0, time_offset)),  # 开始时间偏移
                "-t", str(duration),              # 录制时长
                "-c:v", video_settings.VIDEO_CODEC,
                "-b:v", video_settings.VIDEO_BITRATE,
                "-c:a", "aac",
                "-y",
                str(output_path)
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                file_size = output_path.stat().st_size if output_path.exists() else 0
                return {
                    "success": True,
                    "file_size": file_size
                }
            else:
                error_msg = stderr.decode() if stderr else "Unknown FFmpeg error"
                return {
                    "success": False,
                    "error": f"RTSP recording error: {error_msg}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_streams(self) -> Dict[str, str]:
        """获取可用的RTSP流"""
        return self.stake_to_rtsp.copy()
    
    async def test_stream_connectivity(self, stake_num: str) -> Dict[str, Any]:
        """测试RTSP流连接"""
        rtsp_url = self.stake_to_rtsp.get(stake_num)
        if not rtsp_url:
            return {
                "success": False,
                "error": f"No RTSP stream configured for stake {stake_num}"
            }
        
        try:
            # 测试RTSP流连接（模拟）
            # 在实际项目中，这里会尝试连接真实的RTSP流
            await asyncio.sleep(0.1)  # 模拟网络延迟
            
            return {
                "success": True,
                "rtsp_url": rtsp_url,
                "status": "connected"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# 全局视频生成器实例
video_generator = VideoGenerator()