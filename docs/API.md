# 📚 银月技能 API 文档

本文档详细说明银月技能的 API 接口。

---

## 🌙 梦境评分 API

### DreamScoringAlgorithm 类

**位置**: `scripts/dream_scoring.py`

#### `__init__(self)`

初始化评分算法。

**属性**:
- `weights` (dict): 7 个维度权重
- `half_life_days` (int): 半衰期（默认 14 天）
- `promotion_threshold` (float): 晋升阈值（默认 0.8）
- `min_recall_count` (int): 最小回忆次数（默认 3）
- `min_unique_queries` (int): 最小唯一查询数（默认 3）
- `max_age_days` (int): 最大年龄（默认 30 天）
- `promotion_limit` (int): 每次最多晋升数量（默认 10）

---

#### `calculate_score(self, memory_data: Dict) -> Dict`

计算记忆条目的综合分数。

**参数**:
- `memory_data` (dict): 记忆数据字典
  - `recall_count` (int): 被回忆次数
  - `search_relevance` (float): 搜索相关性（0-1）
  - `unique_queries` (int): 唯一查询数
  - `last_accessed` (datetime): 最后访问时间
  - `access_dates` (list): 访问日期列表
  - `concept_tags` (list): 概念标签列表
  - `health_score` (float): 智库健康度（0-1）
  - `sleep_phase` (str): 睡眠阶段（light/rem/deep）

**返回值**:
```python
{
    "total_score": float,        # 总分（0-1）
    "breakdown": {               # 各维度评分
        "frequency": {"score": float, "weight": float},
        "relevance": {"score": float, "weight": float},
        ...
    },
    "phase_boost": float,        # 阶段增强分数
    "should_promote": bool,      # 是否应该晋升
    "promotion_reason": str      # 晋升原因
}
```

**示例**:
```python
from scripts.dream_scoring import DreamScoringAlgorithm
from datetime import datetime, timedelta

scorer = DreamScoringAlgorithm()

memory = {
    "recall_count": 10,
    "search_relevance": 0.9,
    "unique_queries": 6,
    "last_accessed": datetime.now() - timedelta(days=2),
    "access_dates": [...],
    "concept_tags": ["AI", "记忆"],
    "health_score": 0.85,
    "sleep_phase": "deep"
}

result = scorer.calculate_score(memory)
print(f"总分：{result['total_score']:.3f}")
print(f"是否晋升：{result['should_promote']}")
```

---

#### `batch_score(self, memories: List[Dict]) -> List[Dict]`

批量评分。

**参数**:
- `memories` (list): 记忆数据列表

**返回值**:
- list: 评分结果列表，按分数降序排列

---

#### `select_for_promotion(self, scored_memories: List[Dict]) -> List[Dict]`

选择符合晋升条件的记忆。

**参数**:
- `scored_memories` (list): 已评分的记忆列表

**返回值**:
- list: 符合晋升条件的记忆列表（最多 promotion_limit 条）

---

## 🏛️ 记忆宫殿 API

### PalaceNavigatorV2 类

**位置**: `scripts/palace_navigator_v2.py`

#### `__init__(self, workspace_root: str = None)`

初始化宫殿导航器。

**参数**:
- `workspace_root` (str): 工作空间路径（默认：`~/.openclaw/workspace`）

**属性**:
- `palace_dir` (Path): 记忆宫殿目录
- `knowledge_graph_dir` (Path): 知识图谱目录
- `room_name_mapping` (dict): 生活化房间命名映射

---

#### `get_friendly_room_name(self, room_path: str) -> str`

获取生活化的房间名称。

**参数**:
- `room_path` (str): 房间路径（如 "工作/官网 v3.1"）

**返回值**:
- str: 生活化名称（如 "💼 工作·汝瓷官网"）

**示例**:
```python
navigator = PalaceNavigatorV2()
name = navigator.get_friendly_room_name("工作/官网 v3.1")
print(name)  # 输出：💼 工作·汝瓷官网
```

---

#### `navigate(self, room_path: str) -> Dict`

导航到指定房间。

**参数**:
- `room_path` (str): 房间路径

**返回值**:
```python
{
    "success": bool,           # 是否成功
    "room_path": str,          # 房间路径
    "room_name": str,          # 生活化名称
    "items": list,             # 物品列表
    "item_count": int          # 物品数量
}
```

**示例**:
```python
result = navigator.navigate("技能")
if result["success"]:
    print(f"房间：{result['room_name']}")
    print(f"物品数：{result['item_count']}")
```

---

#### `list_all_rooms(self) -> List[Dict]`

列出所有房间。

**返回值**:
```python
[
    {
        "path": str,           # 房间路径
        "friendly_name": str,  # 生活化名称
        "item_count": int,     # 物品数量
        "is_empty": bool       # 是否为空
    },
    ...
]
```

---

#### `calculate_health_score(self) -> Dict`

计算宫殿健康度分数。

**返回值**:
```python
{
    "total_score": float,      # 总分（0-100）
    "level": str,              # 等级（优秀/良好/一般/待改进）
    "emoji": str,              # 等级 emoji
    "breakdown": {             # 评分细项
        "usage_score": float,  # 使用率分数（0-40）
        "activity_score": float,  # 活跃度分数（0-30）
        "importance_score": float  # 重要性分数（0-30）
    },
    "metrics": {               # 核心指标
        "total_rooms": int,
        "rooms_with_items": int,
        "empty_rooms": int,
        "total_items": int,
        "important_items": int,
        "recent_items": int,
        "oldest_item": str,
        "newest_item": str
    }
}
```

