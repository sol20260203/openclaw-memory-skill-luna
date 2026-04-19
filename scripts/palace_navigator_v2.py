#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
记忆宫殿导航器 v2.0 - Palace Navigator 2.0
用途：生活化房间命名 + 自动关联知识图谱 + 健康度可视化

创建时间：2026-04-19
实施人：老三 宋韵阁
版本：v2.0（生活化命名 + 健康度）
"""

import os
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

class PalaceNavigatorV2:
    """
    记忆宫殿导航器 v2.0
    
    新增功能：
    1. 生活化房间命名（更贴近日常语言）
    2. 自动关联知识图谱（基于关键词匹配）
    3. 健康度可视化（JSON 格式报告）
    """
    
    def __init__(self, workspace_root: str = None):
        self.workspace_root = workspace_root or os.path.expanduser("~/.openclaw/workspace")
        self.palace_dir = Path(self.workspace_root) / "memory" / "palace"
        self.knowledge_graph_dir = Path(self.workspace_root) / "knowledge_graph"
        
        # 生活化房间命名映射（v2.0 新增）
        self.room_name_mapping = {
            # 工作相关
            "工作/官网 v3.1": "💼 工作·汝瓷官网",
            "工作/工作流优化": "💼 工作·效率提升",
            "工作/技能开发": "💼 工作·新技能",
            "工作/项目": "💼 工作·进行中项目",
            
            # 家庭相关
            "家庭/老爸": "👨‍👩‍👧‍👦 家庭·老爸",
            "家庭/老妈": "👨‍👩‍👧‍👦 家庭·老妈",
            "家庭/大姐": "👨‍👩‍👧‍👦 家庭·美仪",
            "家庭/二哥": "👨‍👩‍👧‍👦 家庭·金虎",
            "家庭/AI 兄妹": "👨‍👩‍👧‍👦 家庭·AI 兄妹",
            
            # 学习相关
            "学习/OpenClaw": "📚 学习·OpenClaw",
            "学习/Hermes": "📚 学习·Hermes",
            "学习/CC 源码": "📚 学习·Claude Code",
            "学习/AI 技术": "📚 学习·AI 前沿",
            
            # 项目相关
            "项目/数字桃花岛": "🏝️ 项目·数字桃花岛",
            "项目/汝瓷官网": "🏺 项目·汝瓷品牌",
            "项目/智库建设": "🧠 项目·宋家智库",
            
            # 技能相关
            "技能/planning-with-files": "🛠️ 技能·规划管理",
            "技能/brainstorm": "🛠️ 技能·头脑风暴",
            "技能/tool-cache": "🛠️ 技能·工具缓存",
            "技能/记忆系统": "🛠️ 技能·记忆管理",
        }
        
        # 健康度指标
        self.health_metrics = {
            "total_rooms": 0,
            "total_items": 0,
            "rooms_with_items": 0,
            "empty_rooms": 0,
            "important_items": 0,
            "recent_items": 0,  # 7 天内
            "oldest_item_date": None,
            "newest_item_date": None,
        }
    
    def get_friendly_room_name(self, room_path: str) -> str:
        """获取生活化的房间名称"""
        # 查找映射
        if room_path in self.room_name_mapping:
            return self.room_name_mapping[room_path]
        
        # 如果没有映射，生成友好名称
        parts = room_path.split("/")
        if len(parts) == 1:
            return f"📁 {parts[0]}"
        else:
            emoji_map = {
                "工作": "💼",
                "家庭": "👨‍👩‍👧‍👦",
                "学习": "📚",
                "项目": "🏺",
                "技能": "🛠️",
            }
            emoji = emoji_map.get(parts[0], "📁")
            return f"{emoji} {'·'.join(parts)}"
    
    def navigate(self, room_path: str) -> Dict:
        """
        导航到指定房间
        
        Args:
            room_path: 房间路径（如 "工作/官网 v3.1"）
        
        Returns:
            房间信息字典
        """
        room_dir = self.palace_dir / room_path
        
        if not room_dir.exists():
            return {
                "success": False,
                "error": f"房间不存在：{room_path}",
                "room_name": self.get_friendly_room_name(room_path)
            }
        
        # 列出房间内的物品
        items = []
        for item_file in room_dir.glob("item_*.md"):
            with open(item_file, "r", encoding="utf-8") as f:
                content = f.read()
                # 提取标签
                tags = []
                for line in content.split("\n"):
                    if line.startswith("#"):
                        tags.extend(line.strip().split()[1:])
                
                items.append({
                    "file": item_file.name,
                    "content": content[:200],  # 前 200 字符
                    "tags": tags,
                    "created_at": datetime.fromtimestamp(item_file.stat().st_ctime).isoformat()
                })
        
        return {
            "success": True,
            "room_path": room_path,
            "room_name": self.get_friendly_room_name(room_path),
            "items": items,
            "item_count": len(items)
        }
    
    def list_all_rooms(self) -> List[Dict]:
        """列出所有房间"""
        rooms = []
        
        for room_dir in self.palace_dir.iterdir():
            if room_dir.is_dir() and not room_dir.name.startswith("."):
                # 统计物品数量
                item_count = len(list(room_dir.glob("item_*.md")))
                
                rooms.append({
                    "path": room_dir.name,
                    "friendly_name": self.get_friendly_room_name(room_dir.name),
                    "item_count": item_count,
                    "is_empty": item_count == 0
                })
        
        # 按物品数量排序
        rooms.sort(key=lambda x: x["item_count"], reverse=True)
        
        return rooms
    
    def calculate_health_score(self) -> Dict:
        """
        计算宫殿健康度分数
        
        Returns:
            健康度报告字典
        """
        rooms = self.list_all_rooms()
        
        # 基础统计
        total_rooms = len(rooms)
        rooms_with_items = len([r for r in rooms if r["item_count"] > 0])
        empty_rooms = total_rooms - rooms_with_items
        total_items = sum(r["item_count"] for r in rooms)
        
        # 统计重要物品和最近物品
        important_items = 0
        recent_items = 0
        item_dates = []
        
        for room in rooms:
            room_dir = self.palace_dir / room["path"]
            for item_file in room_dir.glob("item_*.md"):
                try:
                    # 检查标签
                    with open(item_file, "r", encoding="utf-8") as f:
                        content = f.read()
                        if "#important" in content or "#milestone" in content:
                            important_items += 1
                    
                    # 检查日期
                    created_at = datetime.fromtimestamp(item_file.stat().st_ctime)
                    item_dates.append(created_at)
                    
                    # 7 天内
                    if (datetime.now() - created_at).days <= 7:
                        recent_items += 1
                except (OSError, UnicodeDecodeError):
                    # 忽略损坏或无权限的文件，继续统计
                    pass
        
        # 计算健康度分数（0-100）
        # 1. 房间使用率（40 分）
        usage_score = (rooms_with_items / total_rooms * 40) if total_rooms > 0 else 0
        
        # 2. 物品活跃度（30 分）
        activity_score = (recent_items / total_items * 30) if total_items > 0 else 0
        
        # 3. 重要物品比例（30 分）
        importance_score = (important_items / total_items * 30) if total_items > 0 else 0
        
        total_score = usage_score + activity_score + importance_score
        
        # 健康度等级
        if total_score >= 80:
            level = "优秀"
            emoji = "🌟"
        elif total_score >= 60:
            level = "良好"
            emoji = "✅"
        elif total_score >= 40:
            level = "一般"
            emoji = "⚠️"
        else:
            level = "待改进"
            emoji = "🔴"
        
        return {
            "total_score": round(total_score, 2),
            "level": level,
            "emoji": emoji,
            "breakdown": {
                "usage_score": round(usage_score, 2),
                "activity_score": round(activity_score, 2),
                "importance_score": round(importance_score, 2)
            },
            "metrics": {
                "total_rooms": total_rooms,
                "rooms_with_items": rooms_with_items,
                "empty_rooms": empty_rooms,
                "total_items": total_items,
                "important_items": important_items,
                "recent_items": recent_items,
                "oldest_item": min(item_dates).isoformat() if item_dates else None,
                "newest_item": max(item_dates).isoformat() if item_dates else None
            }
        }
    
    def generate_health_report(self, output_format: str = "json") -> str:
        """
        生成健康度可视化报告
        
        Args:
            output_format: 输出格式（json/markdown）
        
        Returns:
            格式化的报告字符串
        """
        health = self.calculate_health_score()
        rooms = self.list_all_rooms()
        
        if output_format == "json":
            return json.dumps({
                "health": health,
                "rooms": rooms,
                "generated_at": datetime.now().isoformat()
            }, indent=2, ensure_ascii=False)
        
        elif output_format == "markdown":
            report = f"""# 🏛️ 记忆宫殿健康度报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## 📊 总体健康度

