---
name: skill-self-healer
description: 自动修复问题技能，生成修复提案并更新 SKILL.md 文件
alwaysAllow:
  - Bash
  - Read
  - Write
  - Edit
---

# 技能自修复器 (Skill Self-Healer)

当 skill-monitor 发现问题技能，或用户请求"修复技能/更新 skill/自修复"时使用本技能。

## 目标

1. 分析问题技能的失败历史
2. 识别根本原因
3. 生成修复提案
4. 创建新版本（备份原版本）
5. 应用修复（需用户确认）

## 执行流程

### 1) 接收问题技能

输入格式：
```json
{
  "skill_name": "render_template",
  "success_rate": 65,
  "main_error": "Template not found",
  "failure_count": 15
}
```

### 2) 收集诊断信息

```bash
# 读取失败日志
grep "FAILURE|{skill_name}" ~/.craft-agent/skill-logs/failures.log

# 读取技能定义
find ~/.craft-agent/workspaces -name "{skill_slug}/SKILL.md"
find ~/.agents/skills -name "{skill_slug}/SKILL.md"
```

### 3) 分析失败模式

从失败日志中提取：
- 错误类型分布
- 失败时间趋势（是否突然增加）
- 相关上下文（是否有其他变化）

### 4) 生成修复提案

根据错误类型生成修复方案：

| 错误类型 | 修复策略 |
|----------|----------|
| **文件/资源不存在** | 检查路径配置，添加文件存在性检查 |
| **API 变更** | 更新 API 调用参数，添加版本兼容处理 |
| **权限问题** | 添加权限检查，更新 alwaysAllow 列表 |
| **超时** | 优化流程，添加超时处理 |
| **格式错误** | 添加输入验证，改进错误提示 |

### 5) 版本管理

**创建版本快照**：
```bash
# 备份当前版本
cp ~/.craft-agent/workspaces/my-workspace/skills/{skill_slug}/SKILL.md \
   ~/.craft-agent/skill-logs/versions/{skill_slug}-v{version}-{date}.md
```

**更新 frontmatter**：
```yaml
---
name: skill-name
description: 技能描述
version: 2
lastModified: 2026-03-15T22:00:00
changeLog:
  - version: 2
    date: 2026-03-15T22:00:00
    reason: "修复模板文件路径问题"
    proposedBy: "skill-self-healer"
    approvedBy: "user"
  - version: 1
    date: 2026-02-01T10:00:00
    reason: "初始版本"
---
```

### 6) 生成修复报告

```markdown
# 技能修复提案

**技能名称**：{skill_name}
**当前版本**：v{current_version}
**提案版本**：v{proposed_version}

## 问题诊断

- **主要错误**：{main_error}
- **失败率**：{failure_rate}%
- **影响范围**：{affected_sessions} 个会话

## 根本原因

{analysis_of_root_cause}

## 修复方案

{proposed_changes}

## 变更详情

### 修改位置
- 文件：{file_path}
- 行数：{line_numbers}

### 具体变更
```diff
- {old_content}
+ {new_content}
```

## 风险评估

- **风险等级**：{low/medium/high}
- **影响范围**：{impact_scope}
- **回滚方案**：{rollback_plan}

## 建议

{recommendation}

是否应用此修复？
```

## 修复模板

### 模板 1：添加错误处理

```diff
## 执行流程

1. 读取文件
2. 处理数据
+ 2.5. 如果处理失败，记录错误并尝试备用方案
3. 输出结果
```

### 模板 2：更新路径配置

```diff
---
alwaysAllow:
  - Bash
+requiredSources:
+  - feishu
---
```

### 模板 3：添加验证逻辑

```diff
## 注意事项

+ 执行前检查：
+ - 确认文件存在
+ - 验证权限充足
+ - 检查 API 可用性
```

## 自动执行规则

以下情况可以**自动执行**（无需用户确认）：
- 修复明显的拼写错误
- 添加缺失的错误处理
- 更新过时的文件路径

以下情况**需要用户确认**：
- 修改核心逻辑
- 更改工具权限
- 修改输出格式
- 风险等级为中或高

## 回滚机制

如果修复后问题仍然存在或变得更糟：

```bash
# 查看版本历史
ls -lt ~/.craft-agent/skill-logs/versions/{skill_slug}-*

# 回滚到指定版本
cp ~/.craft-agent/skill-logs/versions/{skill_slug}-v{version}-{date}.md \
   ~/.craft-agent/workspaces/my-workspace/skills/{skill_slug}/SKILL.md

# 记录回滚
echo "$(date -Iseconds)|ROLLBACK|{skill_slug}|v{new_version}→v{old_version}|{reason}" \
     >> ~/.craft-agent/skill-logs/rollback.log
```

## 注意事项

1. **始终备份**：修改前必须备份原版本
2. **小步迭代**：一次只修复一个问题
3. **可验证**：修复后应有明确的验证方法
4. **可回滚**：任何时候都能回到上一个稳定版本

## 示例对话

```
用户：skill-monitor 发现 render_template 有问题

AI：[运行 skill-self-healer]

# 技能修复提案
...
问题：模板路径配置错误
修复：添加路径检查和备用路径
是否应用？ [Y/n]
```
