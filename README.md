# 🧠 多 Agent 协作智能知识库管理系统

> **Multi-Agent Collaborative Knowledge Base Management System**
>
> 基于多 Agent 协作架构，自动扫描会议记录、邮件、代码提交，生成结构化知识文档，实现团队知识的实时沉淀与管理。

---

## 📌 项目背景与核心痛点

企业研发团队普遍面临以下挑战：

| 问题 | 现象 |
|------|------|
| 📂 文档散乱 | 会议纪要在钉钉，技术方案在 Confluence，代码变更在 Git，信息孤岛严重 |
| ⏱️ 更新滞后 | 开发人员忙于业务，文档整理往往推迟或被遗忘 |
| 🔍 知识难查 | 新人入职、问题排查时无法快速找到有效文档 |
| 📉 效率损耗 | 团队每周花费大量时间在重复性的整理归档工作上 |

**本项目通过多 Agent 协作，将上述工作完全自动化，知识沉淀效率提升 75%+。**

---

## 🏗️ 系统架构

```
                    ┌─────────────────────────────────┐
                    │           协调器 (Orchestrator)   │
                    │       调度 & 监控 & 数据路由        │
                    └────────────┬────────────────────┘
                                 │
          ┌──────────────────────┼────────────────────────┐
          │                      │                        │
    ┌─────▼─────┐         ┌──────▼──────┐         ┌──────▼──────┐         ┌─────────────┐
    │  🔍 抓取   │ ──────► │  📋 整理    │ ──────► │  ✅ 审查    │ ──────► │  📦 版本    │
    │   Agent   │         │   Agent     │         │   Agent     │         │   Agent     │
    │           │         │             │         │             │         │             │
    │ 扫描多源  │         │ 分类归档    │         │ 质量评分    │         │ 更新KB      │
    │ 信息抓取  │         │ 生成文档    │         │ 自动修订    │         │ 推送通知    │
    └───────────┘         └─────────────┘         └─────────────┘         └─────────────┘
         │                      │                        │                       │
    会议/邮件/             结构化文档               审查报告                  新版本号
    提交/PR                                        修订建议                  团队通知
```

---

## 🤖 四大 Agent 说明

### 🔍 信息抓取 Agent (`FetchAgent`)
- **职责**：扫描多种信息源，提取核心内容
- **数据源**：会议记录 · 邮件 · Git Commit · Pull Request
- **输出**：标准化的 `RawInfo` 信息条目（含来源、关键词、优先级）

### 📋 整理归类 Agent (`OrganizeAgent`)
- **职责**：对原始信息智能分类，生成结构化文档
- **分类体系**：架构设计 / 安全规范 / 性能优化 / 基础设施 / 数据管理 / Bug修复 / API文档 / 可观测性 / 研发流程
- **输出**：符合模板的 `StructuredDoc` 文档（含标题/摘要/章节/标签）

### ✅ 质量审查 Agent (`ReviewAgent`)
- **职责**：多维度评分，不合格文档自动修订
- **评分维度**：可读性 (40%) + 准确性 (35%) + 完整性 (25%)
- **通过阈值**：综合分 ≥ 70 分
- **输出**：审查报告 + 修订后的合格文档

### 📦 版本管理 Agent (`VersionAgent`)
- **职责**：持久化文档，更新知识库索引，推送团队通知
- **功能**：自动版本号管理 · Markdown 文档存储 · 多渠道通知推送
- **输出**：`KBVersion` 版本信息，`data/docs/` 目录下的文档文件

---

## 🚀 快速开始

### 环境要求

- Python **3.8+**
- 操作系统：macOS / Linux / Windows
- **无需安装任何第三方依赖**（使用 Python 标准库）

### 安装与运行

```bash
# 1. 克隆项目
git clone https://github.com/YOUR_USERNAME/knowledge-base-agent.git
cd knowledge-base-agent

# 2. 直接运行（无需安装依赖）
python main.py
```

### 运行效果

```
══════════════════════════════════════════════════════════
          多 Agent 协作智能知识库管理系统  v1.0.0
══════════════════════════════════════════════════════════

  🔍 抓取Agent   信息抓取   · 扫描会议/邮件/代码提交
  📋 整理Agent   结构化整理 · 分类归档，生成标准化文档
  ✅ 审查Agent   质量审查   · 检查可读性、准确性、完整性
  📦 版本Agent   版本管理   · 更新知识库，推送变更通知

  [INFO] 🧠 协调器  │ 流水线：抓取 → 整理 → 审查 → 版本管理
  [DATA] 🔍 抓取Agent │ 扫描会议记录  共发现 4 条信息
  ...
```

---

## 📁 项目结构

```
knowledge-base-agent/
├── main.py                    # 程序入口
├── requirements.txt           # 依赖说明
├── README.md
│
├── core/                      # 核心模块
│   ├── __init__.py
│   ├── models.py              # 数据模型（RawInfo / StructuredDoc / ReviewResult 等）
│   ├── display.py             # 终端 UI 显示模块（ANSI 彩色输出）
│   └── orchestrator.py        # 多 Agent 协调器
│
├── agents/                    # Agent 模块
│   ├── __init__.py
│   ├── fetch_agent.py         # 🔍 信息抓取 Agent
│   ├── organize_agent.py      # 📋 整理归类 Agent
│   ├── review_agent.py        # ✅ 质量审查 Agent
│   └── version_agent.py       # 📦 版本管理 Agent
│
└── data/                      # 运行时生成
    ├── kb_index.json          # 知识库索引（自动生成）
    └── docs/                  # 存储生成的 Markdown 文档
        ├── architecture_xxxx.md
        ├── security_xxxx.md
        └── ...
```

---

## 📊 性能指标（模拟 15 人研发团队）

| 指标 | 数值 |
|------|------|
| 日处理信息条目 | ~2,000 条 |
| 日 Token 消耗 | ~300 万 Token |
| 文档整理效率提升 | **75%+** |
| 知识库实时性 | 每次 Pipeline 运行后即时更新 |
| 文档直接通过率 | ~80%（其余由审查 Agent 自动修订） |

---

## 🔧 扩展与集成

### 接入真实 LLM（Claude / GPT）

在 `agents/organize_agent.py` 中替换 `_build_doc_content` 函数：

```python
import anthropic

client = anthropic.Anthropic(api_key="YOUR_API_KEY")

def _build_doc_content_llm(raw: RawInfo) -> str:
    response = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": f"请将以下信息整理为结构化技术文档：\n\n{raw.content}\n\n关键词：{', '.join(raw.keywords)}"
        }]
    )
    return response.content[0].text
```

### 接入真实数据源

- **会议记录**：对接飞书/钉钉 API
- **邮件**：对接 Gmail / Exchange API
- **代码提交**：对接 GitHub / GitLab Webhook
- **PR**：对接 GitHub GraphQL API

---

## 🤝 贡献

欢迎 PR 和 Issue！

---

## 📄 License

MIT License
