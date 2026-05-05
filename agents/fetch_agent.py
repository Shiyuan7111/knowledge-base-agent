"""
信息抓取 Agent
从会议记录、邮件、代码提交中扫描并提取核心信息
"""

import time
import random
from typing import List
from core.models import RawInfo
from core.display import Display, C


# ── 模拟数据源 ──────────────────────────────────────────────────────────────────
MOCK_MEETINGS = [
    {
        "name": "2024-Q1架构评审会议",
        "content": "讨论微服务拆分方案，决定将用户模块和订单模块分离部署。新增API网关层，统一鉴权。性能目标：P99延迟 < 200ms。",
        "keywords": ["微服务", "API网关", "鉴权", "性能优化"],
        "priority": "high",
    },
    {
        "name": "后端周会-2024-03-15",
        "content": "数据库连接池优化完成，QPS提升40%。Redis缓存层新增本地二级缓存，命中率从78%提升至95%。下周计划灰度发布。",
        "keywords": ["数据库", "Redis", "缓存", "灰度发布"],
        "priority": "normal",
    },
    {
        "name": "安全专项会议",
        "content": "发现XSS漏洞，已修复并部署。新增SQL注入检测中间件。要求所有接口在30天内完成安全审计。",
        "keywords": ["安全", "XSS", "SQL注入", "审计"],
        "priority": "high",
    },
    {
        "name": "产品需求评审",
        "content": "新增智能推荐模块，基于协同过滤算法。用户画像数据存储采用宽表设计，支持实时更新。预计2周内完成开发。",
        "keywords": ["推荐算法", "协同过滤", "用户画像"],
        "priority": "normal",
    },
]

MOCK_EMAILS = [
    {
        "name": "来自: tech-lead@company.com",
        "content": "关于Kafka消费者组的配置更新：partition数量从8扩展到16，消费者实例数同步调整。请各团队在本周五前完成配置更新，注意消费偏移量的迁移。",
        "keywords": ["Kafka", "消费者组", "partition", "消息队列"],
        "priority": "high",
    },
    {
        "name": "来自: devops@company.com",
        "content": "K8s集群升级至1.28版本完成。新增HPA自动扩缩容策略，基于CPU和内存双指标。Pod资源Limit调整文档已更新到Confluence。",
        "keywords": ["K8s", "HPA", "自动扩缩容", "容器"],
        "priority": "normal",
    },
    {
        "name": "来自: data-team@company.com",
        "content": "数据仓库迁移至ClickHouse完成，查询速度提升10x。旧MySQL报表库将在14天后下线，请相关团队完成数据迁移。",
        "keywords": ["ClickHouse", "数据仓库", "MySQL", "数据迁移"],
        "priority": "high",
    },
    {
        "name": "来自: qa@company.com",
        "content": "本期回归测试报告：共执行1240个用例，通过率98.7%，发现3个P2级别bug已提单。性能测试结果符合预期，接口平均响应时间87ms。",
        "keywords": ["测试", "回归测试", "性能测试", "bug"],
        "priority": "normal",
    },
]

MOCK_COMMITS = [
    {
        "name": "feat: 新增JWT刷新Token机制 [auth-service]",
        "content": "实现无感刷新Token策略。Access Token有效期缩短至15分钟，Refresh Token 7天有效期，支持单点踢出。涉及文件：AuthController, TokenService, RedisTokenStore。",
        "keywords": ["JWT", "Token", "鉴权", "安全"],
        "priority": "normal",
    },
    {
        "name": "fix: 修复订单超时未释放库存BUG [order-service]",
        "content": "根因：分布式锁超时时间设置不当导致库存未释放。修复方案：引入补偿机制+定时任务兜底。影响版本：v2.3.1-v2.3.4，已在UAT验证通过。",
        "keywords": ["BUG修复", "分布式锁", "库存", "订单"],
        "priority": "high",
    },
    {
        "name": "refactor: 用户服务重构，引入DDD领域模型 [user-service]",
        "content": "将User模块按照DDD重构：User聚合根，UserProfile值对象，UserRepository接口。去除贫血模型，业务逻辑内聚到领域层。代码覆盖率从61%提升至89%。",
        "keywords": ["DDD", "重构", "领域模型", "代码质量"],
        "priority": "normal",
    },
    {
        "name": "perf: ElasticSearch查询优化 [search-service]",
        "content": "优化商品搜索DSL，引入function_score+filter缓存。P99从850ms降至120ms，CPU使用率下降35%。新增慢查询日志告警（>500ms自动告警）。",
        "keywords": ["ElasticSearch", "性能优化", "搜索", "监控"],
        "priority": "normal",
    },
    {
        "name": "docs: 更新API接口文档 [gateway]",
        "content": "同步更新Swagger文档至最新版本，新增15个接口说明，修正8处参数描述错误。新增接口限流规则说明和错误码对照表。",
        "keywords": ["API文档", "Swagger", "接口规范"],
        "priority": "low",
    },
]

MOCK_PRS = [
    {
        "name": "PR#1024: 引入Sentinel流量控制框架",
        "content": "集成Alibaba Sentinel，配置熔断降级规则。关键接口QPS限制：/api/order 500/s，/api/search 1000/s。新增Dashboard监控面板，可实时调整规则。",
        "keywords": ["Sentinel", "熔断", "降级", "限流"],
        "priority": "high",
    },
    {
        "name": "PR#1031: 接入SkyWalking链路追踪",
        "content": "全链路追踪接入完成，覆盖8个核心服务。新增自定义Span标签：用户ID、订单ID、商品ID。TraceID透传至前端，方便问题排查。",
        "keywords": ["链路追踪", "SkyWalking", "可观测性", "监控"],
        "priority": "normal",
    },
]


class FetchAgent:
    """信息抓取 Agent"""

    NAME = "抓取Agent"

    def __init__(self, display: Display):
        self.display = display

    async def run(self) -> List[RawInfo]:
        d = self.display
        d.section("开始扫描信息源", self.NAME)

        sources = [
            ("📅 会议记录", MOCK_MEETINGS, "meeting"),
            ("📧 邮件",     MOCK_EMAILS,   "email"),
            ("💻 代码提交", MOCK_COMMITS,  "commit"),
            ("🔀 Pull Request", MOCK_PRS,  "pr"),
        ]

        all_items: List[RawInfo] = []

        for icon_label, data, source_type in sources:
            d.thinking(self.NAME, f"扫描{icon_label}", steps=3, base_delay=0.4)
            d.log(f"扫描 {icon_label}  共发现 {len(data)} 条信息", self.NAME, "info")

            for i, item in enumerate(data):
                time.sleep(0.05)
                raw = RawInfo(
                    source_type=source_type,
                    source_name=item["name"],
                    content=item["content"],
                    keywords=item["keywords"],
                    priority=item["priority"],
                )
                all_items.append(raw)
                d.progress_bar(i + 1, len(data), self.NAME, item["name"][:40])

            d.log(f"{icon_label} 扫描完毕  ✓", self.NAME, "success", delay=0)

        print()
        d.log(f"信息抓取完成  总计 {len(all_items)} 条原始信息", self.NAME, "success")

        high = sum(1 for x in all_items if x.priority == "high")
        d.log(f"其中高优先级 {high} 条  普通优先级 {len(all_items)-high} 条", self.NAME, "data")

        return all_items
