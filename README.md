# Auto-Dev

> AI驱动的自动化开发团队系统 - 用自然语言启动全栈开发

## 快速开始

**只需对 Claude Code 说：`开始自动化开发 零代码平台`**

系统将自动完成：
1. 初始化开发流水线
2. 创建开发团队（Orchestrator + Backend + Frontend + Tester + Reviewer + Guardian）
3. 并行执行后端/前端/测试开发
4. 执行质量门禁检查
5. 运行测试验证

## 系统架构

```
Auto-Dev
├── agents/          # Agent 定义 (orchestrator, backend-dev, frontend-dev, etc.)
├── teams/           # 团队配置
├── tasks/           # 任务系统 (backlog, in_progress, completed)
├── scripts/         # 28个运维脚本
│   ├── pipeline_runner.py
│   ├── orchestrator_ops.py
│   ├── task_ops.py
│   └── ...
├── skills/          # 103个技能定义
├── sensors/         # 状态感知
├── memory/          # 分层记忆系统
│   ├── hot/         # 热点记忆
│   ├── cold/        # 冷存储
│   ├── episodic/    # 情景记忆
│   └── graph/       # 知识图谱
├── self-improving/  # 自优化引擎
├── guides/          # 规则和工具定义
│   ├── rules/       # 领域规则
│   └── tools/       # 工具定义
├── config/
│   └── .auto-dev.yaml  # 项目配置
└── CLAUDE.md        # 启动入口
```

## 核心能力

### 多Agent协作
- **Orchestrator**: 任务编排和分发
- **Backend-Dev**: 后端开发 (Java/Maven)
- **Frontend-Dev**: 前端开发 (Vue/React/TypeScript)
- **Tester**: 测试编写和执行
- **Reviewer**: 代码审查
- **Guardian**: 质量守护（lint, type-check, build）

### 自优化系统
- 基于 corrections 的反馈学习
- 知识库的持续积累
- 定时任务的自检和修复

### 记忆系统
- 分层记忆管理
- 项目上下文保持
- 跨会话学习

## 定时任务

| 任务 | Cron | 说明 |
|------|------|------|
| 状态检查 | `*/10 * * * *` | 每10分钟 |
| 任务执行 | `0 * * * *` | 每小时整点 |
| 日报生成 | `0 9 * * 1-5` | 工作日早9点 |

## 配置

项目配置位于 `config/.auto-dev.yaml`，支持：
- 后端：Maven 多模块编译、测试、安全扫描
- 前端：Vue/React/TypeScript lint、类型检查、构建

## 环境要求

- Claude Code CLI
- Python 3.8+
- Node.js (前端)
- Maven (后端Java)
