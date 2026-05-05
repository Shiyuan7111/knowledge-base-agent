# 【变更记录】feat: 新增JWT刷新Token机制 [auth-service]

**分类：** security  
**摘要：** 实现无感刷新Token策略。Access Token有效期缩短至15分钟，Refresh Token 7天有效期，支持单点踢出。涉及文件：AuthController, TokenService, R...  
**标签：** JWT, Token, 鉴权, 安全, 安全规范  
**创建时间：** 2026-05-05 14:19  

---

## 变更背景
实现无感刷新Token策略。Access Token有效期缩短至15分钟，Refresh Token 7天有效期，支持单点踢出。涉及文件：AuthControl...

## 技术方案
实现无感刷新Token策略。Access Token有效期缩短至15分钟，Refresh Token 7天有效期，支持单点踢出。涉及文件：AuthController, TokenService, RedisTokenStore。

## 影响评估
关键词：JWT, Token, 鉴权, 安全
优先级：🟡 普通

## 回滚方案
来源：COMMIT · feat: 新增JWT刷新Token机制 [auth-service]
记录时间：2026-05-05 14:19
