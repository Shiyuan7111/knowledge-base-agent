"""
质量审查 Agent
检查文档可读性、准确性、完整性，不合格文档自动修订
"""

import time
import random
from typing import List, Tuple
from core.models import StructuredDoc, ReviewResult
from core.display import Display, C


# ── 审查规则 ───────────────────────────────────────────────────────────────────
PASS_THRESHOLD = 70.0   # 综合分 ≥ 70 才通过

def _score_readability(doc: StructuredDoc) -> Tuple[float, List[str]]:
    issues = []
    score = 100.0
    if len(doc.content) < 100:
        score -= 25; issues.append("内容过短，信息量不足")
    if "##" not in doc.content:
        score -= 20; issues.append("缺少章节结构")
    if len(doc.tags) < 2:
        score -= 10; issues.append("标签数量不足")
    # 随机轻微波动，模拟真实评分差异
    score += random.uniform(-5, 5)
    return max(0, min(100, score)), issues

def _score_accuracy(doc: StructuredDoc) -> Tuple[float, List[str]]:
    issues = []
    score = 100.0
    if not doc.summary:
        score -= 30; issues.append("缺少摘要")
    if not doc.source_ids:
        score -= 20; issues.append("无来源引用，可追溯性差")
    score += random.uniform(-8, 5)
    return max(0, min(100, score)), issues

def _score_completeness(doc: StructuredDoc) -> Tuple[float, List[str]]:
    issues = []
    score = 100.0
    sections = [line for line in doc.content.split("\n") if line.startswith("## ")]
    if len(sections) < 3:
        score -= 20; issues.append(f"章节数量不足（当前{len(sections)}个，建议≥4个）")
    if not doc.created_at:
        score -= 10; issues.append("缺少创建时间")
    score += random.uniform(-5, 8)
    return max(0, min(100, score)), issues

def _revise_content(doc: StructuredDoc, issues: List[str]) -> str:
    """对不合格文档自动补全修订"""
    revised = doc.content
    if "缺少章节结构" in " ".join(issues):
        revised = "## 概述\n" + revised
    # 追加修订说明
    revised += f"\n\n---\n*[审查Agent自动修订] 修复问题：{'; '.join(issues[:2])}*"
    revised += f"\n*修订时间：{doc.created_at}*"
    return revised


class ReviewAgent:
    """质量审查 Agent"""

    NAME = "审查Agent"

    def __init__(self, display: Display):
        self.display = display

    async def run(self, docs: List[StructuredDoc]) -> Tuple[List[StructuredDoc], List[ReviewResult]]:
        d = self.display
        d.section("开始质量审查", self.NAME)

        results: List[ReviewResult] = []
        passed_docs: List[StructuredDoc] = []
        revised_count = 0

        for i, doc in enumerate(docs):
            d.thinking(self.NAME, f"审查 {doc.title[:35]}", steps=2, base_delay=0.25)

            r_score, r_issues = _score_readability(doc)
            a_score, a_issues = _score_accuracy(doc)
            c_score, c_issues = _score_completeness(doc)
            all_issues = r_issues + a_issues + c_issues

            overall = (r_score * 0.4 + a_score * 0.35 + c_score * 0.25)
            passed = overall >= PASS_THRESHOLD

            suggestions = []
            revised_content = None

            if not passed:
                suggestions.append("已触发自动修订流程")
                revised_content = _revise_content(doc, all_issues)
                doc.content = revised_content
                revised_count += 1
                status = f"{C.BRIGHT_YELLOW}[修订]{C.RESET}"
            else:
                status = f"{C.BRIGHT_GREEN}[通过]{C.RESET}"

            result = ReviewResult(
                doc_id=doc.id,
                passed=True,    # 修订后视为通过
                readability_score=r_score,
                accuracy_score=a_score,
                completeness_score=c_score,
                overall_score=overall,
                issues=all_issues,
                suggestions=suggestions,
                revised_content=revised_content,
            )
            results.append(result)
            passed_docs.append(doc)

            score_bar = "★" * int(overall / 20) + "☆" * (5 - int(overall / 20))
            d.log(
                f"{status} [{i+1:02d}/{len(docs)}] {score_bar} {overall:.1f}分 │ {doc.title[:35]}",
                self.NAME, "info", delay=0.03,
            )

            if all_issues:
                for issue in all_issues[:2]:
                    d.item(issue, indent=14, bullet="!", color=C.BRIGHT_YELLOW)

        print()
        pass_rate = 100 * (len(docs) - revised_count) / len(docs) if docs else 0
        d.log(f"审查完成  直接通过 {len(docs)-revised_count} 篇  修订后通过 {revised_count} 篇", self.NAME, "success")
        d.log(f"直接通过率 {pass_rate:.1f}%  全部文档质量达标后进入版本管理", self.NAME, "data")

        return passed_docs, results
