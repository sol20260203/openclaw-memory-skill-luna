# 📖 银月技能使用教程

本文档详细说明如何使用银月技能的各项功能。

---

## 🎯 快速开始

### 1. 查看记忆宫殿健康度

```bash
cd /path/to/openclaw-memory-skill-luna
python scripts/palace_navigator_v2.py
```

**输出示例**:
```
🏛️ 记忆宫殿健康度报告

📊 总体健康度
✅ 良好 - 总分：75.0/100

📈 核心指标
- 总房间数：6 个
- 使用中房间：4 个
- 总物品数：10 个
```

---

### 2. 测试梦境评分算法

```bash
python scripts/dream_scoring.py
```

**输出示例**:
```
🧪 梦境评分边界值测试

✅ 测试 1: recall_count=0
   频率分数：0.000 (期望：0.0)

✅ 测试 2: last_accessed=365 天前
   最近性分数：0.000 (期望：接近 0.0)
```

---

### 3. 测试技能记忆功能

```bash
python scripts/test_skill_memory.py
```

**输出示例**:
```
🛠️ 技能记忆功能测试

📝 测试 1: 注册重名技能
   首次注册：True
   重复注册：False (期望：False)
```

---

## 🌙 梦境系统使用

### 配置飞书通知

1. **获取 Webhook URL**:
   - 打开飞书群 → 设置 → 群机器人
   - 添加自定义机器人
   - 复制 Webhook URL

2. **配置环境变量**:
   ```bash
   # 编辑 config/.env
   FEISHU_WEBHOOK=https://open.feishu.cn/open-apis/bot/v2/hook/YOUR_WEBHOOK
   FEISHU_SECRET=YOUR_SECRET
   ```

3. **测试发送**:
   ```bash
   python scripts/dream_weekly_report.py
   ```

### 解读梦境周报

**周报内容**:
- 📊 记忆系统概览（文件数、新增数、晋升数）
- 💤 梦境活动（记录数、活跃主题）
- 🏷️ 高频主题 Top 5
- 📝 最近梦境摘要
- 💡 本周洞察建议

**7 维度评分说明**:
| 维度 | 权重 | 说明 |
|------|------|------|
| 频率 | 20% | 被回忆的次数 |
| 相关性 | 25% | 搜索相关性 |
| 多样性 | 15% | 不同查询的数量 |
| 最近性 | 15% | 半衰期 14 天衰减 |
| 巩固度 | 10% | 跨天分布均匀度 |
| 概念性 | 5% | 标签丰富度 |
| 健康度 | 10% | 智库健康度 |

---

## 🏛️ 记忆宫殿使用

### 房间命名规则

**格式**: `Emoji + 分类 · 子分类`

**示例**:
- `💼 工作·汝瓷官网`
- `👨‍👩‍👧‍👦 家庭·老爸`
- `📚 学习·OpenClaw`
- `🏺 项目·汝瓷品牌`
- `🛠️ 技能·记忆管理`

### 健康度评分说明

**100 分制**:
- 房间使用率（40 分）：有物品的房间比例
- 物品活跃度（30 分）：7 天内新增物品比例
- 重要物品比例（30 分）：标记#important 的比例

**等级划分**:
- 🌟 优秀：≥80 分
- ✅ 良好：≥60 分
- ⚠️ 一般：≥40 分
- 🔴 待改进：<40 分

### 改进建议示例

**如果分数低**:
```
⚠️ 有 2 个空房间，考虑添加记忆或合并房间
⚠️ 近期物品较少，建议增加日常记忆记录
⚠️ 重要物品比例偏低，建议标记关键记忆
```

---

## 🛠️ 技能记忆使用

### 注册技能

```python
from scripts.skill_memory import SkillMemoryManager

manager = SkillMemoryManager()

# 注册技能
manager.register_skill(
    name="dream_scoring",
    path="/path/to/dream_scoring.py",
    category="dream",
    status="verified",
    description="梦境评分算法",
    tags=["梦境", "评分"]
)
```

### 推荐技能

```python
# 根据任务描述推荐技能
recommendations = manager.recommend_skills("梦境相关任务", top_k=3)

for rec in recommendations:
    print(f"推荐：{rec['skill']['name']}")
    print(f"分数：{rec['score']}")
    print(f"原因：{rec['reason']}")
```

