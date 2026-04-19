#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
梦境融合评分算法 - Dream Scoring Algorithm
用途：计算记忆条目的晋升分数，决定哪些记忆值得进入长期记忆

创建时间：2026-04-19
实施人：老三 宋韵阁
版本：v2.0（融合 OpenClaw 原版 + 智库 4.2 健康度）
"""

import math
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class DreamScoringAlgorithm:
    """
    梦境融合评分算法 v2.0
    
    评分维度（7 个）：
    1. frequency (0.20) - 被回忆的频率
    2. relevance (0.25) - 搜索相关性
    3. diversity (0.15) - 查询多样性
    4. recency (0.15) - 最近性（半衰期 14 天）
    5. consolidation (0.10) - 跨天分布巩固度
    6. conceptual (0.05) - 概念标签丰富度
    7. health_score (0.10) - 智库健康度（新增）
    
    总分范围：0.0 - 1.0
    晋升阈值：≥ 0.8
    """
    
    def __init__(self):
        # 评分权重（总和=1.0）
        self.weights = {
            "frequency": 0.20,
            "relevance": 0.25,
            "diversity": 0.15,
            "recency": 0.15,
            "consolidation": 0.10,
            "conceptual": 0.05,
            "health_score": 0.10
        }
        
        # 半衰期参数（天）
        self.half_life_days = 14
        
        # 晋升阈值
        self.promotion_threshold = 0.8
        
        # 最小 recall 次数
        self.min_recall_count = 3
        
        # 最小唯一查询数
        self.min_unique_queries = 3
        
        # 最大年龄（天）
        self.max_age_days = 30
        
        # 每次最多晋升数量
        self.promotion_limit = 10
    
    def calculate_score(self, memory_data: Dict) -> Dict:
        """
        计算记忆条目的综合分数
        
        Args:
            memory_data: 记忆数据字典，包含：
                - recall_count: 被回忆次数
                - unique_queries: 唯一查询数
                - last_accessed: 最后访问时间
                - created_at: 创建时间
                - access_dates: 访问日期列表（用于计算跨天分布）
                - concept_tags: 概念标签列表
                - health_score: 智库健康度（0-1）
        
        Returns:
            评分详情字典
        """
        # 1. 频率分数（0-1）
        frequency_score = self._calculate_frequency_score(
            memory_data.get("recall_count", 0)
        )
        
        # 2. 相关性分数（0-1）
        relevance_score = self._calculate_relevance_score(
            memory_data.get("search_relevance", 0.5)
        )
        
        # 3. 多样性分数（0-1）
        diversity_score = self._calculate_diversity_score(
            memory_data.get("unique_queries", 0)
        )
        
        # 4. 最近性分数（0-1，半衰期衰减）
        recency_score = self._calculate_recency_score(
            memory_data.get("last_accessed", datetime.now())
        )
        
        # 5. 巩固度分数（0-1，跨天分布）
        consolidation_score = self._calculate_consolidation_score(
            memory_data.get("access_dates", [])
        )
        
        # 6. 概念分数（0-1，标签丰富度）
        conceptual_score = self._calculate_conceptual_score(
            memory_data.get("concept_tags", [])
        )
        
        # 7. 健康度分数（0-1）
        health_score = self._calculate_health_score(
            memory_data.get("health_score", 0.5)
        )
        
        # 加权总分
        total_score = (
            frequency_score * self.weights["frequency"] +
            relevance_score * self.weights["relevance"] +
            diversity_score * self.weights["diversity"] +
            recency_score * self.weights["recency"] +
            consolidation_score * self.weights["consolidation"] +
            conceptual_score * self.weights["conceptual"] +
            health_score * self.weights["health_score"]
        )
        
        # 阶段增强（Light/REM/Deep）
        phase_boost = self._calculate_phase_boost(memory_data)
        final_score = min(1.0, total_score + phase_boost)
        
        breakdown = {
            "frequency": {"score": frequency_score, "weight": self.weights["frequency"]},
            "relevance": {"score": relevance_score, "weight": self.weights["relevance"]},
            "diversity": {"score": diversity_score, "weight": self.weights["diversity"]},
            "recency": {"score": recency_score, "weight": self.weights["recency"]},
            "consolidation": {"score": consolidation_score, "weight": self.weights["consolidation"]},
            "conceptual": {"score": conceptual_score, "weight": self.weights["conceptual"]},
            "health_score": {"score": health_score, "weight": self.weights["health_score"]},
        }
        
        return {
            "total_score": final_score,
            "breakdown": breakdown,
            "phase_boost": phase_boost,
            "should_promote": final_score >= self.promotion_threshold,
            "promotion_reason": self._generate_promotion_reason(final_score, memory_data, breakdown)
        }
    
    def _calculate_frequency_score(self, recall_count: int) -> float:
        """
        频率分数：被回忆的次数
        
        公式：1 - e^(-recall_count/5)
        特点：递增加速，5 次后趋于平缓
        """
        if recall_count <= 0:
            return 0.0
        
        return 1.0 - math.exp(-recall_count / 5.0)
    
    def _calculate_relevance_score(self, avg_relevance: float) -> float:
        """
        相关性分数：搜索相关性的平均值
        
        直接使用归一化的相关性分数（0-1）
        """
        return max(0.0, min(1.0, avg_relevance))
    
    def _calculate_diversity_score(self, unique_queries: int) -> float:
        """
        多样性分数：不同查询的数量
        
        公式：min(1.0, unique_queries / 5)
        特点：5 个不同查询即满分
        """
        return min(1.0, unique_queries / 5.0)
    
    def _calculate_recency_score(self, last_accessed: datetime) -> float:
        """
        最近性分数：基于半衰期的指数衰减
        
        公式：2^(-days_since_access / half_life_days)
        特点：14 天衰减一半，30 天衰减到约 22%
        """
        if isinstance(last_accessed, str):
            last_accessed = datetime.fromisoformat(last_accessed)
        
        days_since = (datetime.now() - last_accessed).days
        
        if days_since < 0:
            return 1.0
        
        # 半衰期公式
        score = math.pow(2, -days_since / self.half_life_days)
        
        return max(0.0, min(1.0, score))
    
    def _calculate_consolidation_score(self, access_dates: List[str]) -> float:
        """
        巩固度分数：跨天分布的均匀程度
        
        公式：unique_days / min(total_accesses, 7)
        特点：7 天内分布越均匀，分数越高
        """
        if not access_dates:
            return 0.0
        
        unique_days = len(set(access_dates))
        total_accesses = len(access_dates)
        
        if total_accesses == 0:
            return 0.0
        
        # 计算分布均匀度（最多考虑 7 天）
        max_days = min(total_accesses, 7)
        score = unique_days / max_days
        
        return min(1.0, score)
    
    def _calculate_conceptual_score(self, concept_tags: List[str]) -> float:
        """
        概念分数：概念标签的丰富度
        
        公式：min(1.0, num_tags / 3)
        特点：3 个标签即满分
        """
        if not concept_tags:
            return 0.0
        
        return min(1.0, len(concept_tags) / 3.0)
    
    def _calculate_health_score(self, health_score: float) -> float:
        """
        智库健康度分数
        
        直接使用归一化的健康度分数（0-1）
        来源：智库 4.2 健康度指标（覆盖率、活性、一致性等）
        """
        return max(0.0, min(1.0, health_score))
    
    def _calculate_phase_boost(self, memory_data: Dict) -> float:
        """
        阶段增强分数
        
        Light Sleep: 0.0（无增强）
        REM Sleep: +0.05（发现模式）
        Deep Sleep: +0.13（晋升高价值记忆）
        """
        phase = memory_data.get("sleep_phase", "light")
        
        phase_boosts = {
            "light": 0.0,
            "rem": 0.05,
            "deep": 0.13
        }
        
        return phase_boosts.get(phase, 0.0)
    
    def _generate_promotion_reason(self, score: float, memory_data: Dict, breakdown: Dict = None) -> str:
        """生成晋升原因说明"""
        if score >= self.promotion_threshold:
            reasons = []
            
            # 找出贡献最大的维度（避免递归调用）
            if not breakdown:
                # 简单处理：基于权重和假设的高分
                sorted_dims = sorted(self.weights.items(), key=lambda x: x[1], reverse=True)
                for dim, weight in sorted_dims[:3]:
                    reasons.append(f"{dim}")
                return f"高分记忆：{', '.join(reasons)}"
            
            sorted_dims = sorted(
                breakdown.items(),
                key=lambda x: x[1]["score"] * x[1]["weight"],
                reverse=True
            )
            top_3 = sorted_dims[:3]
            for dim, data in top_3:
                if data["score"] > 0.7:
                    reasons.append(f"{dim} ({data['score']:.2f})")
            
            return f"高分记忆：{', '.join(reasons)}"
        else:
            return f"分数不足：{score:.3f} < {self.promotion_threshold}"
    
    def batch_score(self, memories: List[Dict]) -> List[Dict]:
        """
        批量评分
        
        Args:
            memories: 记忆数据列表
        
        Returns:
            评分结果列表，按分数降序排列
        """
        scored_memories = []
        
        for memory in memories:
            result = self.calculate_score(memory)
            memory["score_result"] = result
            scored_memories.append(memory)
        
        # 按分数降序排序
        scored_memories.sort(
            key=lambda x: x["score_result"]["total_score"],
            reverse=True
        )
        
        return scored_memories
    
    def select_for_promotion(self, scored_memories: List[Dict]) -> List[Dict]:
        """
        选择符合晋升条件的记忆
        
        Args:
            scored_memories: 已评分的记忆列表
        
        Returns:
            符合晋升条件的记忆列表（最多 promotion_limit 条）
        """
        candidates = []
        
        for memory in scored_memories:
            score_result = memory["score_result"]
            
            # 检查分数阈值
            if score_result["total_score"] < self.promotion_threshold:
                continue
            
            # 检查最小 recall 次数
            if memory.get("recall_count", 0) < self.min_recall_count:
                continue
            
            # 检查最小唯一查询数
            if memory.get("unique_queries", 0) < self.min_unique_queries:
                continue
            
            # 检查年龄
            created_at = memory.get("created_at", datetime.now())
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at)
            
            age_days = (datetime.now() - created_at).days
            if age_days > self.max_age_days:
                continue
            
            candidates.append(memory)
            
            # 限制数量
            if len(candidates) >= self.promotion_limit:
                break
        
        return candidates


# ============ 测试代码 ============
if __name__ == "__main__":
    print("=" * 50)
    print("🧪 梦境评分算法测试")
    print("=" * 50)
    
    scorer = DreamScoringAlgorithm()
    
    # 测试用例 1：高价值记忆
    high_value_memory = {
        "recall_count": 10,
        "search_relevance": 0.9,
        "unique_queries": 6,
        "last_accessed": datetime.now() - timedelta(days=2),
        "access_dates": [
            (datetime.now() - timedelta(days=i)).isoformat()
            for i in range(5)
        ],
        "concept_tags": ["AI", "记忆系统", "OpenClaw", "梦境"],
        "health_score": 0.85,
        "sleep_phase": "deep"
    }
    
    result = scorer.calculate_score(high_value_memory)
    print(f"\n📊 高价值记忆评分:")
    print(f"   总分：{result['total_score']:.3f}")
    print(f"   是否晋升：{'✅ 是' if result['should_promote'] else '❌ 否'}")
    print(f"   原因：{result['promotion_reason']}")
    
    # 测试用例 2：低价值记忆
    low_value_memory = {
        "recall_count": 1,
        "search_relevance": 0.3,
        "unique_queries": 1,
        "last_accessed": datetime.now() - timedelta(days=20),
        "access_dates": [(datetime.now() - timedelta(days=20)).isoformat()],
        "concept_tags": ["测试"],
        "health_score": 0.5,
        "sleep_phase": "light"
    }
    
    result = scorer.calculate_score(low_value_memory)
    print(f"\n📊 低价值记忆评分:")
    print(f"   总分：{result['total_score']:.3f}")
    print(f"   是否晋升：{'✅ 是' if result['should_promote'] else '❌ 否'}")
    print(f"   原因：{result['promotion_reason']}")
    
    print("\n" + "=" * 50)
    print("✅ 测试完成！")
    print("=" * 50)
