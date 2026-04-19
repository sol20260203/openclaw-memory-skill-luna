# 📦 银月技能安装指南

本文档详细说明如何安装 OpenClaw 记忆系统 v2.0 "银月"。

---

## 前置要求

- Python 3.8+
- OpenClaw 2026.4.15+
- Git
- pip（Python 包管理器）

---

## 安装步骤

### 1. 克隆仓库

```bash
git clone https://github.com/your_username/openclaw-memory-skill-luna.git
cd openclaw-memory-skill-luna
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp config/.env.example config/.env
nano config/.env
```

### 4. 运行测试

```bash
python scripts/acceptance_test.py
```

### 5. 配置 Crontab（可选）

```bash
crontab -e
```

---

## 验证安装

```bash
python tests/test_dream_scoring.py
python tests/test_skill_memory.py
```

---

## 故障排查

详见 [docs/TROUBLESHOOTING.md](TROUBLESHOOTING.md)
