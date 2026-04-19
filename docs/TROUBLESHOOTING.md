# 🔧 故障排查指南

本文档列出银月技能常见问题及解决方案。

---

## 📦 安装问题

### 问题 1: pip install 失败

**错误信息**:
```
ERROR: Could not find a version that satisfies the requirement requests
```

**原因**: pip 版本过旧或网络问题

**解决**:
```bash
# 升级 pip
python -m pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

---

### 问题 2: python-dotenv 安装失败

**错误信息**:
```
ERROR: Could not find a version that satisfies the requirement python-dotenv
```

**原因**: Python 版本过旧

**解决**:
```bash
# 检查 Python 版本（需要 3.8+）
python --version

# 如果版本过低，升级 Python
# Windows: 下载安装 Python 3.8+
# Linux: sudo apt-get install python3.8
```

---

## 🔐 配置问题

### 问题 3: 飞书通知发送失败

**错误信息**:
```
❌ 飞书 API 返回错误：{'code': 19021, 'msg': 'sign match fail'}
```

**原因**: 签名密钥错误或时间戳过期

**解决**:
1. 检查 `FEISHU_SECRET` 是否正确
2. 检查系统时间是否准确
3. 重新生成飞书机器人密钥

**验证**:
```bash
# 测试 Webhook
curl -X POST "YOUR_WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  -d '{"msg_type":"text","content":{"text":"test"}}'
```

---

### 问题 4: 邮件备份发送失败

**错误信息**:
```
smtplib.SMTPAuthenticationError: (535, 'Login Fail')
```

**原因**: SMTP 授权码错误

**解决**:
1. 登录 QQ 邮箱
2. 设置 → 账户 → 开启 SMTP 服务
3. 重新生成授权码
4. 更新 `config/.env` 中的 `SMTP_PASSWORD`

**注意**: SMTP 授权码不是 QQ 密码！

---

### 问题 5: GitHub push 失败

**错误信息**:
```
remote: Support for password authentication was removed on August 13, 2021.
```

**原因**: GitHub 已移除密码认证，需使用 Personal Access Token

**解决**:
1. GitHub → Settings → Developer settings → Personal access tokens
2. 生成新的 token（勾选 repo 权限）
3. 使用 token 代替密码：
   ```bash
   git clone https://YOUR_TOKEN@github.com/YOUR_USERNAME/YOUR_REPO.git
   ```

---

## 🧪 测试问题

### 问题 6: 验收测试失败 - Phase 1

**错误信息**:
```
❌ FAIL [Phase 1] 记忆提取器 v2.0: 文件不存在
```

**原因**: 发布版不包含 `memory_extractor.py` 和 `event_bus.py`

**解决**:
- **外部用户**: 跳过验收测试，直接运行单元测试
  ```bash
  python tests/test_dream_scoring.py
  python tests/test_skill_memory.py
  ```
- **生产环境**: 确保这两个文件在 scripts/目录中

---

### 问题 7: 单元测试失败 - pytest 未找到

**错误信息**:
```
ModuleNotFoundError: No module named 'pytest'
```

**原因**: pytest 未安装

**解决**:
```bash
pip install pytest coverage
```

---

### 问题 8: 测试覆盖率报告无法生成

**错误信息**:
```
No module named 'coverage'
```

**原因**: coverage 未安装

**解决**:
```bash
pip install coverage
coverage run -m pytest tests/
coverage report
```

---

## 🏛️ 记忆宫殿问题

### 问题 9: 健康度报告为 0 分

**错误信息**:
```
🔴 待改进 - 总分：0.0/100
```

**原因**: 宫殿为空或所有房间都是空的

**解决**:
1. 添加记忆到房间
2. 或删除空房间

**检查**:
```bash
python scripts/palace_navigator_v2.py
```

---

### 问题 10: 房间导航失败

**错误信息**:
```
❌ 房间不存在：xxx
```

**原因**: 房间路径错误或房间未创建

**解决**:
1. 检查房间路径是否正确
2. 查看可用房间列表：
   ```python
   navigator = PalaceNavigatorV2()
   rooms = navigator.list_all_rooms()
   for room in rooms:
       print(f"{room['path']} - {room['friendly_name']}")
   ```

---

## 🌙 梦境系统问题

### 问题 11: 梦境周报发送失败

**错误信息**:
```
⚠️ 飞书 Webhook 未配置，跳过通知
```

**原因**: `FEISHU_WEBHOOK` 未配置

**解决**:
1. 编辑 `config/.env`
2. 填写 `FEISHU_WEBHOOK` 和 `FEISHU_SECRET`
3. 重新运行：
   ```bash
   python scripts/dream_weekly_report.py
   ```

---

### 问题 12: 梦境评分为 NaN

**错误信息**:
```
总分：nan
```

**原因**: 除零错误或数据缺失

**解决**:
1. 检查记忆数据是否完整
2. 确保 `total_items > 0`
3. 添加边界条件检查

---

## 🔒 监控备份问题

### 问题 13: 健康检查脚本报错

**错误信息**:
```
systemctl: command not found
```

**原因**: 在非 Linux 系统运行（Windows/Mac无systemctl）

**解决**:
- **外部用户**: 跳过系统服务检查，只运行单元测试
- **服务器用户**: 确保在 Linux 系统运行

---

### 问题 14: Crontab 任务不执行

**错误信息**: 无（静默失败）

**原因**: crontab 未正确配置

**解决**:
```bash
# 检查 crontab 是否配置
crontab -l