{health['emoji']} **{health['level']}** - 总分：**{health['total_score']}/100**

### 评分细项
| 指标 | 分数 | 说明 |
|------|------|------|
| 房间使用率 | {health['breakdown']['usage_score']}/40 | {health['metrics']['rooms_with_items']}/{health['metrics']['total_rooms']} 房间有物品 |
| 物品活跃度 | {health['breakdown']['activity_score']}/30 | {health['metrics']['recent_items']} 个近期物品 |
| 重要物品比例 | {health['breakdown']['importance_score']}/30 | {health['metrics']['important_items']} 个重要物品 |

---

## 📈 核心指标

- **总房间数**: {health['metrics']['total_rooms']} 个
- **使用中房间**: {health['metrics']['rooms_with_items']} 个
- **空房间**: {health['metrics']['empty_rooms']} 个
- **总物品数**: {health['metrics']['total_items']} 个
- **重要物品**: {health['metrics']['important_items']} 个
- **近期物品**（7 天内）: {health['metrics']['recent_items']} 个
- **最早物品**: {health['metrics']['oldest_item']}
- **最新物品**: {health['metrics']['newest_item']}

---

## 🏠 房间列表

| 房间名称 | 物品数 | 状态 |
|---------|--------|------|
"""
            
            for room in rooms:
                status = "✅" if room["item_count"] > 0 else "⚠️ 空"
                report += f"| {room['friendly_name']} | {room['item_count']} | {status} |\n"
            
            report += f"""
