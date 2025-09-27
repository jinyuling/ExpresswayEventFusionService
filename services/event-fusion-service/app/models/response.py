from pydantic import BaseModel
from typing import Optional


class APIResponse(BaseModel):
    """标准API响应格式"""
    success: bool
    message: str
    data: Optional[dict] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    timestamp: str
    version: str
    dependencies: dict