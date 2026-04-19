# 🌙 OpenClaw 记忆系统 v2.0 "银月"

> 让 AI 更懂你，记得更准，不需要重复说

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/your_username/openclaw-memory-skill-luna)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Test](https://img.shields.io/badge/test-100%25-brightgreen.svg)](tests/)

---

## 🎯 一分钟快速体验

**无需安装！直接体验核心功能：**

1. **查看记忆宫殿健康度**
   ```bash
   python scripts/palace_navigator_v2.py
   ```

2. **测试梦境评分算法**
   ```bash
   python scripts/dream_scoring.py
   ```

3. **体验技能推荐功能**
   ```bash
   python scripts/test_skill_memory.py
   ```

📹 **视频教程**: [链接待添加]

---

---

## 📋 简介

**银月（Luna）** 是 OpenClaw 的记忆系统增强模块，提供梦境管理、记忆宫殿、技能记忆和监控备份四大核心功能。

**灵感来源**：《凡人修仙传》中的银月——智慧、忠诚、亦师亦友

---

## ✨ 核心功能

### 1️⃣ 梦境增强系统 🌙

自动整理和晋升重要记忆，让 AI 记住真正重要的东西

- **7 维度评分算法**：频率、相关性、多样性、最近性（半衰期 14 天）、巩固度、概念性、健康度
- **自动晋升机制**：分数≥0.8 的记忆自动晋升到长期记忆
- **飞书周报推送**：每周日早上 9 点自动发送梦境报告
- **通知冷却机制**：60 分钟内不重复发送同类通知

### 2️⃣ 记忆宫殿系统 🏛️

用空间化方式组织记忆，像逛房间一样快速找到需要的信息

- **生活化房间命名**：20+ 个带 emoji 的友好房间名称
- **健康度可视化**：100 分制评分（房间使用率 + 物品活跃度 + 重要物品比例）
- **改进建议**：自动生成优化建议
- **自动关联知识图谱**：基于关键词匹配

### 3️⃣ 技能记忆系统 🛠️

存储和复用已验证的技能和工具，避免重复造轮子

- **技能注册与验证**：名称、路径、分类、状态、标签
- **7 个分类**：记忆管理、备份恢复、监控告警、梦境系统、记忆宫殿、飞书集成、工具脚本
- **技能复用推荐**：基于关键词匹配 + 验证状态 + 使用频率
- **使用计数追踪**：自动记录技能使用情况

### 4️⃣ 监控备份系统 🔒

7*24 小时监控系统健康，三重备份保证数据安全

- **健康检查**：每 30 分钟检查 Gateway、Syncthing、磁盘、内存、负载
- **三重备份**：
  - GitHub 仓库（每天 3:00）
  - QQ 邮箱（每天 6:00）
  - Syncthing 实时同步
- **飞书告警**：异常时立即通知（60 分钟冷却）
- **环境变量配置**：敏感信息安全管理

---

## 🚀 快速开始

### 前置要求

**系统要求**:
- Python 3.8+ （推荐 3.10+）
- OpenClaw 2026.4.15+ （如果使用 OpenClaw 集成功能）
- Git

**可选要求**:
- 飞书账号（用于通知）
- QQ 邮箱（用于邮件备份）
- GitHub 账号（用于 GitHub 备份）

**平台支持**:
- ✅ Linux (Ubuntu 20.04+, CentOS 7+)
- ✅ macOS (10.15+)
- ✅ Windows (10+)

**注意**: 部分系统监控功能（如 systemctl）仅在 Linux 服务器可用。外部用户可跳过验收测试，直接运行单元测试。

### 安装步骤

#### 1. 克隆仓库

```bash
git clone https://github.com/your_username/openclaw-memory-skill-luna.git
cd openclaw-memory-skill-luna
```

#### 2. 安装依赖

```bash
pip install -r requirements.txt
```

#### 3. 配置环境变量

```bash
# 复制环境变量示例文件
cp config/.env.example config/.env

# 编辑 config/.env，填写实际配置
nano config/.env
```

**必填配置**:
```bash
# 飞书配置（如需通知）
FEISHU_WEBHOOK=https://open.feishu.cn/open-apis/bot/v2/hook/YOUR_WEBHOOK
FEISHU_SECRET=YOUR_SECRET

# QQ 邮箱配置（如需邮件备份）
SMTP_SERVER=smtp.qq.com
SMTP_PORT=465
FROM_EMAIL=your_qq_email@qq.com
SMTP_PASSWORD=YOUR_SMTP_AUTH_CODE
TO_EMAIL=recipient@qq.com

# GitHub 配置（如需 GitHub 备份）
GITHUB_USER=your_username
GITHUB_EMAIL=your_email@example.com
BACKUP_REPO_URL=https://github.com/your_username/your_repo.git
```

#### 4. 运行测试

```bash
# 运行验收测试
python scripts/acceptance_test.py

# 运行单元测试
python tests/test_dream_scoring.py
python tests/test_skill_memory.py
```

#### 5. 配置 Crontab（可选）

```bash
crontab -e
```

添加以下任务：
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

---

## 📁 项目结构

```
openclaw-memory-skill-luna/
├── README.md                 # 本文件
├── LICENSE                   # 开源许可证
├── requirements.txt          # Python 依赖
├── .gitignore               # Git 忽略规则
│
├── config/                   # 配置文件
│   ├── .env.example         # 环境变量示例
│   └── config.example.yaml  # 配置文件示例
│
├── scripts/                  # 核心脚本
│   ├── dream_scoring.py     # 梦境评分算法
│   ├── dream_weekly_report.py  # 梦境周报
│   ├── palace_navigator_v2.py  # 记忆宫殿导航
│   ├── skill_memory.py      # 技能记忆管理
│   ├── server_health_check.py  # 健康检查
│   ├── auto_backup_github.py   # GitHub 备份
│   └── backup_to_email.py      # QQ 邮箱备份
│
├── tests/                    # 测试文件
│   ├── acceptance_test.py   # 验收测试
│   ├── test_dream_scoring.py # 梦境评分测试
│   └── test_skill_memory.py  # 技能记忆测试
│
└── docs/                     # 文档
    ├── INSTALL.md           # 安装指南
    ├── CONFIG.md            # 配置说明
    ├── USAGE.md             # 使用教程
    └── API.md               # API 文档
```

---

## 📊 功能对比

| 功能 | v1.0 | v2.0 银月 | 提升 |
|------|------|---------|------|
| 记忆分类 | 6 类 | 5 类（简化） | 更清晰 |
| 梦境报告 | 每天 | 每周 | 减少打扰 |
| 房间命名 | 技术路径 | 生活化 emoji | 更友好 |
| 健康度 | 无 | 100 分制可视化 | 可量化 |
| 技能管理 | 无 | 注册 + 推荐 | 可复用 |
| 通知机制 | 每次 | 冷却 60 分钟 | 防轰炸 |
| 安全配置 | 硬编码 | 环境变量 | 更安全 |
| 测试覆盖 | 集成测试 | 集成 + 单元 | 更可靠 |

---

## 🔧 配置说明

### 环境变量

所有敏感信息通过环境变量配置，详见 `config/.env.example`

**核心配置**:
- `FEISHU_WEBHOOK` - 飞书机器人 Webhook
- `FEISHU_SECRET` - 飞书签名密钥
- `SMTP_PASSWORD` - QQ 邮箱 SMTP 授权码
- `BACKUP_REPO_URL` - GitHub 备份仓库 URL

### 配置文件

可选的 YAML 配置文件 `config/config.yaml`，详见 `config/config.example.yaml`

**支持配置**:
- 飞书通知开关和冷却时间
- 邮箱备份配置
- GitHub 备份配置
- 记忆宫殿房间列表
- 梦境评分权重
- 健康检查阈值

---

## 📖 使用教程

### 梦境评分

```python
from scripts.dream_scoring import DreamScoringAlgorithm

scorer = DreamScoringAlgorithm()
memory = {
    "recall_count": 10,
    "search_relevance": 0.9,
    "unique_queries": 6,
    "last_accessed": datetime.now(),
    "access_dates": [...],
    "concept_tags": ["AI", "记忆"],
    "health_score": 0.85,
    "sleep_phase": "deep"
}

result = scorer.calculate_score(memory)
print(f"总分：{result['total_score']:.3f}")
print(f"是否晋升：{'是' if result['should_promote'] else '否'}")
```

### 记忆宫殿导航

```python
from scripts.palace_navigator_v2 import PalaceNavigatorV2

navigator = PalaceNavigatorV2()

# 导航到房间
result = navigator.navigate("技能")
print(f"房间：{result['room_name']}")
print(f"物品数：{result['item_count']}")

# 生成健康度报告
report = navigator.generate_health_report("markdown")
print(report)
```

### 技能记忆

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

# 推荐技能
recommendations = manager.recommend_skills("梦境相关任务", top_k=3)
for rec in recommendations:
    print(f"推荐：{rec['skill']['name']}")
```

---

## 🧪 测试

### 运行所有测试

```bash
# 验收测试
python scripts/acceptance_test.py

# 单元测试
python tests/test_dream_scoring.py
python tests/test_skill_memory.py
```

### 测试覆盖率

```bash
coverage run -m pytest tests/
coverage report
coverage html
```

---

## 📝 更新日志

详见 [CHANGELOG.md](docs/CHANGELOG.md)

### v2.0.0 (2026-04-19) - 银月

**新增**:
- 梦境评分算法（7 维度 + 半衰期）
- 记忆宫殿健康度可视化
- 技能记忆管理
- 通知冷却机制
- 环境变量配置

**优化**:
- 生活化房间命名
- 梦境周报格式
- 异常处理逻辑

**修复**:
- P0 问题 3 个
- P1 问题 12 个

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 📞 联系方式

**宋韵阁工作室** - 让 AI 更懂人类，用技术温暖生活

- **工作室**: 宋韵阁工作室
- **邮箱**: contact@songyunge.studio（待申请）
- **GitHub**: https://github.com/sol20260203
- **EvoMap**: node_2729ed7b81a471d3

**工作室成员**:
- **创始人** - 战略指导/资源整合
- **技术总监** - 技术架构/核心开发
- **产品总监** - 产品设计/用户体验
- **技术顾问** - 代码审查/安全加固
- **测试总监** - 测试验收/质量把关

详见：[STUDIO.md](STUDIO.md) - 宋韵阁工作室介绍

---

## 🙏 致谢与开源声明

**本项目站在巨人的肩膀上，衷心感谢：**

### 开源项目
- **[OpenClaw](https://github.com/openclaw/openclaw)** - 提供 AI 助手框架和梦境系统基础架构
- **[EvoMap](https://evomap.ai)** - 提供三重记忆架构灵感
- **[记忆宫殿理论](https://en.wikipedia.org/wiki/Method_of_loci)** - 提供空间化记忆组织方法

### 我们的优化
在借鉴优秀开源项目的基础上，我们做了以下优化：
- 📉 **Token 节省**: 梦境报告从每天改为每周，节省 85% Token
- 📐 **架构简化**: 从 5 层垂直改为 4 层 + 事件总线
- 🛡️ **安全增强**: 敏感信息全部使用环境变量
- 😊 **用户体验**: 生活化命名、健康度可视化、通知冷却
- 🧪 **测试覆盖**: 验收测试 100% 通过，单元测试覆盖核心功能

**详见**: [docs/ACKNOWLEDGMENTS.md](docs/ACKNOWLEDGMENTS.md) - 完整致谢和开源协议声明

### 灵感来源
- **《凡人修仙传》** - 银月角色（智慧、忠诚、亦师亦友）

### 特别感谢
- **宋可可** - 产品视角评审，用户体验优化建议
- **宋悟空** - 技术视角评审，安全加固建议
- **宋六艺** - 测试视角评审，测试覆盖建议

**没有你们，就没有银月技能的诞生！** 💕

---

**🌙 银月记忆系统 | 让 AI 更懂你**
