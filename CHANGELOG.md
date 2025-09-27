# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2025-09-27

### Added
- 事件融合服务核心功能
  - 相同类型事件融合
  - 1分钟静默窗口机制
  - 2分钟新事件阈值
  - 相邻桩号事件合并
- 事件抑制规则
  - 严重拥堵抑制异常停车、行人事件
  - 施工占道抑制所有其他事件
  - 支持时间窗口和地理范围抑制
- 视频生成服务
  - 事件前15秒+后15秒自动录制
  - FFmpeg视频处理
  - 视频存储和URL生成
  - 模拟RTSP流录制
- 事件接收服务
  - 模拟下游业务系统
  - 事件数据接收和统计
  - 业务逻辑处理示例
- 高并发支持
  - 异步处理架构
  - Redis缓存优化
  - 支持96路视频流并发
- 部署支持
  - Docker容器化
  - Kubernetes部署配置
  - 自动化部署脚本
- 监控和测试
  - 健康检查接口
  - 性能监控指标
  - 负载测试工具
  - 演示脚本

### Technical Details
- Python 3.11 + FastAPI框架
- Redis缓存存储
- Docker多阶段构建
- Kubernetes HPA自动扩容
- 完整的API文档
- 详细的架构设计文档

### Performance
- 支持1000+ req/s吞吐量
- P95响应时间 < 100ms
- 99.9%可用性目标
- 水平扩展支持

[Unreleased]: https://github.com/your-username/doubleT/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/your-username/doubleT/releases/tag/v1.0.0