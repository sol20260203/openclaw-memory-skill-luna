#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QQ 邮箱自动备份脚本 - Email Backup
用途：将关键文件打包并通过 QQ 邮箱发送

创建时间：2026-04-19
实施人：老三 宋韵阁
"""

import os
import sys
import smtplib
import tarfile
import base64
from datetime import datetime
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# ============ 配置区域 ============
import dotenv
dotenv.load_dotenv()

# 邮件大小限制（MB）
MAX_ATTACHMENT_MB = 25

EMAIL_CONFIG = {
    "smtp_server": os.environ.get("SMTP_SERVER", "smtp.qq.com"),
    "smtp_port": int(os.environ.get("SMTP_PORT", "465")),
    "from_email": os.environ.get("FROM_EMAIL", ""),
    "from_password": os.environ.get("SMTP_PASSWORD", ""),
    "to_email": os.environ.get("TO_EMAIL", ""),
}

WORKSPACE_DIR = "/root/.openclaw/workspace"
BACKUP_DIR = "/root/.openclaw/workspace/.backups/email"

# 要备份的文件和目录
ITEMS_TO_BACKUP = [
    "MEMORY.md",
    "AGENTS.md",
    "SOUL.md",
    "USER.md",
    "IDENTITY.md",
    "TOOLS.md",
    "HEARTBEAT.md",
    "progress.md",
    "findings.md",
    "task_plan.md",
    "memory/2026-04-*.md",  # 最近记忆
]
# =================================

def create_backup_archive():
    """创建备份压缩包"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive_name = f"song_family_memory_{timestamp}.tar.gz"
    archive_path = Path(BACKUP_DIR) / archive_name
    
    # 创建备份目录
    Path(BACKUP_DIR).mkdir(parents=True, exist_ok=True)
    
    print("📦 创建备份压缩包...")
    with tarfile.open(archive_path, "w:gz") as tar:
        for item_pattern in ITEMS_TO_BACKUP:
            # 处理通配符
            if "*" in item_pattern:
                import glob
                matches = glob.glob(str(Path(WORKSPACE_DIR) / item_pattern))
                for match in matches:
                    rel_path = Path(match).relative_to(WORKSPACE_DIR)
                    print(f"  ✅ {rel_path}")
                    tar.add(match, arcname=str(rel_path))
            else:
                item_path = Path(WORKSPACE_DIR) / item_pattern
                if item_path.exists():
                    print(f"  ✅ {item_pattern}")
                    if item_path.is_file():
                        tar.add(item_path, arcname=item_pattern)
                    else:
                        tar.add(item_path, arcname=item_pattern,
                               filter=lambda x: x if not x.name.endswith(".git") else None)
                else:
                    print(f"  ⚠️  {item_pattern} (不存在)")
    
    # 计算大小
    size_mb = archive_path.stat().st_size / 1024 / 1024
    print(f"✅ 备份完成：{archive_name} ({size_mb:.2f} MB)")
    
    return archive_path

def send_email_with_attachment(archive_path):
    """发送带附件的邮件（带大小检查）"""
    # 检查附件大小
    size_mb = archive_path.stat().st_size / 1024 / 1024
    if size_mb > MAX_ATTACHMENT_MB:
        print(f"⚠️ 附件过大 ({size_mb:.1f}MB > {MAX_ATTACHMENT_MB}MB)，跳过发送")
        return False
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    subject = f"📦 宋家记忆自动备份 - {timestamp}"
    
    # 计算备份统计
    file_count = 0
    total_size = 0
    with tarfile.open(archive_path, "r:gz") as tar:
        for member in tar.getmembers():
            file_count += 1
            total_size += member.size
    
    # 构建邮件内容
    html_content = f"""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6;">
<h2 style="color: #2c3e50;">📦 宋家记忆自动备份</h2>

<p><strong>发送时间</strong>: {timestamp}</p>
<p><strong>备份文件</strong>: {archive_path.name}</p>
<p><strong>文件大小</strong>: {archive_path.stat().st_size / 1024 / 1024:.2f} MB</p>
<p><strong>文件数量</strong>: {file_count} 个</p>
<p><strong>原始大小</strong>: {total_size / 1024 / 1024:.2f} MB</p>

<h3 style="color: #3498db;">备份内容</h3>
<ul>
    <li>MEMORY.md - 长期记忆</li>
    <li>AGENTS.md - 工作空间规范</li>
    <li>SOUL.md - 身份与人格</li>
    <li>USER.md - 用户信息</li>
    <li>IDENTITY.md - 身份标识</li>
    <li>TOOLS.md - 工具配置</li>
    <li>HEARTBEAT.md - 心跳任务</li>
    <li>progress.md - 进度日志</li>
    <li>findings.md - 研究发现</li>
    <li>task_plan.md - 任务计划</li>
    <li>memory/*.md - 每日记忆</li>
</ul>

<h3 style="color: #3498db;">三重备份体系</h3>
<ol>
    <li>✅ <strong>QQ 邮箱</strong> - 本邮件</li>
    <li>⏳ <strong>GitHub 仓库</strong> - 自动备份脚本运行中</li>
    <li>✅ <strong>腾讯云服务器</strong> - Syncthing 实时同步</li>
</ol>

<p style="color: #7f8c8d; font-size: 12px; margin-top: 30px;">
服务器：腾讯云轻量 (VM-0-13-ubuntu)<br>
自动备份系统 - 宋韵阁<br>
{timestamp}
</p>
</body>
</html>
"""
    
    # 创建邮件
    msg = MIMEMultipart()
    msg["From"] = EMAIL_CONFIG["from_email"]
    msg["To"] = EMAIL_CONFIG["to_email"]
    msg["Subject"] = subject
    
    # 添加正文
    msg.attach(MIMEText(html_content, "html", "utf-8"))
    
    # 添加附件
    with open(archive_path, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header(
            "Content-Disposition",
            f"attachment; filename={archive_path.name}"
        )
        msg.attach(part)
    
    # 发送邮件
    try:
        print("📤 发送邮件...")
        server = smtplib.SMTP_SSL(
            EMAIL_CONFIG["smtp_server"],
            EMAIL_CONFIG["smtp_port"]
        )
        server.login(EMAIL_CONFIG["from_email"], EMAIL_CONFIG["from_password"])
        server.sendmail(
            EMAIL_CONFIG["from_email"],
            EMAIL_CONFIG["to_email"],
            msg.as_string()
        )
        server.quit()
        
        print("✅ 邮件已发送")
        return True
        
    except Exception as e:
        print(f"❌ 邮件发送失败：{e}")
        return False

def cleanup_old_backups(keep_days=7):
    """清理旧备份（邮箱备份保留 7 天）"""
    print(f"🧹 清理 {keep_days} 天前的本地备份...")
    
    cutoff = datetime.now().timestamp() - (keep_days * 24 * 60 * 60)
    removed_count = 0
    
    for backup_file in Path(BACKUP_DIR).glob("song_family_memory_*.tar.gz"):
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
    print("📧 QQ 邮箱自动备份")
    print("=" * 50)
    print()
    
    try:
        # 1. 创建备份压缩包
        archive_path = create_backup_archive()
        print()
        
        # 2. 发送邮件
        if send_email_with_attachment(archive_path):
            print()
            
            # 3. 清理旧备份
            cleanup_old_backups()
            print()
            
            print("=" * 50)
            print("✅ 邮箱备份完成！")
            print("=" * 50)
        else:
            print("❌ 邮件发送失败")
            sys.exit(1)
        
    except Exception as e:
        print(f"❌ 备份失败：{e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
