"""
数据模型定义
"""

from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import uuid


@dataclass
class RawInfo:
    """原始信息条目"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    source_type: str = ""   # meeting | email | commit | pr
    source_name: str = ""
    content: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))
    keywords: List[str] = field(default_factory=list)
    priority: str = "normal"   # high | normal | low


@dataclass
class StructuredDoc:
    """结构化文档"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = ""
    category: str = ""          # architecture | api | process | meeting | bugfix
    summary: str = ""
    content: str = ""
    tags: List[str] = field(default_factory=list)
    source_ids: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M"))
    token_cost: int = 0


@dataclass
class ReviewResult:
    """审查结果"""
    doc_id: str = ""
    passed: bool = True
    readability_score: float = 0.0   # 0-100
    accuracy_score: float = 0.0
    completeness_score: float = 0.0
    overall_score: float = 0.0
    issues: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    revised_content: Optional[str] = None


@dataclass
class KBVersion:
    """知识库版本"""
    version: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    added_docs: List[str] = field(default_factory=list)
    updated_docs: List[str] = field(default_factory=list)
    total_docs: int = 0
    total_tokens: int = 0
    changelog: str = ""


@dataclass
class PipelineStats:
    """流水线统计"""
    raw_items_fetched: int = 0
    docs_generated: int = 0
    docs_passed_review: int = 0
    docs_revised: int = 0
    kb_version: str = ""
    total_token_cost: int = 0
    notifications_sent: int = 0
    elapsed_seconds: float = 0.0
