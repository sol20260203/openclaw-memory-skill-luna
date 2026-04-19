#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
服务器健康检查脚本 - Server Health Check
用途：检查 Gateway、Syncthing、磁盘、内存、CPU 等状态，异常时发送飞书通知

创建时间：2026-04-19
实施人：老三 宋韵阁
"""

import os
import sys
import json
import subprocess
import smtplib
import requests
import hmac
import hashlib
import base64
import time
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ============ 配置区域 ============
# 从环境变量读取敏感信息
import dotenv
dotenv.load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))

FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK", "")
FEISHU_SECRET = os.environ.get("FEISHU_SECRET", "")
FEISHU_CONFIG = {
    "webhook": FEISHU_WEBHOOK,
    "secret": FEISHU_SECRET,
    "enabled": bool(FEISHU_WEBHOOK and FEISHU_SECRET),
}
EMAIL_CONFIG = {
    "smtp_server": os.environ.get("SMTP_SERVER", "smtp.qq.com"),
    "smtp_port": int(os.environ.get("SMTP_PORT", "465")),
    "from_email": os.environ.get("FROM_EMAIL", ""),
    "from_password": os.environ.get("SMTP_PASSWORD", ""),
    "to_email": os.environ.get("TO_EMAIL", ""),
}
GITHUB_CONFIG = {
    "repo": os.environ.get("BACKUP_REPO_URL", ""),
    "backup_dir": os.environ.get("WORKSPACE_DIR", "/root/.openclaw/workspace"),
}
# 通知冷却配置（解决通知轰炸问题）
NOTIFICATION_COOLDOWN = {
    "enabled": True,
    "cooldown_minutes": 60,  # 同类通知 60 分钟内不重复发送
    "last_notification": {},  # 记录上次通知时间
}
# =================================

def check_gateway_status():
    """检查 OpenClaw Gateway 状态"""
    try:
        result = subprocess.run(
            ["systemctl", "is-active", "openclaw-gateway.service"],
            capture_output=True, text=True, timeout=10
        )
        status = result.stdout.strip()
        return {
            "name": "OpenClaw Gateway",
            "status": "✅ 正常" if status == "active" else "❌ 异常",
            "detail": status
        }
    except Exception as e:
        return {"name": "OpenClaw Gateway", "status": "❌ 检查失败", "detail": str(e)}

def check_syncthing_status():
    """检查 Syncthing 状态"""
    try:
        # 检查服务状态
        result = subprocess.run(
            ["systemctl", "is-active", "syncthing@root.service"],
            capture_output=True, text=True, timeout=10
        )
        service_status = result.stdout.strip()
        
        # 检查连接状态
        try:
            import urllib.request
            req = urllib.request.urlopen("http://127.0.0.1:8384/rest/system/connections", timeout=5)
            connections = json.loads(req.read().decode())
            connected = connections.get("total", {}).get("connected", False)
            connection_status = "✅ 已连接" if connected else "⚠️ 未连接"
        except:
            connection_status = "❌ 无法访问"
        
        return {
            "name": "Syncthing",
            "status": "✅ 正常" if service_status == "active" else "❌ 异常",
            "detail": f"服务：{service_status}, 连接：{connection_status}"
        }
    except Exception as e:
        return {"name": "Syncthing", "status": "❌ 检查失败", "detail": str(e)}

def check_disk_usage():
    """检查磁盘使用率（同时检查/和/root）"""
    disk_results = []
    
    for path in ["/", "/root"]:
        try:
            result = subprocess.run(["df", "-h", path], capture_output=True, text=True, timeout=10)
            lines = result.stdout.strip().split("\n")
            if len(lines) >= 2:
                parts = lines[1].split()
                usage_percent = int(parts[4].replace("%", ""))
                status = "✅ 正常" if usage_percent < 80 else "⚠️ 警告" if usage_percent < 90 else "❌ 危险"
                disk_results.append(f"{path}: {usage_percent}%")
        except Exception as e:
            disk_results.append(f"{path}: 检查失败")
    
    # 返回最严重的状态
    worst_status = "✅ 正常"
    if any("❌" in r for r in disk_results):
        worst_status = "❌ 危险"
    elif any("⚠️" in r for r in disk_results):
        worst_status = "⚠️ 警告"
    
    return {
        "name": "磁盘使用率",
        "status": worst_status,
        "detail": ", ".join(disk_results)
    }

def check_memory_usage():
    """检查内存使用率"""
    try:
        with open("/proc/meminfo", "r") as f:
            lines = f.readlines()
        
        mem_total = int(lines[0].split()[1])
        mem_available = int(lines[2].split()[1])
        usage_percent = int((mem_total - mem_available) / mem_total * 100)
        
        status = "✅ 正常" if usage_percent < 80 else "⚠️ 警告" if usage_percent < 90 else "❌ 危险"
        return {
            "name": "内存使用率",
            "status": status,
            "detail": f"{usage_percent}% (可用 {mem_available//1024}MB / 总计 {mem_total//1024}MB)"
        }
    except Exception as e:
        return {"name": "内存使用率", "status": "❌ 检查失败", "detail": str(e)}

def check_load_average():
    """检查系统负载"""
    try:
        with open("/proc/loadavg", "r") as f:
            load_1, load_5, load_15 = f.read().split()[:3]
        
        load_1 = float(load_1)
        status = "✅ 正常" if load_1 < 2 else "⚠️ 警告" if load_1 < 4 else "❌ 高负载"
        return {
            "name": "系统负载",
            "status": status,
            "detail": f"1 分钟：{load_1}, 5 分钟：{load_5}, 15 分钟：{load_15}"
        }
    except Exception as e:
        return {"name": "系统负载", "status": "❌ 检查失败", "detail": str(e)}

def run_all_checks():
    """运行所有检查"""
    checks = [
        check_gateway_status(),
        check_syncthing_status(),
        check_disk_usage(),
        check_memory_usage(),
        check_load_average(),
    ]
    
    # 统计异常数量
    critical_count = sum(1 for c in checks if "❌" in c["status"])
    warning_count = sum(1 for c in checks if "⚠️" in c["status"])
    
    overall_status = "❌ 严重" if critical_count > 0 else "⚠️ 警告" if warning_count > 0 else "✅ 正常"
    
    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "overall": overall_status,
        "critical_count": critical_count,
        "warning_count": warning_count,
        "checks": checks
    }

def generate_feishu_signature(secret: str, timestamp: str) -> str:
    """生成飞书签名"""
    string_to_sign = f"{timestamp}\n{secret}"
    hmac_code = hmac.new(
        string_to_sign.encode("utf-8"),
        digestmod=hashlib.sha256
    ).digest()
    signature = base64.b64encode(hmac_code).decode('utf-8')
    return signature

def should_send_notification(notification_type: str) -> bool:
    """检查是否应该发送通知（冷却机制）"""
    if not NOTIFICATION_COOLDOWN["enabled"]:
        return True
    
    now = time.time()
    last_time = NOTIFICATION_COOLDOWN["last_notification"].get(notification_type, 0)
    cooldown_seconds = NOTIFICATION_COOLDOWN["cooldown_minutes"] * 60
    
    if now - last_time > cooldown_seconds:
        NOTIFICATION_COOLDOWN["last_notification"][notification_type] = now
        return True
    else:
        return False

def send_feishu_notification(result):
    """发送飞书通知"""
    if not FEISHU_CONFIG.get("enabled") or not FEISHU_WEBHOOK:
        print("⚠️ 飞书 Webhook 未配置，跳过通知")
        return False
    
    # 通知冷却检查
    notification_type = result["overall"]
    if not should_send_notification(notification_type):
        print(f"⚠️ 通知冷却中，跳过发送（{notification_type}）")
        return False
    
    # 生成时间戳和签名
    timestamp = str(int(time.time()))
    signature = generate_feishu_signature(FEISHU_SECRET, timestamp)
    
    # 构建消息
    status_emoji = "🚨" if result["critical_count"] > 0 else "⚠️" if result["warning_count"] > 0 else "✅"
    
    content = []
    for check in result["checks"]:
        content.append(f"**{check['name']}**: {check['status']} - {check['detail']}")
    
    message = {
        "msg_type": "text",
        "content": {
            "text": f"""{status_emoji} 服务器健康检查报告