### 技能分类

| 分类 | 说明 |
|------|------|
| 🧠 记忆管理 | 记忆提取、晋升等 |
| 💾 备份恢复 | GitHub 备份、邮箱备份等 |
| 📊 监控告警 | 健康检查、通知等 |
| 🌙 梦境系统 | 梦境评分、周报等 |
| 🏛️ 记忆宫殿 | 宫殿导航、健康度等 |
| 📱 飞书集成 | 飞书通知、机器人等 |
| 🛠️ 工具脚本 | 辅助工具等 |

---

## 🔒 监控备份使用

### 配置 Crontab

```bash
crontab -e
```

**添加任务**:
```bash
# 健康检查（每 30 分钟）
*/30 * * * * cd /path/to/luna && python scripts/server_health_check.py >> logs/health.log 2>&1

# GitHub 备份（每天 3:00）
0 3 * * * cd /path/to/luna && python scripts/auto_backup_github.py >> logs/github.log 2>&1

# QQ 邮箱备份（每天 6:00）
0 6 * * * cd /path/to/luna && python scripts/backup_to_email.py >> logs/email.log 2>&1

# 梦境周报（每周日 9:00）
0 9 * * 0 cd /path/to/luna && python scripts/dream_weekly_report.py >> logs/dream.log 2>&1
```

### 通知冷却机制

**配置**:
```bash
# config/.env
NOTIFICATION_COOLDOWN_MINUTES=60  # 60 分钟内不重复发送
NOTIFICATION_ENABLED=true          # 启用通知
```

**效果**:
- 同类异常 60 分钟内不重复发送
- 避免通知轰炸
- 严重异常仍会立即通知

---

## ❓ 常见问题

### 飞书通知发送失败

**检查**:
1. Webhook URL 是否正确
2. 签名密钥是否正确
3. 网络连接是否正常

**解决**:
```bash
# 测试 Webhook
curl -X POST "YOUR_WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"msg_type":"text","content":{"text":"test"}}'
```

### 邮件备份发送失败

**检查**:
1. SMTP 授权码是否正确（不是 QQ 密码）
2. 端口 465 是否开放
3. 邮箱是否开启 SMTP 服务

**解决**:
- 登录 QQ 邮箱 → 设置 → 账户 → 开启 SMTP 服务 → 重新生成授权码

### GitHub push 失败

**检查**:
1. GitHub token 是否有效
2. 仓库是否存在
3. 是否有写入权限

**解决**:
```bash
# 测试 Git 连接
git ls-remote https://github.com/YOUR_USERNAME/YOUR_REPO.git
```

### 健康检查报错

**检查**:
1. 服务是否运行（Gateway/Syncthing）
2. 磁盘空间是否充足
3. 内存是否充足

**解决**:
```bash
# 检查服务状态
systemctl status openclaw-gateway.service
systemctl status syncthing@root.service

# 检查磁盘空间
df -h

# 检查内存
free -h
```

---

## 📚 进阶使用

### 自定义梦境评分权重

编辑 `config/config.yaml`:
```yaml
dream:
  scoring:
    weights:
      frequency: 0.20
      relevance: 0.25
      diversity: 0.15
      recency: 0.15
      consolidation: 0.10
      conceptual: 0.05
      health_score: 0.10
```

### 自定义记忆宫殿房间

编辑 `config/config.yaml`:
```yaml
palace:
  rooms:
    - name: "💼 工作·汝瓷官网"
      path: "work/rc_website"
    - name: "👨‍👩‍👧‍👦 家庭·老爸"
      path: "family/father"
```

### 自定义通知冷却时间

编辑 `config/.env`:
```bash
NOTIFICATION_COOLDOWN_MINUTES=30  # 改为 30 分钟
```

---

## 🎯 最佳实践

1. **定期查看健康度报告** - 每周一次，了解记忆系统状态
2. **及时清理空房间** - 保持宫殿整洁
3. **标记重要记忆** - 使用#important 标签
4. **合理配置通知** - 避免轰炸但不错过重要告警
5. **定期备份** - 确保数据安全

---

**🌙 银月技能 | 让 AI 更懂你**