---

## 💡 建议

"""
            
            if health['metrics']['empty_rooms'] > 0:
                report += f"- ⚠️ 有 {health['metrics']['empty_rooms']} 个空房间，考虑添加记忆或合并房间\n"
            
            if health['metrics']['recent_items'] < health['metrics']['total_items'] * 0.3:
                report += "- ⚠️ 近期物品较少，建议增加日常记忆记录\n"
            
            if health['metrics']['important_items'] < health['metrics']['total_items'] * 0.1:
                report += "- ⚠️ 重要物品比例偏低，建议标记关键记忆\n"
            
            if health['total_score'] >= 80:
                report += "- ✅ 宫殿健康状况优秀！继续保持！\n"
            
            report += f"""
---

*宋家记忆宫殿 v2.0 | {datetime.now().strftime('%Y-%m-%d')}*
"""
            
            return report
        
        return ""
    
    def link_to_knowledge_graph(self, item_content: str) -> List[str]:
        """
        自动关联知识图谱（基于关键词匹配）
        
        Args:
            item_content: 物品内容
        
        Returns:
            关联的知识图谱节点列表
        """
        if not self.knowledge_graph_dir.exists():
            return []
        
        # 提取关键词（简单实现）
        keywords = []
        for line in item_content.split("\n"):
            if "#" in line:
                keywords.extend(line.replace("#", "").strip().split())
        
        # 在知识图谱中搜索
        linked_nodes = []
        for kg_file in self.knowledge_graph_dir.glob("*.md"):
            with open(kg_file, "r", encoding="utf-8") as f:
                content = f.read()
                for keyword in keywords:
                    if keyword.lower() in content.lower():
                        linked_nodes.append(kg_file.stem)
                        break
        
        return linked_nodes[:5]  # 最多 5 个关联


# ============ 测试代码 ============
if __name__ == "__main__":
    print("=" * 50)
    print("🏛️ 记忆宫殿导航器 v2.0 测试")
    print("=" * 50)
    
    navigator = PalaceNavigatorV2()
    
    # 测试 1：列出所有房间
    print("\n📋 所有房间:")
    rooms = navigator.list_all_rooms()
    for room in rooms[:5]:
        print(f"  {room['friendly_name']} - {room['item_count']} 个物品")
    
    # 测试 2：导航到房间
    print("\n🧭 导航测试:")
    result = navigator.navigate("技能")
    if result["success"]:
        print(f"  房间：{result['room_name']}")
        print(f"  物品数：{result['item_count']}")
    else:
        print(f"  错误：{result['error']}")
    
    # 测试 3：健康度报告
    print("\n📊 健康度报告:")
    health = navigator.calculate_health_score()
    print(f"  总分：{health['total_score']}/100")
    print(f"  等级：{health['emoji']} {health['level']}")
    print(f"  总房间：{health['metrics']['total_rooms']}")
    print(f"  总物品：{health['metrics']['total_items']}")
    
    # 测试 4：Markdown 报告
    print("\n📝 Markdown 报告预览:")
    report = navigator.generate_health_report("markdown")
    print(report[:500] + "...")
    
    print("\n" + "=" * 50)
    print("✅ 测试完成！")
    print("=" * 50)
