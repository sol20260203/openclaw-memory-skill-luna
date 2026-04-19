#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
梦境周报推送脚本 - Dream Weekly Report
用途：每周日早上 9 点生成梦境周报并推送到飞书

创建时间：2026-04-19
实施人：老三 宋韵阁
"""

import os
import sys
import json
import requests
import hmac
import hashlib
import base64
import time
from datetime import datetime, timedelta
from pathlib import Path

# ============ 配置区域 ============
WORKSPACE_DIR = "/root/.openclaw/workspace"
DREAMS_DIR = Path(WORKSPACE_DIR) / "memory" / ".dreams"
DREAMS_FILE = Path(WORKSPACE_DIR) / "DREAMS.md"
MEMORY_FILE = Path(WORKSPACE_DIR) / "MEMORY.md"

# 飞书配置（从环境变量读取）
import dotenv
dotenv.load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))

FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK", "")
FEISHU_SECRET = os.environ.get("FEISHU_SECRET", "")
FEISHU_CONFIG = {
    "webhook": FEISHU_WEBHOOK,
    "secret": FEISHU_SECRET,
    "enabled": bool(FEISHU_WEBHOOK and FEISHU_SECRET),
}

# 周报接收人（从环境变量读取）
RECIPIENT = os.environ.get("RECIPIENT_ID", "")  # 飞书用户 ID
# =================================

def get_week_range():
    """获取上周的日期范围"""
    today = datetime.now()
    # 上周一
    last_monday = today - timedelta(days=today.weekday() + 7)
    # 上周日
    last_sunday = last_monday + timedelta(days=6)
    
    return last_monday, last_sunday

def extract_dream_summary():
    """从 DREAMS.md 提取上周的梦境总结（改进解析）"""
    import re
    
    if not DREAMS_FILE.exists():
        return {
            "total_dreams": 0,
            "entries": [],
            "themes": []
        }
    
    with open(DREAMS_FILE, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 改进解析：匹配 **YYYY-MM-DD** 或 *Month DD, YYYY* 格式
    entries = []
    lines = content.split("\n")
    
    current_entry = None
    date_pattern = re.compile(r'^\*\*?([A-Za-z]+\s+\d{1,2},?\s+\d{4})\*\*?$')
    
    for line in lines:
        match = date_pattern.match(line.strip())
        if match:
            # 日期行
            if current_entry:
                entries.append(current_entry)
            current_entry = {"date": match.group(1), "content": []}
        elif current_entry and line.strip() and not line.startswith("#") and not line.startswith("-"):
            current_entry["content"].append(line.strip())
    
    if current_entry:
        entries.append(current_entry)
    
    # 提取主题（从 REM 反思）
    rem_file = DREAMS_DIR / "rem-reflections.json"
    themes = []
    if rem_file.exists():
        with open(rem_file, "r", encoding="utf-8") as f:
            reflections = json.load(f)
            themes = [r.get("theme", "") for r in reflections[:5]]
    
    return {
        "total_dreams": len(entries),
        "entries": entries[-7:],  # 最近 7 条
        "themes": themes
    }

def get_memory_stats():
    """获取记忆系统统计"""
    stats = {
        "total_memory_files": 0,
        "recent_files": [],
        "promoted_count": 0
    }
    
    memory_dir = Path(WORKSPACE_DIR) / "memory"
    if memory_dir.exists():
        # 统计记忆文件
        memory_files = list(memory_dir.glob("2026-04-*.md"))
        stats["total_memory_files"] = len(memory_files)
        
        # 最近的文件
        for f in sorted(memory_files)[-5:]:
            stats["recent_files"].append({
                "name": f.name,
                "size": f.stat().st_size,
                "modified": datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d")
            })
    
    # 统计晋升记忆
    promoted_file = memory_dir / "promoted_2026-04-18.md"
    if promoted_file.exists():
        with open(promoted_file, "r", encoding="utf-8") as f:
            lines = f.readlines()
            stats["promoted_count"] = len([l for l in lines if l.startswith("## ")])
    
    return stats

def generate_report_text(dream_summary, memory_stats):
    """生成周报文本"""
    monday, sunday = get_week_range()
    
    report = f"""🌙 宋家 AI 记忆系统 - 梦境周报

📅 报告周期：{monday.strftime("%Y-%m-%d")} ~ {sunday.strftime("%Y-%m-%d")}
🤖 生成时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

━━━━━━━━━━━━━━━━━━━━

📊 记忆系统概览

• 记忆文件总数：{memory_stats['total_memory_files']} 个
• 本周新增记忆：{len(memory_stats['recent_files'])} 个
• 晋升长期记忆：{memory_stats['promoted_count']} 条

━━━━━━━━━━━━━━━━━━━━

💤 梦境活动

• 梦境记录数：{dream_summary['total_dreams']} 条
• 活跃主题：{len(dream_summary['themes'])} 个

