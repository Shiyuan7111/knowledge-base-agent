"""
协调器 Orchestrator
调度四个 Agent 按顺序协作完成知识库更新流水线
"""

import time
import asyncio
from core.display import Display, C
from core.models import PipelineStats
from agents.fetch_agent import FetchAgent
from agents.organize_agent import OrganizeAgent
from agents.review_agent import ReviewAgent
from agents.version_agent import VersionAgent


class Orchestrator:
    """多 Agent 协调器"""

    NAME = "协调器"

    def __init__(self):
        pass  # display is passed at run time

    async def run_demo(self, display: Display):
        d = display
        start_time = time.time()

        # ── 实例化各 Agent ─────────────────────────────────────────────────────
        fetch_agent   = FetchAgent(d)
        organize_agent = OrganizeAgent(d)
        review_agent  = ReviewAgent(d)
        version_agent = VersionAgent(d)

        d.section("多 Agent 协作流水线启动", self.NAME)
        d.log("流水线：抓取 → 整理 → 审查 → 版本管理", self.NAME, "info")
        d.log("模拟 15 人研发团队的日常信息处理场景", self.NAME, "info")
        time.sleep(0.5)

        # ── Stage 1: 信息抓取 ─────────────────────────────────────────────────
        d.agent_message(self.NAME, "抓取Agent", "启动信息扫描任务")
        raw_items = await fetch_agent.run()
        d.agent_message("抓取Agent", self.NAME, f"已返回 {len(raw_items)} 条原始信息")
        time.sleep(0.3)

        # ── Stage 2: 整理归类 ─────────────────────────────────────────────────
        d.agent_message(self.NAME, "整理Agent", f"发送 {len(raw_items)} 条原始信息，请生成结构化文档")
        docs = await organize_agent.run(raw_items)
        d.agent_message("整理Agent", self.NAME, f"已生成 {len(docs)} 篇结构化文档")
        time.sleep(0.3)

        # ── Stage 3: 质量审查 ─────────────────────────────────────────────────
        d.agent_message(self.NAME, "审查Agent", f"发送 {len(docs)} 篇文档，请进行质量审查")
        passed_docs, review_results = await review_agent.run(docs)
        d.agent_message("审查Agent", self.NAME, f"全部 {len(passed_docs)} 篇文档已通过（含修订）")
        time.sleep(0.3)

        # ── Stage 4: 版本管理 ─────────────────────────────────────────────────
        d.agent_message(self.NAME, "版本Agent", f"发送 {len(passed_docs)} 篇合格文档，请更新知识库")
        kb_version, notify_count = await version_agent.run(passed_docs, review_results)
        d.agent_message("版本Agent", self.NAME, f"知识库已更新至 {kb_version.version}，通知已推送")

        # ── 汇总报告 ───────────────────────────────────────────────────────────
        elapsed = time.time() - start_time
        revised = sum(1 for r in review_results if r.revised_content)
        total_tokens = sum(doc.token_cost for doc in passed_docs)

        stats = PipelineStats(
            raw_items_fetched=len(raw_items),
            docs_generated=len(docs),
            docs_passed_review=len(passed_docs) - revised,
            docs_revised=revised,
            kb_version=kb_version.version,
            total_token_cost=total_tokens,
            notifications_sent=notify_count,
            elapsed_seconds=elapsed,
        )

        d.summary_box({
            "原始信息抓取量":   f"{stats.raw_items_fetched} 条",
            "生成结构化文档":   f"{stats.docs_generated} 篇",
            "直接通过审查":     f"{stats.docs_passed_review} 篇",
            "自动修订后通过":   f"{stats.docs_revised} 篇",
            "本次 Token 消耗": f"{stats.total_token_cost:,}",
            "知识库新版本":     stats.kb_version,
            "团队通知推送":     f"{stats.notifications_sent} 个渠道",
            "流水线耗时":       f"{stats.elapsed_seconds:.2f} 秒",
        })

        d.notify("✅  多 Agent 协作流水线执行完毕  知识库已实时更新！")

        print(f"\n  {C.DIM}📁 文档已写入 ./data/docs/   索引：./data/kb_index.json{C.RESET}\n")