时间：{result['timestamp']}
总体状态：{result['overall']}
严重问题：{result['critical_count']} 个
警告：{result['warning_count']} 个

详细检查：
{chr(10).join(content)}

服务器：腾讯云轻量 (VM-0-13-ubuntu)
"""
        }
    }
    
    try:
        # 添加签名和时间戳到消息体
        message["timestamp"] = timestamp
        message["sign"] = signature
        response = requests.post(FEISHU_WEBHOOK, json=message, timeout=10)
        if response.status_code == 200:
            result_data = response.json()
            if result_data.get("code") == 0 or result_data.get("StatusCode") == 0:
                print("✅ 飞书通知已发送")
                return True
            else:
                print(f"❌ 飞书 API 返回错误：{result_data}")
                return False
        else:
            print(f"❌ 飞书通知失败：{response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 发送飞书通知失败：{e}")
        return False

def send_email_notification(result):
    """发送邮件通知（仅在异常时发送）"""
    if result["critical_count"] == 0 and result["warning_count"] == 0:
        return True  # 正常时不发送邮件
    
    subject = f"🚨 服务器异常告警 - {result['timestamp']}"
    
    content = f"""
<html>
<body>
<h2>🚨 服务器健康检查报告</h2>
<p><strong>时间</strong>: {result['timestamp']}</p>
<p><strong>总体状态</strong>: {result['overall']}</p>
<p><strong>严重问题</strong>: {result['critical_count']} 个</p>
<p><strong>警告</strong>: {result['warning_count']} 个</p>

