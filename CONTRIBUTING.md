# 事件融合服务系统 - 提交规范

## 提交类型

使用以下前缀标识提交类型：

- `feat`: 新功能
- `fix`: 修复bug
- `docs`: 文档更新
- `style`: 代码格式调整（不影响功能）
- `refactor`: 代码重构
- `test`: 添加或修改测试
- `chore`: 构建过程或辅助工具的变动
- `perf`: 性能优化
- `ci`: CI/CD配置修改

## 提交格式

```
<type>(<scope>): <description>

<body>

<footer>
```

### 示例

```
feat(fusion): 添加事件抑制规则

- 实现严重拥堵事件抑制逻辑
- 添加施工占道事件抑制功能
- 支持相邻桩号抑制范围

Closes #123
```

## 分支规范

- `main`: 主分支，保持稳定
- `develop`: 开发分支
- `feature/`: 功能分支
- `hotfix/`: 热修复分支
- `release/`: 发布分支

## 发布流程

1. 创建feature分支开发
2. 提交PR到develop分支
3. 代码审查通过后合并
4. 创建release分支
5. 测试通过后合并到main
6. 打标签发布