# ⚙️ 银月技能配置指南

本文档详细说明如何配置银月技能。

---

## 环境变量配置

### 位置

`config/.env` 文件

### 必填配置

#### 飞书配置（如需通知）

```bash
# 飞书机器人 Webhook URL
FEISHU_WEBHOOK=https://open.feishu.cn/open-apis/bot/v2/hook/YOUR_WEBHOOK

# 飞书签名密钥
FEISHU_SECRET=YOUR_SECRET
```

**获取方式**:
1. 打开飞书群
2. 设置 → 群机器人
3. 添加机器人 → 自定义机器人
4. 复制 Webhook 地址和签名密钥

#### QQ 邮箱配置（如需邮件备份）

```bash
# SMTP 服务器
SMTP_SERVER=smtp.qq.com

# SMTP 端口
SMTP_PORT=465

# 发件邮箱
FROM_EMAIL=your_qq_email@qq.com

# SMTP 授权码（不是 QQ 密码！）
SMTP_PASSWORD=YOUR_SMTP_AUTH_CODE

# 收件邮箱
TO_EMAIL=recipient@qq.com
```

**获取授权码**:
1. 登录 QQ 邮箱
2. 设置 → 账户
3. 开启 SMTP 服务
4. 生成授权码

#### GitHub 配置（如需 GitHub 备份）

```bash
# GitHub 用户名
GITHUB_USER=your_username

# GitHub 邮箱
GITHUB_EMAIL=your_email@example.com

# 备份仓库 URL
BACKUP_REPO_URL=https://github.com/your_username/your_repo.git
```

### 可选配置

```bash
# 通知冷却时间（分钟）
NOTIFICATION_COOLDOWN_MINUTES=60

# 是否启用通知
NOTIFICATION_ENABLED=true

# 邮件附件大小限制（MB）
MAX_ATTACHMENT_MB=25

# 工作空间路径
WORKSPACE_DIR=/root/.openclaw/workspace

# 日志级别
LOG_LEVEL=INFO

# 调试模式
DEBUG_MODE=false
```

---

## YAML 配置文件

### 位置

`config/config.yaml`

### 示例

详见 `config/config.example.yaml`

---

## 验证配置

```bash
# 运行测试
python scripts/acceptance_test.py

# 检查环境变量
python -c "import os; print(os.environ.get('FEISHU_WEBHOOK'))"
```

---

## 故障排查

### 问题 1: 飞书通知失败

**检查**:
```bash
# 验证 Webhook URL
curl -X POST "YOUR_WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"msg_type":"text","content":{"text":"test"}}'
```

### 问题 2: 邮箱发送失败

**检查**:
- SMTP 授权码是否正确
- 端口 465 是否开放
- 邮箱是否开启 SMTP 服务

### 问题 3: GitHub push 失败

**检查**:
- GitHub token 是否有效
- 仓库是否存在
- 是否有写入权限

---

## 安全建议

1. **不要提交 .env 文件到 Git**
   - 已添加到 .gitignore
   - 只分享 .env.example

2. **定期更换密钥**
   - 飞书签名密钥
   - SMTP 授权码
   - GitHub token

3. **使用私有仓库**
   - 备份仓库建议设为私有
   - 避免敏感信息泄露