<h3>详细检查：</h3>
<ul>
"""
    
    for check in result["checks"]:
        content += f"<li><strong>{check['name']}</strong>: {check['status']} - {check['detail']}</li>"
    
    content += """
</ul>
<p>服务器：腾讯云轻量 (VM-0-13-ubuntu)</p>
</body>
</html>
"""
    
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_CONFIG["from_email"]
        msg["To"] = EMAIL_CONFIG["to_email"]
        msg["Subject"] = subject
        msg.attach(MIMEText(content, "html", "utf-8"))
        
        server = smtplib.SMTP_SSL(EMAIL_CONFIG["smtp_server"], EMAIL_CONFIG["smtp_port"])
        server.login(EMAIL_CONFIG["from_email"], EMAIL_CONFIG["from_password"])
        server.sendmail(EMAIL_CONFIG["from_email"], EMAIL_CONFIG["to_email"], msg.as_string())
        server.quit()
        
        print("✅ 邮件通知已发送")
        return True
    except Exception as e:
        print(f"❌ 发送邮件通知失败：{e}")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("🔍 服务器健康检查")
    print("=" * 50)
    
    result = run_all_checks()
    
    # 打印结果
    print(f"\n时间：{result['timestamp']}")
    print(f"总体状态：{result['overall']}")
    print(f"严重问题：{result['critical_count']} 个")
    print(f"警告：{result['warning_count']} 个\n")
    
    for check in result["checks"]:
        print(f"{check['status']} {check['name']}: {check['detail']}")
    
    # 发送通知（仅在异常时）
    if result["critical_count"] > 0 or result["warning_count"] > 0:
        print("\n📤 发送通知...")
        send_feishu_notification(result)
        send_email_notification(result)
    else:
        print("\n✅ 所有检查通过，无需发送通知")
    
    # 返回退出码（用于 cron）
    sys.exit(0 if result["critical_count"] == 0 else 1)

if __name__ == "__main__":
    main()
