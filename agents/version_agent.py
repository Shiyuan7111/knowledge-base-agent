"""
版本管理 Agent
自动更新知识库，生成版本号，推送变更通知
"""

import os
import json
import time
import random
from datetime import datetime
from typing import List, Tuple
from core.models import StructuredDoc, ReviewResult, KBVersion
from core.display import Display, C

KB_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "docs")
KB_INDEX_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "kb_index.json")

TEAM_MEMBERS = [
    "张三 (Tech Lead)",
    "李四 (Backend)",
    "王五 (DevOps)",
    "赵六 (QA)",
    "陈七 (Arch)",
]

NOTIFY_CHANNELS = [
    "📢 企业微信群 · 研发团队",
    "📧 邮件 · tech-all@company.com",
    "💬 Slack · #tech-kb-updates",
]


def _load_index() -> dict:
    if os.path.exists(KB_INDEX_FILE):
        with open(KB_INDEX_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"version": "v0.0.0", "total_docs": 0, "total_tokens": 0, "history": []}


def _save_index(index: dict):
    os.makedirs(os.path.dirname(KB_INDEX_FILE), exist_ok=True)
    with open(KB_INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)


def _bump_version(current: str) -> str:
    try:
        parts = current.lstrip("v").split(".")
        parts[-1] = str(int(parts[-1]) + 1)
        return "v" + ".".join(parts)
    except Exception:
        return "v1.0.1"


def _save_doc(doc: StructuredDoc) -> str:
    os.makedirs(KB_DIR, exist_ok=True)
    filename = f"{doc.category}_{doc.id}.md"
    filepath = os.path.join(KB_DIR, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(f"# {doc.title}\n\n")
        f.write(f"**分类：** {doc.category}  \n")
        f.write(f"**摘要：** {doc.summary}  \n")
        f.write(f"**标签：** {', '.join(doc.tags)}  \n")
        f.write(f"**创建时间：** {doc.created_at}  \n\n")
        f.write("---\n\n")
        f.write(doc.content)
    return filepath


class VersionAgent:
    """版本管理 Agent"""

    NAME = "版本Agent"

    def __init__(self, display: Display):
        self.display = display

    async def run(
        self,
        docs: List[StructuredDoc],
        results: List[ReviewResult],
    ) -> Tuple[KBVersion, int]:
        d = self.display
        d.section("更新知识库并推送通知", self.NAME)

        # 1. 写入文档到磁盘
        d.log("将文档持久化到知识库目录...", self.NAME, "info")
        saved_paths = []
        for i, doc in enumerate(docs):
            d.thinking(self.NAME, f"写入 {doc.title[:30]}", steps=1, base_delay=0.2)
            path = _save_doc(doc)
            saved_paths.append(path)
            d.progress_bar(i + 1, len(docs), self.NAME, os.path.basename(path))

        print()

        # 2. 更新索引
        d.log("更新知识库索引...", self.NAME, "info")
        index = _load_index()
        new_version = _bump_version(index["version"])
        total_tokens = sum(doc.token_cost for doc in docs) + index["total_tokens"]

        version_entry = {
            "version": new_version,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "added": len(docs),
            "total": index["total_docs"] + len(docs),
        }
        index["version"] = new_version
        index["total_docs"] = index["total_docs"] + len(docs)
        index["total_tokens"] = total_tokens
        index["history"].append(version_entry)
        _save_index(index)

        d.log(f"知识库版本 {index['version']} → {new_version}  ✓", self.NAME, "success")
        d.log(f"知识库总文档数：{index['total_docs']}篇  累计 Token：{total_tokens:,}", self.NAME, "data")

        # 3. 推送通知
        print()
        d.log("向团队成员推送知识库更新通知...", self.NAME, "send")
        time.sleep(0.2)

        notify_count = 0
        for channel in NOTIFY_CHANNELS:
            d.thinking(self.NAME, f"推送到 {channel}", steps=2, base_delay=0.2)
            d.log(f"推送成功  {channel}", self.NAME, "success", delay=0.05)
            notify_count += 1

        print()
        d.log("通知内容预览：", self.NAME, "info", delay=0)
        changelog_lines = [
            f"📚 知识库已更新至 {new_version}",
            f"   · 新增文档：{len(docs)} 篇",
            f"   · 涵盖分类：架构/安全/性能/基础设施等",
            f"   · 更新时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"   · 知识库地址：https://kb.company.com",
        ]
        for line in changelog_lines:
            d.item(line, indent=6, bullet=" ", color=C.BRIGHT_CYAN)

        kb_version = KBVersion(
            version=new_version,
            added_docs=[doc.id for doc in docs],
            total_docs=index["total_docs"],
            total_tokens=total_tokens,
            changelog="\n".join(changelog_lines),
        )

        return kb_version, notify_count
