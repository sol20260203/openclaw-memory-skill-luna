#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技能记忆管理器 - Skill Memory Manager
用途：技能记忆层 + 已验证技能存储 + 技能复用推荐

创建时间：2026-04-19
实施人：老三 宋韵阁
版本：v1.0
"""

import os
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

class SkillMemoryManager:
    """
    技能记忆管理器 v1.0
    
    功能：
    1. 技能记忆层（存储已验证的技能/工具/脚本）
    2. 技能标记（已验证/实验中/已废弃）
    3. 技能复用推荐（基于任务相似度匹配）
    """
    
    def __init__(self, workspace_root: str = None):
        self.workspace_root = workspace_root or os.path.expanduser("~/.openclaw/workspace")
        self.skills_dir = Path(self.workspace_root) / "skills"
        self.scripts_dir = Path(self.workspace_root) / "scripts"
        self.skill_memory_file = Path(self.workspace_root) / "memory" / "skill_memory.json"
        
        # 技能状态
        self.skill_status = {
            "verified": "✅ 已验证",
            "experimental": "🧪 实验中",
            "deprecated": "⚠️ 已废弃"
        }
        
        # 技能分类
        self.skill_categories = {
            "memory": "🧠 记忆管理",
            "backup": "💾 备份恢复",
            "monitoring": "📊 监控告警",
            "dream": "🌙 梦境系统",
            "palace": "🏛️ 记忆宫殿",
            "feishu": "📱 飞书集成",
            "tools": "🛠️ 工具脚本"
        }
    
    def load_skill_memory(self) -> Dict:
        """加载技能记忆"""
        if not self.skill_memory_file.exists():
            return {
                "skills": [],
                "last_updated": datetime.now().isoformat(),
                "version": "1.0"
            }
        
        with open(self.skill_memory_file, "r", encoding="utf-8") as f:
            return json.load(f)
    
    def save_skill_memory(self, memory: Dict):
        """保存技能记忆"""
        memory["last_updated"] = datetime.now().isoformat()
        
        with open(self.skill_memory_file, "w", encoding="utf-8") as f:
            json.dump(memory, f, indent=2, ensure_ascii=False)
        
        print(f"✅ 技能记忆已保存：{self.skill_memory_file}")
    
    def register_skill(self, name: str, path: str, 
                      category: str = "tools", 
                      status: str = "experimental",
                      description: str = "",
                      tags: List[str] = None) -> Dict:
        """
        注册技能到记忆
        
        Args:
            skill_name: 技能名称
            skill_path: 技能文件路径
            category: 分类
            status: 状态（verified/experimental/deprecated）
            description: 描述
            tags: 标签列表
        
        Returns:
            注册结果
        """
        memory = self.load_skill_memory()
        
        # 检查是否已存在
        for skill in memory["skills"]:
            if skill["name"] == name:
                return {
                    "success": False,
                    "error": f"技能已存在：{name}",
                    "action": "update"
                }
        
        # 创建技能记录
        skill_record = {
            "name": name,
            "path": str(path),
            "category": category,
            "status": status,
            "description": description,
            "tags": tags or [],
            "usage_count": 0,
            "last_used": None,
            "created_at": datetime.now().isoformat(),
            "verified_at": None,
            "verified_by": None
        }
        
        memory["skills"].append(skill_record)
        self.save_skill_memory(memory)
        
        return {
            "success": True,
            "action": "create",
            "skill": skill_record
        }
    
    def verify_skill(self, skill_name: str, verifier: str = "老三") -> Dict:
        """
        标记技能为已验证
        
        Args:
            skill_name: 技能名称
            verifier: 验证人
        
        Returns:
            验证结果
        """
        memory = self.load_skill_memory()
        
        for skill in memory["skills"]:
            if skill["name"] == skill_name:
                skill["status"] = "verified"
                skill["verified_at"] = datetime.now().isoformat()
                skill["verified_by"] = verifier
                
                self.save_skill_memory(memory)
                
                return {
                    "success": True,
                    "message": f"技能 {skill_name} 已验证",
                    "skill": skill
                }
        
        return {
            "success": False,
            "error": f"技能不存在：{skill_name}"
        }
    
    def recommend_skills(self, task_description: str, top_k: int = 3) -> List[Dict]:
        """
        推荐技能（基于任务描述相似度）
        
        Args:
            task_description: 任务描述
            top_k: 推荐数量
        
        Returns:
            推荐技能列表
        """
        memory = self.load_skill_memory()
        
        # 简单关键词匹配（可以升级为向量相似度）
        task_keywords = set(task_description.lower().split())
        
        scored_skills = []
        for skill in memory["skills"]:
            if skill["status"] == "deprecated":
                continue
            
            # 计算相似度
            score = 0
            
            # 名称匹配
            if skill["name"].lower() in task_description.lower():
                score += 3
            
            # 描述匹配
            if skill["description"] and any(kw in skill["description"].lower() for kw in task_keywords):
                score += 2
            
            # 标签匹配
            for tag in skill.get("tags", []):
                if tag.lower() in task_keywords:
                    score += 1
            
            # 已验证技能加分
            if skill["status"] == "verified":
                score += 2
            
            # 使用次数加分
            score += min(skill.get("usage_count", 0) / 5, 2)
            
            if score > 0:
                scored_skills.append({
                    "skill": skill,
                    "score": score,
                    "reason": self._generate_recommend_reason(skill, score)
                })
        
        # 按分数排序
        scored_skills.sort(key=lambda x: x["score"], reverse=True)
        
        return scored_skills[:top_k]
    
    def _generate_recommend_reason(self, skill: Dict, score: float) -> str:
        """生成推荐理由"""
        reasons = []
        
        if skill["status"] == "verified":
            reasons.append("已验证技能")
        
        if skill.get("usage_count", 0) > 5:
            reasons.append(f"使用{skill['usage_count']}次")
        
        if score >= 5:
            reasons.append("高度匹配")
        elif score >= 3:
            reasons.append("中度匹配")
        
        return ", ".join(reasons) if reasons else "基础匹配"
    
    def use_skill(self, skill_name: str) -> Dict:
        """
        使用技能（增加使用计数）
        
        Args:
            skill_name: 技能名称
        
        Returns:
            使用结果
        """
        memory = self.load_skill_memory()
        
        for skill in memory["skills"]:
            if skill["name"] == skill_name:
                skill["usage_count"] = skill.get("usage_count", 0) + 1
                skill["last_used"] = datetime.now().isoformat()
                
                self.save_skill_memory(memory)
                
                return {
                    "success": True,
                    "message": f"技能 {skill_name} 使用计数 +1",
                    "usage_count": skill["usage_count"]
                }
        
        return {
            "success": False,
            "error": f"技能不存在：{skill_name}"
        }
    
    def list_skills(self, category: str = None, status: str = None) -> List[Dict]:
        """
        列出技能
        
        Args:
            category: 分类过滤
            status: 状态过滤
        
        Returns:
            技能列表
        """
        memory = self.load_skill_memory()
        skills = memory["skills"]
        
        # 过滤
        if category:
            skills = [s for s in skills if s.get("category") == category]
        
        if status:
            skills = [s for s in skills if s.get("status") == status]
        
        return skills
    
    def generate_skill_report(self) -> str:
        """生成技能报告"""
        memory = self.load_skill_memory()
        
        # 统计
        total = len(memory["skills"])
        verified = len([s for s in memory["skills"] if s["status"] == "verified"])
        experimental = len([s for s in memory["skills"] if s["status"] == "experimental"])
        deprecated = len([s for s in memory["skills"] if s["status"] == "deprecated"])
        
        # 按分类统计
        by_category = {}
        for skill in memory["skills"]:
            cat = skill.get("category", "other")
            if cat not in by_category:
                by_category[cat] = 0
            by_category[cat] += 1
        
        # 生成报告
        report = f"""# 🛠️ 技能记忆报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📊 总体统计

