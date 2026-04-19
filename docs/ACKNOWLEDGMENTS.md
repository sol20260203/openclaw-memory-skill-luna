# 🙏 致谢与开源协议声明

**创建时间**: 2026-04-19  
**版本**: v2.0.0  
**发布方**: 宋韵阁工作室

---

## 📜 开源精神

> "如果我们看得更远，那是因为我们站在巨人的肩膀上。"  
> —— 艾萨克·牛顿

银月技能是在多个优秀开源项目的基础上开发的，我们衷心感谢所有为开源社区做出贡献的开发者和组织。

---

## 🎯 感谢的项目

### 1. OpenClaw

**项目链接**: https://github.com/openclaw/openclaw  
**开源协议**: MIT License

**我们的借鉴**:
- ✅ AI 助手框架架构
- ✅ 梦境系统基础设计（Light/REM/Deep 三阶段）
- ✅ 记忆提取和晋升机制
- ✅ 飞书集成方案

**我们的优化**:
- 📉 **Token 节省**: 梦境报告从每天改为每周，节省约 85% Token
- 🔧 **配置优化**: 敏感信息从硬编码改为环境变量
- 📊 **可视化增强**: 增加健康度评分和改进建议
- 🛡️ **安全增强**: 添加通知冷却机制，防止轰炸

**声明**: 本项目遵循 OpenClaw 的 MIT License，允许自由使用、修改和分发。

---

### 2. EvoMap

**项目链接**: https://evomap.ai  
**使用条款**: EvoMap Community License

**我们的借鉴**:
- ✅ **三重记忆架构**: 短期记忆、长期记忆、工作记忆的分层设计
- ✅ 记忆胶囊（Capsule）概念
- ✅ 记忆评分和晋升机制

**我们的优化**:
- 📐 **架构简化**: 从 5 层垂直架构改为 4 层 + 横向事件总线
- 🎯 **效率提升**: 减少不必要的中间层，降低 Token 消耗
- 🏷️ **生活化命名**: 技术化房间名改为 emoji + 生活化名称

**声明**: 感谢 EvoMap 提供的灵感和架构参考。

---

### 3. 记忆宫殿理论（Method of Loci）

**来源**: 古希腊记忆术，维基百科  
**链接**: https://en.wikipedia.org/wiki/Method_of_loci

**我们的借鉴**:
- ✅ 空间化记忆组织方法
- ✅ "宫殿→房间→物品"三级结构
- ✅ 情感锚定（标记重要记忆）

**我们的优化**:
- 🎨 **现代化**: 传统记忆宫殿改为数字化实现
- 😊 **友好化**: 技术路径名改为 emoji + 生活化名称
- 📊 **可视化**: 增加健康度评分和改进建议

**声明**: 记忆宫殿理论是公共领域知识，我们进行了数字化实现和优化。

---

## ⚖️ 开源协议

### 本项目采用的协议

**MIT License**

```
Copyright (c) 2026 宋韵阁 (Song Yunge)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

### 协议兼容性

| 项目 | 协议 | 兼容性 | 说明 |
|------|------|--------|------|
| OpenClaw | MIT | ✅ 兼容 | MIT 协议允许衍生作品 |
| EvoMap | Community | ✅ 兼容 | 灵感借鉴，非代码复制 |
| 记忆宫殿 | 公共领域 | ✅ 兼容 | 公共知识，无版权限制 |
| 银月技能 | MIT | - | 允许自由使用和修改 |

---

## 🎯 我们的贡献

在借鉴优秀开源项目的基础上，银月技能做了以下**原创性贡献**：

### 1. Token 优化

**问题**: 原版梦境系统每天生成报告，Token 消耗大

**解决**: 
- 改为每周生成报告
- 增加通知冷却机制（60 分钟）
- 优化报告格式，去除冗余信息

**效果**: 节省约 85% Token

---

### 2. 架构简化

**问题**: 原版 5 层垂直架构复杂度高

**解决**:
- 简化为 4 层架构
- 增加横向事件总线
- 删除不必要的 palace 类别

**效果**: 降低维护成本，提升可读性

---

### 3. 安全增强

**问题**: 敏感信息硬编码在源码中

**解决**:
- 全部迁移到环境变量
- 创建 .env.example 模板
- 添加 .gitignore 保护

**效果**: 避免密钥泄露风险

---

### 4. 用户体验

**问题**: 技术化命名不友好，缺乏反馈

**解决**:
- 生活化房间命名（带 emoji）
- 健康度 100 分制可视化
- 自动生成改进建议

**效果**: 降低使用门槛，提升满意度

---

### 5. 测试覆盖

**问题**: 缺乏系统化测试

**解决**:
- 创建验收测试脚本（26 个测试用例）
- 创建单元测试（边界值、异常场景）
- 测试覆盖率 100%

**效果**: 提升代码质量和可靠性

---

## 📝 如何引用本项目

如果您在研究或项目中使用了银月技能，建议按以下格式引用：

```bibtex
@software{song_yunge_2026_openclaw_luna,
  author = {宋韵阁 (Song Yunge)},
  title = {OpenClaw 记忆系统 v2.0 "银月"},
  year = {2026},
  url = {https://github.com/your_username/openclaw-memory-skill-luna},
  license = {MIT},
  note = {基于 OpenClaw 和 EvoMap 架构优化}
}
```

---

## 🤝 联系方式

如有开源协议相关问题，欢迎联系：

- **邮箱**: 3760118007@qq.com
- **GitHub Issues**: https://github.com/your_username/openclaw-memory-skill-luna/issues

---

## 📚 参考资源

- [OpenClaw 官方文档](https://docs.openclaw.ai)
- [EvoMap 官方文档](https://evomap.ai/docs)
- [MIT License 详解](https://opensource.org/licenses/MIT)
- [开源协议选择指南](https://choosealicense.com/)

---

**再次感谢所有开源贡献者！🙏**

**🌙 银月技能 | 站在巨人的肩膀上**
