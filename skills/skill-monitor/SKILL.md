---
name: skill-monitor
description: 监测技能健康状态，分析执行日志，生成健康报告和修复建议
alwaysAllow:
  - Bash
  - Read
---

# 技能监测器 (Skill Monitor)

当系统触发定时任务或用户请求"分析技能健康状态/检查技能日志/生成技能报告"时使用本技能。

## 目标

1. 解析 `~/.craft-agent/skill-logs/` 下的执行日志
2. 计算每个技能的成功率和失败率
3. 识别异常模式（突然失败、频繁超时、新错误类型）
4. 生成结构化的健康报告
5. 对需要修复的技能给出明确建议

## 执行流程

### 1) 读取日志文件

```bash
# 读取各日志文件
~/.craft-agent/skill-logs/execution.log    # 成功执行记录
~/.craft-agent/skill-logs/failures.log     # 失败执行记录
~/.craft-agent/skill-logs/sessions.log     # 会话记录
```

### 2) 解析日志格式

日志格式：
```
{timestamp}|{event_type}|{tool_name}|{session_id}|{workspace_id}|{error?}
```

示例：
```
2026-03-15T22:00:00+08:00|SUCCESS|mcp__session__skill_validate|session-123|my-workspace
2026-03-15T22:05:00+08:00|FAILURE|mcp__session__render_template|session-124|my-workspace|Template not found
```

### 3) 计算健康指标

对每个技能（tool_name）计算：

| 指标 | 计算方式 |
|------|----------|
| 总执行次数 | success_count + failure_count |
| 成功率 | success_count / total_count |
| 失败次数 | failure_count |
| 最近失败 | 24小时内的失败次数 |
| 主要错误类型 | 失败日志中最常见的错误 |

### 4) 识别问题技能

触发条件（满足任一即标记）：

- 成功率 < 80%
- 失败次数 > 10 且成功率 < 90%
- 最近24小时失败次数 > 5
- 出现新的错误类型（之前30天内未出现）

### 5) 生成报告

按以下格式输出：

```markdown
# 技能健康报告

**生成时间**：{timestamp}
**分析时间范围**：{start_date} 至 {end_date}

## 总体概况

| 指标 | 数值 |
|------|------|
| 总执行次数 | {total_executions} |
| 成功率 | {overall_success_rate}% |
| 需要关注的技能 | {concerning_count} 个 |
| 严重问题技能 | {critical_count} 个 |

## 问题技能详情

### {skill_name} [严重/中等/轻微]

- **成功率**：{success_rate}% (执行 {total} 次)
- **失败次数**：{failure_count}
- **最近24小时失败**：{recent_failures} 次
- **主要错误类型**：{error_type}
- **建议操作**：{actionable_suggestion}

**最近失败记录**：
```
{timestamp} - {error_message}
{timestamp} - {error_message}
```

## 健康技能

以下技能运行正常，成功率 > 90%：

- {skill_name}: {success_rate}%
- {skill_name}: {success_rate}%

## 建议

1. **立即处理**：{critical_skills}
2. **计划修复**：{medium_concern_skills}
3. **持续观察**：{low_concern_skills}
```

## 修复建议模板

根据错误类型给出建议：

| 错误类型 | 建议操作 |
|----------|----------|
| `Template not found` | 检查模板文件路径，更新 skill 配置 |
| `File not found` | 检查依赖文件是否存在，更新路径 |
| `API rate limit` | 添加重试逻辑或增加请求间隔 |
| `Timeout` | 优化执行流程或增加超时时间 |
| `Invalid JSON` | 检查数据格式，添加验证逻辑 |
| `Unknown tool` | 更新 skill 中的工具名称 |
| `Auth required` | 检查认证配置，重新授权 |

## 输出要求

1. 先输出**问题技能**（按严重程度排序）
2. 然后输出**健康技能**（简要列表）
3. 最后输出**行动计划**（1-2-3 优先级）

## 注意事项

- 如果日志文件不存在或为空，明确说明
- 只分析最近 30 天的数据
- 对于执行次数 < 5 的技能，标记为"数据不足"
- 建议必须具体可操作，避免"优化性能"等模糊描述

## 示例对话

```
用户：检查技能健康状态

AI：[运行 skill-monitor]

# 技能健康报告
...
发现问题：render_template 成功率仅 65%
建议：检查模板文件配置...
```
