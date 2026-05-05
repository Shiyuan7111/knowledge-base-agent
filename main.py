#!/usr/bin/env python3
"""
智能知识库管理系统 - 多 Agent 协作
Multi-Agent Collaborative Knowledge Base Management System
"""

import asyncio
import sys
import os
from core.orchestrator import Orchestrator
from core.display import Display

def main():
    display = Display()
    display.show_banner()

    orchestrator = Orchestrator()

    # 演示模式：自动注入示例数据并运行完整 pipeline
    asyncio.run(orchestrator.run_demo(display))

if __name__ == "__main__":
    main()