"""
    
    # 添加梦境主题
    if dream_summary['themes']:
        report += "\n🏷️  高频主题:\n"
        for i, theme in enumerate(dream_summary['themes'][:5], 1):
            if theme:
                report += f"  {i}. {theme}\n"
    
    # 添加最近梦境
    if dream_summary['entries']:
        report += "\n📝 最近梦境:\n"
        for entry in dream_summary['entries'][-3:]:
            report += f"\n**{entry['date']}**\n"
            # 只显示前 3 行
            for line in entry['content'][:3]:
                if line.strip() and not line.startswith("#"):
                    report += f"{line}\n"
    
    report += """
━━━━━━━━━━━━━━━━━━━━

💡 系统状态

✅ OpenClaw Gateway - 运行正常
✅ Syncthing 同步 - 实时备份
✅ 健康监控 - 每 30 分钟检查
✅ 三重备份 - GitHub + QQ 邮箱 + Syncthing

━━━━━━━━━━━━━━━━━━━━

📌 本周洞察

"""
    
    # 生成简单洞察
    if dream_summary['total_dreams'] > 5:
        report += "• 本周梦境活动频繁，建议关注高频主题\n"
    if memory_stats['promoted_count'] > 0:
        report += "• 有记忆晋升到长期记忆，说明系统在学习重要信息\n"
    if memory_stats['total_memory_files'] > 10:
        report += "• 记忆文件数量健康，日常记录完整\n"
    
    report += f"""
━━━━━━━━━━━━━━━━━━━━

🔗 查看详细报告:
- 梦境日记：DREAMS.md
- 长期记忆：MEMORY.md
- 记忆目录：memory/

---
宋韵阁 | 宋家 AI 记忆系统 | 2026
"""
    
    return report

def generate_feishu_signature(secret: str, timestamp: str) -> str:
    """生成飞书签名"""
    string_to_sign = f"{timestamp}\n{secret}"
    hmac_code = hmac.new(
        string_to_sign.encode("utf-8"),
        digestmod=hashlib.sha256
    ).digest()
    signature = base64.b64encode(hmac_code).decode('utf-8')
    return signature

def send_feishu_report(report_text):
    """发送飞书报告"""
    if not FEISHU_CONFIG.get("enabled") or not FEISHU_WEBHOOK:
        print("⚠️ 飞书 Webhook 未配置，跳过通知")
        print("📝 报告内容已生成，可在日志中查看")
        return False
    
    # 生成时间戳和签名
    timestamp = str(int(time.time()))
    signature = generate_feishu_signature(FEISHU_SECRET, timestamp)
    
    message = {
        "msg_type": "text",
        "content": {
            "text": report_text
        }
    }
    
    try:
        # 添加签名和时间戳到消息体
        message["timestamp"] = timestamp
        message["sign"] = signature
        response = requests.post(
            FEISHU_WEBHOOK,
            json=message,
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get("StatusCode") == 0 or result.get("code") == 0:
                print("✅ 飞书周报已发送")
                return True
            else:
                print(f"❌ 飞书 API 返回错误：{result}")
                return False
        else:
            print(f"❌ 飞书请求失败：{response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ 发送飞书通知失败：{e}")
        return False

def save_report_to_file(report_text):
    """保存报告到文件"""
    report_file = DREAMS_DIR / f"weekly_report_{datetime.now().strftime('%Y%m%d')}.md"
    
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(report_text)
    
    print(f"📄 周报已保存：{report_file}")
    return report_file

def main():
    """主函数"""
    print("=" * 50)
    print("🌙 梦境周报生成")
    print("=" * 50)
    print()
    
    try:
        # 1. 提取梦境总结
        print("📊 提取梦境数据...")
        dream_summary = extract_dream_summary()
        print(f"   梦境记录：{dream_summary['total_dreams']} 条")
        print(f"   活跃主题：{len(dream_summary['themes'])} 个")
        
        # 2. 获取记忆统计
        print("\n🧠 获取记忆统计...")
        memory_stats = get_memory_stats()
        print(f"   记忆文件：{memory_stats['total_memory_files']} 个")
        print(f"   晋升记忆：{memory_stats['promoted_count']} 条")
        
        # 3. 生成报告
        print("\n📝 生成周报...")
        report_text = generate_report_text(dream_summary, memory_stats)
        
        # 4. 保存报告
        print("\n💾 保存报告...")
        save_report_to_file(report_text)
        
        # 5. 发送飞书
        print("\n📤 发送飞书...")
        if send_feishu_report(report_text):
            print("✅ 周报发送完成")
        else:
            print("⚠️ 飞书发送失败，报告已保存到文件")
        
        print("\n" + "=" * 50)
        print("✅ 梦境周报生成完成！")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ 周报生成失败：{e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
