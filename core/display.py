"""
终端显示模块 - 美化输出
"""

import time
import sys
import os

# ── ANSI 颜色 ──────────────────────────────────────────────────────────────────
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"

    BLACK   = "\033[30m"
    RED     = "\033[31m"
    GREEN   = "\033[32m"
    YELLOW  = "\033[33m"
    BLUE    = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN    = "\033[36m"
    WHITE   = "\033[37m"

    BG_BLACK   = "\033[40m"
    BG_BLUE    = "\033[44m"
    BG_CYAN    = "\033[46m"
    BG_MAGENTA = "\033[45m"

    BRIGHT_GREEN  = "\033[92m"
    BRIGHT_CYAN   = "\033[96m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE   = "\033[94m"
    BRIGHT_WHITE  = "\033[97m"
    BRIGHT_MAGENTA= "\033[95m"

# ── Agent 颜色映射 ──────────────────────────────────────────────────────────────
AGENT_COLORS = {
    "抓取Agent":   C.BRIGHT_CYAN,
    "整理Agent":   C.BRIGHT_YELLOW,
    "审查Agent":   C.BRIGHT_MAGENTA,
    "版本Agent":   C.BRIGHT_GREEN,
    "协调器":      C.BRIGHT_BLUE,
    "系统":        C.WHITE,
}

AGENT_ICONS = {
    "抓取Agent":   "🔍",
    "整理Agent":   "📋",
    "审查Agent":   "✅",
    "版本Agent":   "📦",
    "协调器":      "🧠",
    "系统":        "⚙️ ",
}


class Display:
    def __init__(self):
        self.width = min(os.get_terminal_size().columns, 100) if sys.stdout.isatty() else 90

    def _line(self, char="─", color=C.DIM):
        print(f"{color}{char * self.width}{C.RESET}")

    def _double_line(self, color=C.BRIGHT_BLUE):
        print(f"{color}{'═' * self.width}{C.RESET}")

    def show_banner(self):
        os.system("cls" if os.name == "nt" else "clear")
        self._double_line(C.BRIGHT_CYAN)
        print()
        title_lines = [
            "  ██╗  ██╗███╗   ██╗ ██████╗ ██╗    ██╗      ██████╗  █████╗ ███████╗███████╗",
            "  ██║ ██╔╝████╗  ██║██╔═══██╗██║    ██║      ██╔══██╗██╔══██╗██╔════╝██╔════╝",
            "  █████╔╝ ██╔██╗ ██║██║   ██║██║ █╗ ██║█████╗██████╔╝███████║███████╗█████╗  ",
            "  ██╔═██╗ ██║╚██╗██║██║   ██║██║███╗██║╚════╝██╔══██╗██╔══██║╚════██║██╔══╝  ",
            "  ██║  ██╗██║ ╚████║╚██████╔╝╚███╔███╔╝      ██████╔╝██║  ██║███████║███████╗",
            "  ╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝  ╚══╝╚══╝       ╚═════╝ ╚═╝  ╚═╝╚══════╝╚══════╝",
        ]
        for line in title_lines:
            print(f"{C.BRIGHT_CYAN}{line}{C.RESET}")
        print()
        subtitle = "多 Agent 协作智能知识库管理系统"
        version  = "v1.0.0 · Multi-Agent Knowledge Base System"
        print(f"{C.BOLD}{C.BRIGHT_WHITE}{subtitle.center(self.width)}{C.RESET}")
        print(f"{C.DIM}{version.center(self.width)}{C.RESET}")
        print()
        self._double_line(C.BRIGHT_CYAN)
        print()
        self._show_agent_legend()
        print()

    def _show_agent_legend(self):
        print(f"{C.BOLD}{C.WHITE}  Agent 角色{C.RESET}")
        self._line()
        agents = [
            ("抓取Agent",  "信息抓取   · 扫描会议/邮件/代码提交，提取核心信息"),
            ("整理Agent",  "结构化整理 · 分类归档，生成标准化文档"),
            ("审查Agent",  "质量审查   · 检查可读性、准确性、完整性"),
            ("版本Agent",  "版本管理   · 更新知识库，推送变更通知"),
        ]
        for name, desc in agents:
            icon  = AGENT_ICONS[name]
            color = AGENT_COLORS[name]
            print(f"  {icon} {color}{C.BOLD}{name}{C.RESET}  {C.DIM}{desc}{C.RESET}")
        self._line()

    def section(self, title: str, agent: str = "系统"):
        print()
        color = AGENT_COLORS.get(agent, C.WHITE)
        icon  = AGENT_ICONS.get(agent, "•")
        self._line("─", C.DIM)
        print(f"  {icon} {color}{C.BOLD}{agent}{C.RESET} {C.DIM}›{C.RESET} {C.BOLD}{title}{C.RESET}")
        self._line("─", C.DIM)

    def log(self, msg: str, agent: str = "系统", level: str = "info", delay: float = 0.03):
        color = AGENT_COLORS.get(agent, C.WHITE)
        icon  = AGENT_ICONS.get(agent, "•")
        level_fmt = {
            "info":    f"{C.DIM}[INFO]{C.RESET}",
            "success": f"{C.BRIGHT_GREEN}[OK]  {C.RESET}",
            "warn":    f"{C.BRIGHT_YELLOW}[WARN]{C.RESET}",
            "error":   f"{C.RED}[ERR] {C.RESET}",
            "data":    f"{C.BRIGHT_CYAN}[DATA]{C.RESET}",
            "send":    f"{C.BRIGHT_MAGENTA}[SEND]{C.RESET}",
        }
        prefix = level_fmt.get(level, level_fmt["info"])
        tag    = f"{icon} {color}{agent:<8}{C.RESET}"
        print(f"  {prefix} {tag} │ {msg}")
        if delay:
            time.sleep(delay)

    def progress_bar(self, current: int, total: int, agent: str, label: str = ""):
        color = AGENT_COLORS.get(agent, C.WHITE)
        bar_width = 30
        filled = int(bar_width * current / total)
        bar    = "█" * filled + "░" * (bar_width - filled)
        pct    = int(100 * current / total)
        sys.stdout.write(f"\r  {color}{'▶':>2}{C.RESET}  [{color}{bar}{C.RESET}] {pct:>3}%  {C.DIM}{label}{C.RESET}  ")
        sys.stdout.flush()
        if current == total:
            print()

    def item(self, text: str, indent: int = 4, bullet: str = "·", color: str = C.DIM):
        print(f"{' ' * indent}{color}{bullet}{C.RESET} {text}")

    def stats_row(self, label: str, value: str, color: str = C.BRIGHT_CYAN):
        pad = self.width - len(label) - len(value) - 6
        print(f"  {C.DIM}{label}{C.RESET}{' ' * pad}{color}{C.BOLD}{value}{C.RESET}")

    def summary_box(self, stats: dict):
        print()
        self._double_line(C.BRIGHT_GREEN)
        title = "📊  运行报告  |  Run Report"
        print(f"{C.BOLD}{C.BRIGHT_GREEN}{title.center(self.width)}{C.RESET}")
        self._double_line(C.BRIGHT_GREEN)
        for label, value in stats.items():
            self.stats_row(label, str(value))
        self._double_line(C.BRIGHT_GREEN)
        print()

    def thinking(self, agent: str, task: str, steps: int = 5, base_delay: float = 0.15):
        """模拟 Agent 思考过程"""
        color = AGENT_COLORS.get(agent, C.WHITE)
        icon  = AGENT_ICONS.get(agent, "•")
        frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
        for i in range(steps * len(frames)):
            f = frames[i % len(frames)]
            sys.stdout.write(f"\r  {color}{f}{C.RESET} {icon} {color}{agent}{C.RESET} │ {C.DIM}{task}...{C.RESET}  ")
            sys.stdout.flush()
            time.sleep(base_delay / len(frames))
        sys.stdout.write("\r" + " " * self.width + "\r")
        sys.stdout.flush()

    def agent_message(self, from_agent: str, to_agent: str, msg: str):
        fc = AGENT_COLORS.get(from_agent, C.WHITE)
        tc = AGENT_COLORS.get(to_agent,   C.WHITE)
        fi = AGENT_ICONS.get(from_agent, "•")
        ti = AGENT_ICONS.get(to_agent,   "•")
        print(f"  {fc}{fi} {from_agent}{C.RESET} {C.DIM}──→{C.RESET} {tc}{ti} {to_agent}{C.RESET}  {C.DIM}{msg}{C.RESET}")
        time.sleep(0.05)

    def notify(self, msg: str, color: str = C.BRIGHT_GREEN):
        self._line("─", C.DIM)
        print(f"  {color}{C.BOLD}  {msg}{C.RESET}")
        self._line("─", C.DIM)
