#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitHub 自动备份脚本 - Auto Backup to GitHub
用途：将工作区关键文件打包并提交到 GitHub 仓库

创建时间：2026-04-19
实施人：老三 宋韵阁
"""

import os
import sys
import subprocess
import tarfile
import shutil
from datetime import datetime
from pathlib import Path

# ============ 配置区域 ============
WORKSPACE_DIR = "/root/.openclaw/workspace"
BACKUP_DIR = "/root/.openclaw/workspace/.backups/github"
GIT_EMAIL = "154977566@qq.com"
GIT_USER = "sol20260203"
REPO_PATH = "/root/.openclaw/workspace/.git-backup"  # 本地备份仓库
# =================================

def setup_backup_repo():
    """设置备份仓库"""
    repo_path = Path(REPO_PATH)
    
    if not repo_path.exists():
        print("📦 克隆备份仓库...")
        subprocess.run([
            "git", "clone",
            "https://github.com/song-family-ai-memory/song-family-ai-memory.git",
            str(repo_path)
        ], check=True)
    
    # 配置 Git 用户
    subprocess.run(["git", "-C", str(repo_path), "config", "user.email", GIT_EMAIL], check=True)
    subprocess.run(["git", "-C", str(repo_path), "config", "user.name", GIT_USER], check=True)
    
    return repo_path

def create_backup_archive():
    """创建备份压缩包"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"backup_{timestamp}.tar.gz"
    archive_path = Path(BACKUP_DIR) / archive_name
    
    # 创建备份目录
    Path(BACKUP_DIR).mkdir(parents=True, exist_ok=True)
    
    # 要备份的文件和目录
    items_to_backup = [
        "MEMORY.md",
        "AGENTS.md",
        "SOUL.md",
        "USER.md",
        "IDENTITY.md",
        "TOOLS.md",
        "memory/",
        "memory_backup_20260418/",
        ".backups/",
    ]
    
    print("📦 创建备份压缩包...")
    with tarfile.open(archive_path, "w:gz") as tar:
        for item in items_to_backup:
            item_path = Path(WORKSPACE_DIR) / item
            if item_path.exists():
                print(f"  ✅ {item}")
                if item_path.is_file():
                    tar.add(item_path, arcname=item)
                else:
                    tar.add(item_path, arcname=item, 
                           filter=lambda x: x if not x.name.endswith(".git") else None)
            else:
                print(f"  ⚠️  {item} (不存在)")
    
    # 计算大小
    size_mb = archive_path.stat().st_size / 1024 / 1024
    print(f"✅ 备份完成：{archive_name} ({size_mb:.2f} MB)")
    
    return archive_path

def commit_and_push(archive_path):
    """提交并推送到 GitHub"""
    repo_path = Path(REPO_PATH)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 复制备份文件到仓库
    backup_subdir = repo_path / "backups" / datetime.now().strftime("%Y-%m")
    backup_subdir.mkdir(parents=True, exist_ok=True)
    
    dest_path = backup_subdir / archive_path.name
    shutil.copy2(archive_path, dest_path)
    
    # Git 提交
    print("🔄 提交到 Git...")
    subprocess.run(["git", "-C", str(repo_path), "add", "."], check=True)
    
    result = subprocess.run(
        ["git", "-C", str(repo_path), "status", "--porcelain"],
        capture_output=True, text=True
    )
    
    if result.stdout.strip():
        subprocess.run([
            "git", "-C", str(repo_path), "commit",
            "-m", f"🤖 自动备份 {timestamp}\n\n服务器：VM-0-13-ubuntu\n文件：{archive_path.name}"
        ], check=True)
        
        print("🚀 推送到 GitHub...")
        subprocess.run(["git", "-C", str(repo_path), "push"], check=True)
        print("✅ 已推送到 GitHub")
    else:
        print("ℹ️  没有变化，跳过提交")
    
    return True

def cleanup_old_backups(keep_days=30):
    """清理旧备份"""
    print(f"🧹 清理 {keep_days} 天前的备份...")
    
    cutoff = datetime.now().timestamp() - (keep_days * 24 * 60 * 60)
    removed_count = 0
    
    for backup_file in Path(BACKUP_DIR).glob("backup_*.tar.gz"):
        if backup_file.stat().st_mtime < cutoff:
            backup_file.unlink()
            removed_count += 1
            print(f"  🗑️  已删除：{backup_file.name}")
    
    if removed_count == 0:
        print("  ✅ 无需清理")
    
    return removed_count

def main():
    """主函数"""
    print("=" * 50)
    print("🗄️  GitHub 自动备份")
    print("=" * 50)
    print()
    
    try:
        # 1. 设置备份仓库
        repo_path = setup_backup_repo()
        print(f"✅ 备份仓库：{repo_path}\n")
        
        # 2. 创建备份压缩包
        archive_path = create_backup_archive()
        print()
        
        # 3. 提交并推送
        commit_and_push(archive_path)
        print()
        
        # 4. 清理旧备份
        cleanup_old_backups()
        print()
        
        print("=" * 50)
        print("✅ 备份完成！")
        print("=" * 50)
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Git 操作失败：{e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 备份失败：{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
