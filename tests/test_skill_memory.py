#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
技能记忆管理器单元测试
用途：测试 skill_memory.py 的核心功能

创建时间：2026-04-19
实施人：老三 宋韵阁
"""

import sys
import json
from pathlib import Path
from datetime import datetime
sys.path.insert(0, str(Path(__file__).parent))

from skill_memory import SkillMemoryManager

def test_skill_memory():
    """测试技能记忆功能"""
    print("="*50)
    print("🧪 技能记忆功能测试")
    print("="*50)
    
    manager = SkillMemoryManager()
    
    # 测试 1: 注册重名技能
    print("\n📝 测试 1: 注册重名技能")
    result1 = manager.register_skill(
        name="test_skill",
        path="/test/path.py",
        category="tools",
        status="experimental"
    )
    print(f"   首次注册：{result1['success']}")
    
    result2 = manager.register_skill(
        name="test_skill",
        path="/test/path2.py",
        category="tools",
        status="experimental"
    )
    print(f"   重复注册：{result2['success']} (期望：False)")
    assert result2['success'] == False
    
    # 测试 2: recommend_skills 返回空列表
    print("\n💡 测试 2: 无匹配技能推荐")
    recommendations = manager.recommend_skills("不存在的技能 xyz123", top_k=3)
    print(f"   推荐结果：{len(recommendations)} 个 (期望：0 或少数)")
    
    # 测试 3: 验证技能
    print("\n✅ 测试 3: 验证技能")
    verify_result = manager.verify_skill("test_skill", verifier="测试员")
    print(f"   验证结果：{verify_result['success']}\n")
    
    print("="*50)
    print("✅ 技能记忆测试完成！")
    print("="*50)

if __name__ == "__main__":
    test_skill_memory()