- **总技能数**: {total} 个
- **已验证**: {verified} 个 ✅
- **实验中**: {experimental} 个 🧪
- **已废弃**: {deprecated} 个 ⚠️

---

## 📁 分类统计

"""
        
        for cat, count in sorted(by_category.items()):
            cat_name = self.skill_categories.get(cat, cat)
            report += f"- {cat_name}: {count} 个\n"
        
        report += f"""
---

## 🌟 已验证技能

"""
        
        verified_skills = [s for s in memory["skills"] if s["status"] == "verified"]
        for skill in verified_skills[:10]:
            report += f"### {skill['name']}\n"
            report += f"- **分类**: {skill.get('category', 'other')}\n"
            report += f"- **描述**: {skill.get('description', '无')}\n"
            report += f"- **使用次数**: {skill.get('usage_count', 0)}\n"
            report += f"- **验证时间**: {skill.get('verified_at', '未知')}\n\n"
        
        report += f"""
---

## 💡 推荐机制

技能推荐基于：
1. **关键词匹配** - 任务描述与技能名称/描述/标签的匹配度
2. **验证状态** - 已验证技能优先推荐
3. **使用频率** - 高频使用的技能优先
4. **最近使用** - 最近使用过的技能加分

---

*宋家技能记忆 v1.0 | {datetime.now().strftime('%Y-%m-%d')}*
"""
        
        return report


# ============ 测试代码 ============
if __name__ == "__main__":
    print("=" * 50)
    print("🛠️ 技能记忆管理器测试")
    print("=" * 50)
    
    manager = SkillMemoryManager()
    
    # 测试 1：注册技能
    print("\n📝 注册技能:")
    test_skills = [
        {
            "name": "dream_scoring",
            "path": "/root/.openclaw/workspace/scripts/dream_scoring.py",
            "category": "dream",
            "status": "verified",
            "description": "梦境融合评分算法（7 维度 + 半衰期）",
            "tags": ["梦境", "评分", "记忆晋升"]
        },
        {
            "name": "dream_weekly_report",
            "path": "/root/.openclaw/workspace/scripts/dream_weekly_report.py",
            "category": "dream",
            "status": "verified",
            "description": "梦境周报生成与飞书推送",
            "tags": ["梦境", "周报", "飞书"]
        },
        {
            "name": "palace_navigator_v2",
            "path": "/root/.openclaw/workspace/scripts/palace_navigator_v2.py",
            "category": "palace",
            "status": "verified",
            "description": "记忆宫殿导航器（生活化命名 + 健康度）",
            "tags": ["记忆宫殿", "健康度", "导航"]
        },
        {
            "name": "server_health_check",
            "path": "/root/.openclaw/workspace/scripts/server_health_check.py",
            "category": "monitoring",
            "status": "verified",
            "description": "服务器健康检查（Gateway/Syncthing/磁盘/内存/负载）",
            "tags": ["监控", "健康检查", "告警"]
        }
    ]
    
    for skill_data in test_skills:
        result = manager.register_skill(**skill_data)
        if result["success"]:
            print(f"  ✅ {skill_data['name']} - {skill_data['category']}")
        else:
            print(f"  ⚠️ {skill_data['name']} - {result['error']}")
    
    # 测试 2：列出技能
    print("\n📋 技能列表:")
    skills = manager.list_skills()
    for skill in skills:
        status_emoji = manager.skill_status.get(skill["status"], "❓")
        print(f"  {status_emoji} {skill['name']} - 使用{skill.get('usage_count', 0)}次")
    
    # 测试 3：推荐技能
    print("\n💡 技能推荐测试:")
    test_tasks = [
        "梦境评分和记忆晋升",
        "服务器监控和告警",
        "记忆宫殿健康度检查"
    ]
    
    for task in test_tasks:
        print(f"\n  任务：{task}")
        recommendations = manager.recommend_skills(task, top_k=2)
        for rec in recommendations:
            print(f"    - {rec['skill']['name']} (分数：{rec['score']}, 原因：{rec['reason']})")
    
    # 测试 4：生成报告
    print("\n📊 技能报告预览:")
    report = manager.generate_skill_report()
    print(report[:600] + "...")
    
    print("\n" + "=" * 50)
    print("✅ 测试完成！")
    print("=" * 50)
