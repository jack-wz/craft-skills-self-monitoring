#!/usr/bin/env python3
"""
Craft Agent Skill Version Manager
管理技能版本，支持备份、恢复、对比
"""

import os
import sys
import json
import shutil
import argparse
from datetime import datetime
from pathlib import Path
from difflib import unified_diff
from typing import Optional, Dict, List

# 配置路径
SKILL_LOGS_DIR = Path.home() / ".craft-agent" / "skill-logs"
VERSIONS_DIR = SKILL_LOGS_DIR / "versions"
WORKSPACE_SKILLS_DIR = Path.home() / ".craft-agent" / "workspaces" / "my-workspace" / "skills"
GLOBAL_SKILLS_DIR = Path.home() / ".agents" / "skills"


class SkillVersionManager:
    """技能版本管理器"""

    def __init__(self):
        self.versions_dir = VERSIONS_DIR
        self.versions_dir.mkdir(parents=True, exist_ok=True)

    def find_skill_path(self, skill_slug: str) -> Optional[Path]:
        """查找技能路径"""
        # 优先查找工作区技能
        workspace_path = WORKSPACE_SKILLS_DIR / skill_slug / "SKILL.md"
        if workspace_path.exists():
            return workspace_path

        # 其次查找全局技能
        global_path = GLOBAL_SKILLS_DIR / skill_slug / "SKILL.md"
        if global_path.exists():
            return global_path

        # 尝试模糊搜索
        for base_dir in [WORKSPACE_SKILLS_DIR, GLOBAL_SKILLS_DIR]:
            for skill_dir in base_dir.iterdir():
                if skill_dir.is_dir() and skill_slug.lower() in skill_dir.name.lower():
                    skill_path = skill_dir / "SKILL.md"
                    if skill_path.exists():
                        return skill_path

        return None

    def get_current_version(self, skill_path: Path) -> int:
        """获取当前版本号"""
        content = skill_path.read_text()
        for line in content.split("\n"):
            if line.startswith("version:"):
                try:
                    return int(line.split(":")[1].strip())
                except (ValueError, IndexError):
                    pass
        return 1

    def backup_skill(self, skill_slug: str, reason: str = "") -> Dict:
        """备份技能到版本目录"""
        skill_path = self.find_skill_path(skill_slug)
        if not skill_path:
            return {"success": False, "error": f"未找到技能: {skill_slug}"}

        current_version = self.get_current_version(skill_path)
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_filename = f"{skill_slug}-v{current_version}-{timestamp}.md"
        backup_path = self.versions_dir / backup_filename

        # 复制文件
        shutil.copy2(skill_path, backup_path)

        # 记录版本信息
        version_info = {
            "skill_slug": skill_slug,
            "version": current_version,
            "timestamp": datetime.now().isoformat(),
            "backup_path": str(backup_path),
            "original_path": str(skill_path),
            "reason": reason,
            "file_size": skill_path.stat().st_size
        }

        # 写入版本元数据
        meta_path = self.versions_dir / f"{backup_filename}.meta.json"
        meta_path.write_text(json.dumps(version_info, indent=2, ensure_ascii=False))

        return {
            "success": True,
            "backup_path": str(backup_path),
            "version": current_version,
            "timestamp": timestamp
        }

    def restore_skill(self, skill_slug: str, version: Optional[int] = None, backup_path: Optional[str] = None) -> Dict:
        """恢复技能到指定版本"""
        skill_path = self.find_skill_path(skill_slug)
        if not skill_path:
            return {"success": False, "error": f"未找到技能: {skill_slug}"}

        # 确定备份文件
        if backup_path:
            source = Path(backup_path)
        elif version:
            # 查找指定版本的备份
            backups = self.list_versions(skill_slug)
            matching = [b for b in backups if b.get("version") == version]
            if not matching:
                return {"success": False, "error": f"未找到版本 {version} 的备份"}
            source = Path(matching[-1]["backup_path"])  # 使用最新的匹配版本
        else:
            return {"success": False, "error": "必须指定 version 或 backup_path"}

        if not source.exists():
            return {"success": False, "error": f"备份文件不存在: {source}"}

        # 先备份当前版本
        self.backup_skill(skill_slug, reason="恢复前的自动备份")

        # 恢复文件
        shutil.copy2(source, skill_path)

        # 记录恢复操作
        log_entry = f"{datetime.now().isoformat()}|RESTORE|{skill_slug}|{source.name}\n"
        log_path = SKILL_LOGS_DIR / "rollback.log"
        with open(log_path, "a") as f:
            f.write(log_entry)

        return {
            "success": True,
            "restored_from": str(source),
            "restored_to": str(skill_path)
        }

    def list_versions(self, skill_slug: str) -> List[Dict]:
        """列出技能的所有版本"""
        versions = []
        for meta_file in self.versions_dir.glob(f"{skill_slug}-*.meta.json"):
            try:
                meta = json.loads(meta_file.read_text())
                versions.append(meta)
            except (json.JSONDecodeError, KeyError):
                continue

        # 按时间倒序排序
        versions.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return versions

    def compare_versions(self, skill_slug: str, version_a: Optional[int] = None, version_b: Optional[int] = None) -> Dict:
        """对比两个版本的差异"""
        versions = self.list_versions(skill_slug)
        if len(versions) < 1:
            return {"success": False, "error": "没有可用的版本"}

        # 默认对比最新两个版本
        if version_a is None:
            file_a = Path(versions[0]["backup_path"]) if versions else None
        else:
            matching = [v for v in versions if v.get("version") == version_a]
            file_a = Path(matching[0]["backup_path"]) if matching else None

        if version_b is None:
            file_b = Path(versions[1]["backup_path"]) if len(versions) > 1 else None
        else:
            matching = [v for v in versions if v.get("version") == version_b]
            file_b = Path(matching[0]["backup_path"]) if matching else None

        if not file_a or not file_a.exists():
            return {"success": False, "error": f"版本 A 文件不存在"}
        if not file_b or not file_b.exists():
            return {"success": False, "error": f"版本 B 文件不存在"}

        content_a = file_a.read_text().splitlines(keepends=True)
        content_b = file_b.read_text().splitlines(keepends=True)

        diff = unified_diff(
            content_b,
            content_a,
            fromfile=f"Version {version_b or 'B'} ({file_b.name})",
            tofile=f"Version {version_a or 'A'} ({file_a.name})",
            lineterm=""
        )

        return {
            "success": True,
            "diff": "".join(diff),
            "file_a": str(file_a),
            "file_b": str(file_b)
        }

    def update_version(self, skill_slug: str, new_content: str, reason: str) -> Dict:
        """更新技能内容并创建新版本"""
        skill_path = self.find_skill_path(skill_slug)
        if not skill_path:
            return {"success": False, "error": f"未找到技能: {skill_slug}"}

        # 备份当前版本
        backup_result = self.backup_skill(skill_slug, reason=reason)
        if not backup_result["success"]:
            return backup_result

        # 更新版本号
        current_version = backup_result["version"]
        new_version = current_version + 1

        # 更新 frontmatter 中的版本号
        lines = new_content.split("\n")
        updated = False
        for i, line in enumerate(lines):
            if line.strip().startswith("version:"):
                lines[i] = f"version: {new_version}"
                updated = True
                break

        if not updated:
            # 在 frontmatter 中添加版本号
            for i, line in enumerate(lines):
                if line.strip().startswith("description:"):
                    lines.insert(i + 1, f"version: {new_version}")
                    lines.insert(i + 2, f"lastModified: {datetime.now().isoformat()}")
                    break

        # 写入更新后的内容
        skill_path.write_text("\n".join(lines))

        return {
            "success": True,
            "old_version": current_version,
            "new_version": new_version,
            "backup_path": backup_result["backup_path"]
        }


