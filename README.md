# Craft Agents 技能自我监测系统

让 AI 技能能够自我观察、自我修复、持续进化的自动化框架。

## 🌟 核心思想

> "not just agents with skills, but agents with skills that can improve over time"

传统 AI 技能是静态的 `SKILL.md` 文件，但环境在不断变化（API 变更、模型更新、需求变化）。这个系统实现了 **Observe → Inspect → Amend → Evaluate** 闭环，让技能能够自我改进。

## 📊 系统架构

```mermaid
graph LR
    A[Skill 执行] --> B{成功?}
    B -->|是| C[PostToolUse]
    B -->|否| D[PostToolUseFailure]
    C --> E[写入日志]
    D --> E
    E --> F[skill-logs/]
    G[定时调度] --> H[@skill-monitor]
    H --> I{需要修复?}
    I -->|是| J[@skill-self-healer]
    J --> K[版本管理]
    K --> L[A/B 测试]
```

## 🚀 包含的技能

### 1. skill-monitor
监测技能健康状态，分析执行日志，生成健康报告。

### 2. skill-self-healer
自动修复问题技能，生成修复提案并更新 SKILL.md 文件。

### 3. session-manager
管理 Craft Agents 会话，清理临时文件，释放磁盘空间。

## 📦 安装

### 1. 复制技能文件

```bash
# 复制到你的工作区
cp -r skills/* ~/.craft-agent/workspaces/{your-workspace}/skills/
```

### 2. 配置自动化

将 `automations.json` 复制到你的工作区：

```bash
cp automations.json ~/.craft-agent/workspaces/{your-workspace}/automations.json
```

### 3. 验证配置

在 Craft Agents 中刷新，你应该能看到新的技能和自动化规则。

## 🔧 使用方式

```bash
# 手动运行技能监测
运行 @skill-monitor

# 手动触发修复
运行 @skill-self-healer

# 清理会话
运行 @session-manager

# 版本管理
~/.craft-agent/skill-logs/version-manager.py backup <skill-name>
~/.craft-agent/skill-logs/version-manager.py restore <skill-name> --version 1
~/.craft-agent/skill-logs/version-manager.py list <skill-name>
```

## 📁 文件结构

```
~/.craft-agent/
├── skill-logs/
│   ├── execution.log           # 执行记录
│   ├── failures.log            # 失败记录
│   ├── sessions.log            # 会话记录
│   ├── versions/               # 版本备份
│   └── version-manager.py      # 版本管理脚本
└── workspaces/{workspace}/
    ├── automations.json        # 自动化配置
    └── skills/
        ├── skill-monitor/
        ├── skill-self-healer/
        └── session-manager/
```

## 🔄 自动化规则

| 事件 | 触发条件 | 操作 |
|------|----------|------|
| PostToolUse | MCP 工具执行成功 | 记录到 execution.log |
| PostToolUseFailure | MCP 工具执行失败 | 记录到 failures.log |
| SchedulerTick | 每 6 小时 | 运行 @skill-monitor |
| SchedulerTick | 每天凌晨 3 点 | 清理 30 天前的日志 |

## 🎯 成功指标

- 技能失败率下降 > 20%
- 问题发现时间缩短 > 50%
- 手动维护时间减少 > 60%

## 📝 待办事项

- [ ] A/B 测试框架
- [ ] 智能阈值调整
- [ ] 根因分析增强
- [ ] 自动提交 GitHub issue

## 🙏 致谢

灵感来自：
- [Self improving skills for agents](https://x.com/tricalt/status/2032179887277060476)
- [AI skill 的底层逻辑变天了](https://x.com/AYi_AInotes/status/2032809666174963924)

## 📄 许可证

MIT License

---

**Craft Agents** - 让 AI 技能活起来 💪