# 检查 cron 服务
systemctl status cron

# 查看 cron 日志
grep CRON /var/log/syslog | tail -20
```

---

### 问题 15: 备份文件过大

**错误信息**:
```
⚠️ 附件过大 (52.3MB > 25MB)，跳过发送
```

**原因**: 备份文件超过邮件附件限制

**解决**:
1. 清理旧备份文件
2. 增加 `MAX_ATTACHMENT_MB` 限制（不推荐）
3. 使用 GitHub 备份代替邮箱备份

---

## 🐛 其他问题

### 问题 16: 代码中文化问题

**错误信息**:
```
UnicodeDecodeError: 'utf-8' codec can't decode byte
```

**原因**: 文件编码不是 UTF-8

**解决**:
```bash
# 检查文件编码
file -i scripts/*.py

# 转换为 UTF-8
iconv -f gbk -t utf-8 input.py -o output.py
```

---

### 问题 17: 路径问题（Windows）

**错误信息**:
```
FileNotFoundError: [Errno 2] No such file or directory: '/root/.openclaw/workspace'
```

**原因**: Windows 路径格式不同

**解决**:
1. 使用相对路径
2. 或修改 `WORKSPACE_DIR` 为实际路径：
   ```python
   WORKSPACE_DIR = "C:/Users/YOUR_NAME/openclaw/workspace"
   ```

---

## 📞 获取帮助

如果以上方法都无法解决问题：

1. **查看日志**:
   ```bash
   tail -100 logs/luna.log
   ```

2. **提交 Issue**:
   - GitHub Issues: https://github.com/YOUR_USERNAME/openclaw-memory-skill-luna/issues
   - 提供：错误信息、系统环境、复现步骤

3. **联系方式**:
   - 邮箱：3760118007@qq.com
   - 飞书：@宋韵阁

---

## 📚 参考资源

- [Python 官方文档](https://docs.python.org/3/)
- [OpenClaw 文档](https://docs.openclaw.ai)
- [飞书机器人 API](https://open.feishu.cn/document/ukTMukTMukTM/ucTM5YjL3ETO24yNxkjN)
- [GitHub 认证指南](https://docs.github.com/en/authentication)

---

**🌙 银月技能 | 让 AI 更懂你**
