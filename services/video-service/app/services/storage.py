import os
import shutil
from pathlib import Path
from typing import Optional
from ..utils.config import video_settings


class VideoStorage:
    """视频存储管理器"""
    
    def __init__(self):
        self.storage_path = Path(video_settings.STORAGE_PATH)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # 创建子目录
        self.temp_path = self.storage_path / "temp"
        self.final_path = self.storage_path / "final"
        
        self.temp_path.mkdir(exist_ok=True)
        self.final_path.mkdir(exist_ok=True)
    
    def get_temp_file_path(self, event_id: str) -> Path:
        """获取临时文件路径"""
        return self.temp_path / f"{event_id}_temp.mp4"
    
    def get_final_file_path(self, event_id: str) -> Path:
        """获取最终文件路径"""
        return self.final_path / f"{event_id}.mp4"
    
    def move_temp_to_final(self, event_id: str) -> bool:
        """将临时文件移动到最终目录"""
        temp_file = self.get_temp_file_path(event_id)
        final_file = self.get_final_file_path(event_id)
        
        try:
            if temp_file.exists():
                shutil.move(str(temp_file), str(final_file))
                return True
            return False
        except Exception:
            return False
    
    def get_video_url(self, event_id: str) -> str:
        """获取视频访问URL"""
        return f"{video_settings.STATIC_URL_PREFIX}/videos/{event_id}.mp4"
    
    def delete_video(self, event_id: str) -> bool:
        """删除视频文件"""
        final_file = self.get_final_file_path(event_id)
        temp_file = self.get_temp_file_path(event_id)
        
        try:
            if final_file.exists():
                final_file.unlink()
            if temp_file.exists():
                temp_file.unlink()
            return True
        except Exception:
            return False
    
    def cleanup_old_videos(self, days: int = 7) -> int:
        """清理旧视频文件"""
        import time
        
        current_time = time.time()
        cutoff_time = current_time - (days * 24 * 60 * 60)
        
        cleaned_count = 0
        
        for file_path in self.final_path.glob("*.mp4"):
            if file_path.stat().st_mtime < cutoff_time:
                try:
                    file_path.unlink()
                    cleaned_count += 1
                except Exception:
                    pass
        
        for file_path in self.temp_path.glob("*.mp4"):
            if file_path.stat().st_mtime < cutoff_time:
                try:
                    file_path.unlink()
                    cleaned_count += 1
                except Exception:
                    pass
        
        return cleaned_count
    
    def get_storage_stats(self) -> dict:
        """获取存储统计信息"""
        final_files = list(self.final_path.glob("*.mp4"))
        temp_files = list(self.temp_path.glob("*.mp4"))
        
        final_size = sum(f.stat().st_size for f in final_files)
        temp_size = sum(f.stat().st_size for f in temp_files)
        
        return {
            "final_videos": len(final_files),
            "temp_videos": len(temp_files),
            "final_size_mb": round(final_size / (1024 * 1024), 2),
            "temp_size_mb": round(temp_size / (1024 * 1024), 2),
            "total_size_mb": round((final_size + temp_size) / (1024 * 1024), 2)
        }


# 全局存储实例
video_storage = VideoStorage()