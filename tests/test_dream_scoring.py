#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
梦境评分算法单元测试
用途：测试 dream_scoring.py 的核心功能

创建时间：2026-04-19
实施人：老三 宋韵阁
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from dream_scoring import DreamScoringAlgorithm
from datetime import datetime, timedelta

def test_boundary_values():
    """测试边界值"""
    print("="*50)
    print("🧪 梦境评分边界值测试")
    print("="*50)
    
    scorer = DreamScoringAlgorithm()
    
    # 测试 1: recall_count=0
    memory = {
        "recall_count": 0,
        "search_relevance": 0.5,
        "unique_queries": 0,
        "last_accessed": datetime.now(),
        "access_dates": [],
        "concept_tags": [],
        "health_score": 0.5
    }
    result = scorer.calculate_score(memory)
    print(f"\n✅ 测试 1: recall_count=0")
    print(f"   频率分数：{result['breakdown']['frequency']['score']:.3f} (期望：0.0)")
    assert result['breakdown']['frequency']['score'] == 0.0
    
    # 测试 2: last_accessed=极远过去
    memory["last_accessed"] = datetime.now() - timedelta(days=365)
    result = scorer.calculate_score(memory)
    print(f"\n✅ 测试 2: last_accessed=365 天前")
    print(f"   最近性分数：{result['breakdown']['recency']['score']:.3f} (期望：接近 0.0)")
    assert result['breakdown']['recency']['score'] < 0.1
    
    # 测试 3: health_score=1.0
    memory["health_score"] = 1.0
    memory["last_accessed"] = datetime.now()
    result = scorer.calculate_score(memory)
    print(f"\n✅ 测试 3: health_score=1.0")
    print(f"   健康度分数：{result['breakdown']['health_score']['score']:.3f} (期望：1.0)")
    assert result['breakdown']['health_score']['score'] == 1.0
    
    # 测试 4: 阶段增强溢出
    memory["sleep_phase"] = "deep"
    memory["recall_count"] = 20
    memory["search_relevance"] = 1.0
    memory["unique_queries"] = 10
    result = scorer.calculate_score(memory)
    print(f"\n✅ 测试 4: 阶段增强溢出测试")
    print(f"   总分：{result['total_score']:.3f} (期望：≤1.0)")
    assert result['total_score'] <= 1.0
    
    print("\n" + "="*50)
    print("✅ 所有边界值测试通过！")
    print("="*50)

if __name__ == "__main__":
    test_boundary_values()