def main():
    parser = argparse.ArgumentParser(description="Craft Agent Skill Version Manager")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # 备份命令
    backup_parser = subparsers.add_parser("backup", help="备份技能")
    backup_parser.add_argument("skill_slug", help="技能名称")

    # 恢复命令
    restore_parser = subparsers.add_parser("restore", help="恢复技能版本")
    restore_parser.add_argument("skill_slug", help="技能名称")
    restore_parser.add_argument("--version", type=int, help="版本号")
    restore_parser.add_argument("--backup", help="备份文件路径")

    # 列出版本命令
    list_parser = subparsers.add_parser("list", help="列出技能的所有版本")
    list_parser.add_argument("skill_slug", help="技能名称")

    # 对比命令
    diff_parser = subparsers.add_parser("diff", help="对比两个版本的差异")
    diff_parser.add_argument("skill_slug", help="技能名称")
    diff_parser.add_argument("--version-a", type=int, help="版本 A")
    diff_parser.add_argument("--version-b", type=int, help="版本 B")

    args = parser.parse_args()

    manager = SkillVersionManager()

    if args.command == "backup":
        result = manager.backup_skill(args.skill_slug)
        if result["success"]:
            print(f"✓ 备份成功: {result['backup_path']}")
        else:
            print(f"✗ 备份失败: {result['error']}")
            sys.exit(1)

    elif args.command == "restore":
        result = manager.restore_skill(args.skill_slug, args.version, args.backup)
        if result["success"]:
            print(f"✓ 恢复成功")
            print(f"  从: {result['restored_from']}")
            print(f"  到: {result['restored_to']}")
        else:
            print(f"✗ 恢复失败: {result['error']}")
            sys.exit(1)

    elif args.command == "list":
        versions = manager.list_versions(args.skill_slug)
        if versions:
            print(f"技能 '{args.skill_slug}' 的版本历史:")
            for v in versions:
                print(f"  v{v['version']} - {v['timestamp']} - {v.get('reason', 'N/A')}")
        else:
            print(f"未找到技能 '{args.skill_slug}' 的版本记录")

    elif args.command == "diff":
        result = manager.compare_versions(args.skill_slug, args.version_a, args.version_b)
        if result["success"]:
            print(result["diff"])
        else:
            print(f"✗ 对比失败: {result['error']}")
            sys.exit(1)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