---

#### `generate_health_report(self, output_format: str = "json") -> str`

生成健康度可视化报告。

**参数**:
- `output_format` (str): 输出格式（json/markdown）

**返回值**:
- str: 格式化的报告字符串

**示例**:
```python
# JSON 格式
report = navigator.generate_health_report("json")

# Markdown 格式
report = navigator.generate_health_report("markdown")
print(report)
```

---

#### `link_to_knowledge_graph(self, item_content: str) -> List[str]`

自动关联知识图谱。

**参数**:
- `item_content` (str): 物品内容

**返回值**:
- list: 关联的知识图谱节点列表（最多 5 个）

---

## 🛠️ 技能记忆 API

### SkillMemoryManager 类

**位置**: `scripts/skill_memory.py`

#### `__init__(self, workspace_root: str = None)`

初始化技能记忆管理器。

**参数**:
- `workspace_root` (str): 工作空间路径

**属性**:
- `skills_dir` (Path): 技能目录
- `scripts_dir` (Path): 脚本目录
- `skill_memory_file` (Path): 技能记忆文件
- `skill_status` (dict): 技能状态映射
- `skill_categories` (dict): 技能分类映射

---

#### `load_skill_memory(self) -> Dict`

加载技能记忆。

**返回值**:
```python
{
    "skills": list,            # 技能列表
    "last_updated": str,       # 最后更新时间
    "version": str             # 版本号
}
```

---

#### `save_skill_memory(self, memory: Dict)`

保存技能记忆。

**参数**:
- `memory` (dict): 技能记忆字典

---

#### `register_skill(self, name: str, path: str, category: str = "tools", status: str = "experimental", description: str = "", tags: List[str] = None) -> Dict`

注册技能到记忆。

**参数**:
- `name` (str): 技能名称
- `path` (str): 技能文件路径
- `category` (str): 分类（默认"tools"）
- `status` (str): 状态（verified/experimental/deprecated）
- `description` (str): 描述
- `tags` (list): 标签列表

**返回值**:
```python
{
    "success": bool,           # 是否成功
    "action": str,             # 操作（create/update）
    "skill": dict,             # 技能记录
    "error": str               # 错误信息（如果失败）
}
```

**示例**:
```python
manager = SkillMemoryManager()

result = manager.register_skill(
    name="dream_scoring",
    path="/path/to/dream_scoring.py",
    category="dream",
    status="verified",
    description="梦境评分算法",
    tags=["梦境", "评分"]
)

if result["success"]:
    print(f"技能已注册：{result['skill']['name']}")
```

---

#### `verify_skill(self, skill_name: str, verifier: str = "老三") -> Dict`

标记技能为已验证。

**参数**:
- `skill_name` (str): 技能名称
- `verifier` (str): 验证人

**返回值**:
```python
{
    "success": bool,
    "message": str,
    "skill": dict
}
```

---

#### `recommend_skills(self, task_description: str, top_k: int = 3) -> List[Dict]`

推荐技能（基于任务描述相似度）。

**参数**:
- `task_description` (str): 任务描述
- `top_k` (int): 推荐数量（默认 3）

**返回值**:
```python
[
    {
        "skill": dict,         # 技能记录
        "score": float,        # 匹配分数
        "reason": str          # 推荐理由
    },
    ...
]
```

**示例**:
```python
recommendations = manager.recommend_skills("梦境评分相关任务", top_k=3)

for rec in recommendations:
    print(f"推荐：{rec['skill']['name']}")
    print(f"分数：{rec['score']}")
    print(f"原因：{rec['reason']}")
```

---

#### `use_skill(self, skill_name: str) -> Dict`

使用技能（增加使用计数）。

**参数**:
- `skill_name` (str): 技能名称

**返回值**:
```python
{
    "success": bool,
    "message": str,
    "usage_count": int
}
```

---

#### `list_skills(self, category: str = None, status: str = None) -> List[Dict]`

列出技能。

**参数**:
- `category` (str): 分类过滤
- `status` (str): 状态过滤

**返回值**:
- list: 技能列表

---

#### `generate_skill_report(self) -> str`

生成技能报告。

**返回值**:
- str: Markdown 格式的技能报告

---

## 📊 通用工具 API

### 环境变量读取

所有脚本使用 `python-dotenv` 读取环境变量：

```python
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv(dotenv_path="config/.env")

# 读取环境变量
FEISHU_WEBHOOK = os.environ.get("FEISHU_WEBHOOK", "")
FEISHU_SECRET = os.environ.get("FEISHU_SECRET", "")
SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
```

---

## 🎯 最佳实践

1. **使用环境变量** - 不要硬编码敏感信息
2. **异常处理** - 所有 API 调用都应包含 try-except
3. **日志记录** - 记录关键操作和错误
4. **单元测试** - 为自定义代码编写测试
5. **版本兼容** - 检查 API 版本变化

---

**🌙 银月技能 | 让 AI 更懂你**
