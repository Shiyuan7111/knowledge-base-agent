# 【变更记录】perf: ElasticSearch查询优化 [search-service]

**分类：** performance  
**摘要：** 优化商品搜索DSL，引入function_score+filter缓存。P99从850ms降至120ms，CPU使用率下降35%。新增慢查询日志告警（>500ms自动告警）。  
**标签：** ElasticSearch, 性能优化, 搜索, 监控, 性能优化  
**创建时间：** 2026-05-05 14:19  

---

## 变更背景
优化商品搜索DSL，引入function_score+filter缓存。P99从850ms降至120ms，CPU使用率下降35%。新增慢查询日志告警（>500m...

## 技术方案
优化商品搜索DSL，引入function_score+filter缓存。P99从850ms降至120ms，CPU使用率下降35%。新增慢查询日志告警（>500ms自动告警）。

## 影响评估
关键词：ElasticSearch, 性能优化, 搜索, 监控
优先级：🟡 普通

## 回滚方案
来源：COMMIT · perf: ElasticSearch查询优化 [search-service]
记录时间：2026-05-05 14:19
