---
name: session-manager
description: 管理 Craft Agents 会话，清理、归档和分析会话数据
alwaysAllow:
  - Bash
---

# 会话管理器 (Session Manager)

当用户请求"清理会话/归档会话/分析会话/会话管理"时使用本技能。

## 目标

1. 清理会话中的临时文件（node_modules、缓存等）
2. 归档旧会话到指定目录
3. 分析会话使用情况
4. 释放磁盘空间

## 执行流程

### 1) 分析当前状态

```bash
# 统计会话总体情况
SESSIONS_DIR="$HOME/.craft-agent/workspaces/sessions"
TOTAL_SIZE=$(du -sh "$SESSIONS_DIR" 2>/dev/null | cut -f1)
TOTAL_SESSIONS=$(find "$SESSIONS_DIR" -maxdepth 1 -type d -name "26*" | wc -l)
```

### 2) 查找大文件

```bash
# 查找包含 node_modules 的会话
find "$SESSIONS_DIR" -name "node_modules" -type d -exec du -sh {} \; | sort -hr

# 查找超过 10MB 的会话
du -sh "$SESSIONS_DIR"/*/ 2>/dev/null | sort -hr | head -10
```

### 3) 清理选项

| 清理类型 | 说明 | 可恢复 |
|----------|------|--------|
| node_modules | npm 依赖，可重新生成 | ✅ 是 |
| out/ | 构建输出 | ✅ 是 |
| downloads/ | 下载的文件 | ❌ 否 |
| long_responses/ | 长响应缓存 | ✅ 是 |
| 附件 | 用户上传的文件 | ❌ 否 |

### 4) 归档选项

```bash
# 归档 30 天前的会话
ARCHIVE_DIR="$HOME/.craft-agent/sessions-archive"
mkdir -p "$ARCHIVE_DIR"

find "$SESSIONS_DIR" -maxdepth 1 -type d -name "26*" -mtime +30 -exec mv {} "$ARCHIVE_DIR/" \;
```

## 自动化规则

可以添加到 automations.json 进行定期清理：

```json
{
  "cron": "0 2 * * 0",
  "timezone": "Asia/Shanghai",
  "labels": ["Session-Cleanup"],
  "actions": [
    {
      "type": "prompt",
      "prompt": "运行 @session-manager，清理超过 30 天的旧会话"
    }
  ]
}
```

## 输出格式

```markdown
# 会话管理报告

**生成时间**：{timestamp}

## 总体情况
- 会话总数：{total_sessions}
- 总大小：{total_size}
- 可释放空间：{freeable_space}

## 发现的问题
1. {problem_1}
2. {problem_2}

## 清理建议
- {suggestion_1}
- {suggestion_2}

## 执行的操作
- {action_1} (已释放 {size})
- {action_2} (已释放 {size})
```

## 注意事项

1. **保留重要会话** - 清理前确认会话不再需要
2. **归档而非删除** - 对于可能需要的会话，先归档
3. **备份优先** - 清理前确保重要数据已备份
4. **分批处理** - 大量会话分批处理，避免一次性删除太多

## 安全清理规则

✅ **可以删除**：
- node_modules/ (可重新 npm install)
- out/、dist/、build/ (构建输出)
- .cache/ (缓存文件)
- long_responses/ (临时长响应)

⚠️ **需要确认**：
- downloads/ (可能包含用户下载的文件)
- data/ (可能包含用户数据)
- 30 天内的会话

❌ **不要删除**：
- session.jsonl (会话记录)
- plans/ (用户计划)
- attachments/ (用户附件，除非确认不需要)

## 示例对话

```
用户：清理一下会话

AI：[运行 session-manager]

# 会话管理报告
...
发现 2 个大会话包含 node_modules
是否清理？ [Y/n]
```
