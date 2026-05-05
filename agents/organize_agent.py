"""
整理归类 Agent
对原始信息分类，生成结构化文档
"""

import time
import random
from typing import List
from core.models import RawInfo, StructuredDoc
from core.display import Display, C


# ── 分类规则 ───────────────────────────────────────────────────────────────────
CATEGORY_RULES = {
    "architecture": ["微服务", "架构", "DDD", "领域模型", "网关", "API网关", "重构"],
    "security":     ["安全", "XSS", "SQL注入", "JWT", "Token", "鉴权", "审计"],
    "performance":  ["性能", "优化", "缓存", "Redis", "ElasticSearch", "QPS", "P99"],
    "infra":        ["K8s", "Kafka", "容器", "部署", "HPA", "扩缩容", "Sentinel"],
    "data":         ["数据库", "ClickHouse", "MySQL", "数据仓库", "数据迁移"],
    "bugfix":       ["BUG", "修复", "bug", "漏洞", "fix"],
    "api":          ["API文档", "Swagger", "接口", "接口规范"],
    "observability":["监控", "链路追踪", "SkyWalking", "告警", "可观测性"],
    "process":      ["会议", "测试", "回归测试", "灰度发布", "推荐"],
}

CATEGORY_NAMES = {
    "architecture":  "架构设计",
    "security":      "安全规范",
    "performance":   "性能优化",
    "infra":         "基础设施",
    "data":          "数据管理",
    "bugfix":        "Bug修复",
    "api":           "API文档",
    "observability": "可观测性",
    "process":       "研发流程",
}

# 每条原始信息生成的文档模板
DOC_TEMPLATES = {
    "meeting": {
        "title_prefix": "【会议纪要】",
        "sections": ["背景与目标", "讨论要点", "决策结论", "后续行动项"],
    },
    "email": {
        "title_prefix": "【通知公告】",
        "sections": ["概述", "详细内容", "影响范围", "注意事项"],
    },
    "commit": {
        "title_prefix": "【变更记录】",
        "sections": ["变更背景", "技术方案", "影响评估", "回滚方案"],
    },
    "pr": {
        "title_prefix": "【特性说明】",
        "sections": ["功能描述", "技术实现", "配置说明", "验证方法"],
    },
}


def _classify(keywords: List[str]) -> str:
    """根据关键词判断文档分类"""
    scores = {cat: 0 for cat in CATEGORY_RULES}
    for kw in keywords:
        for cat, rule_kws in CATEGORY_RULES.items():
            if any(rkw in kw or kw in rkw for rkw in rule_kws):
                scores[cat] += 1
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "process"


def _build_doc_content(raw: RawInfo, sections: List[str]) -> str:
    """生成结构化文档内容"""
    lines = []
    for i, section in enumerate(sections):
        lines.append(f"## {section}")
        # 基于原始内容生成各章节（演示用，真实场景由LLM生成）
        if i == 0:
            lines.append(f"{raw.content[:80]}...")
        elif i == 1:
            lines.append(raw.content)
        elif i == 2:
            lines.append(f"关键词：{', '.join(raw.keywords)}")
            lines.append(f"优先级：{'🔴 高' if raw.priority == 'high' else '🟡 普通'}")
        else:
            lines.append(f"来源：{raw.source_type.upper()} · {raw.source_name}")
            lines.append(f"记录时间：{raw.timestamp}")
        lines.append("")
    return "\n".join(lines)


class OrganizeAgent:
    """整理归类 Agent"""

    NAME = "整理Agent"

    def __init__(self, display: Display):
        self.display = display

    async def run(self, raw_items: List[RawInfo]) -> List[StructuredDoc]:
        d = self.display
        d.section("开始整理归类，生成结构化文档", self.NAME)

        docs: List[StructuredDoc] = []
        category_count = {}

        for i, raw in enumerate(raw_items):
            d.thinking(self.NAME, f"分析 [{raw.source_name[:30]}]", steps=2, base_delay=0.3)

            # 分类
            cat = _classify(raw.keywords)
            category_count[cat] = category_count.get(cat, 0) + 1

            # 选模板
            tmpl = DOC_TEMPLATES.get(raw.source_type, DOC_TEMPLATES["meeting"])
            title = f"{tmpl['title_prefix']}{raw.source_name}"

            # 构建文档
            content = _build_doc_content(raw, tmpl["sections"])
            summary = raw.content[:100] + ("..." if len(raw.content) > 100 else "")
            token_cost = len(content) // 2 + random.randint(50, 200)  # 模拟 token 消耗

            doc = StructuredDoc(
                title=title,
                category=cat,
                summary=summary,
                content=content,
                tags=raw.keywords + [CATEGORY_NAMES.get(cat, cat)],
                source_ids=[raw.id],
                token_cost=token_cost,
            )
            docs.append(doc)

            cat_name = CATEGORY_NAMES.get(cat, cat)
            d.log(
                f"[{i+1:02d}/{len(raw_items)}] {cat_name:<8} │ {title[:45]}",
                self.NAME, "data", delay=0.04,
            )

        print()
        d.log(f"结构化完成  生成文档 {len(docs)} 篇", self.NAME, "success")

        # 分类统计
        d.log("文档分类分布：", self.NAME, "info", delay=0)
        for cat, cnt in sorted(category_count.items(), key=lambda x: -x[1]):
            cat_name = CATEGORY_NAMES.get(cat, cat)
            bar = "█" * cnt
            d.item(f"{cat_name:<10} {bar} {cnt}篇", bullet="▸", color=C.BRIGHT_CYAN)

        total_tokens = sum(doc.token_cost for doc in docs)
        d.log(f"本轮预计 Token 消耗：{total_tokens:,}", self.NAME, "data")

        return docs
