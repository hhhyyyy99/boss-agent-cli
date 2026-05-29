## Why

BOSS 直聘求职流程涉及搜索、筛选、投递、跟进、面试等多个环节，手动处理耗时且容易遗漏。boss-agent-cli 已提供所有底层原子能力（搜索、投递、沟通、AI 评分、日报），但缺少编排层将这些能力串联为完整的自动化流程。job-hunter 填补这个空白。

## What Changes

- 新增独立项目 `job-hunter`，基于 boss-agent-cli 的自动化求职编排引擎
- 每日自动执行：搜索新岗位 → 规则粗筛 → AI 语义评分 → 按分排序 → 自动投递
- 持续跟进已沟通岗位：轮询检测 HR 新消息 → AI 分析意图 → 自动回复或通知用户
- 每日生成 Markdown 日报，包含投递记录、跟进状态、面试安排、AI 草稿
- 检测到面试倾向自动切换为通知模式，停止自动回复
- 隐私数据在发送 LLM 前自动脱敏
- boss-agent-cli 侧补充 `boss reply` 命令（发送消息到已有会话）和 `boss login --bridge` 命令（从 Bridge 提取登录态）

## Capabilities

### New Capabilities

- `scheduler`: Bridge 状态感知的事件驱动调度，在 Bridge 在线且到点时触发每日任务
- `job-matcher`: L1 规则粗筛 + L2 AI 语义评分，全局跨 preset 排序，配额分配
- `auto-applier`: 按评分排序自动投递，支持限流、同公司上限、平台限流检测
- `conversation-tracker`: 轮询检测沟通状态，三级响应（auto_reply / notify_user / urgent），对话深度管理
- `daily-reporter`: 每日 Markdown 日报生成，含投递记录、跟进状态、面试安排、AI 草稿、系统健康状态
- `privacy-guard`: 简历和聊天记录在发送 LLM 前自动脱敏，PII 字段替换为占位符
- `feedback-loop`: 用户在日报中 [x] 标记 + 配置文件事前规则，反馈注入 AI prompt 决策上下文

### Modified Capabilities

- `boss-reply`: boss-agent-cli 新增 `reply` 命令，支持向已有会话发送消息（Bridge 通道）
- `boss-bridge-login`: boss-agent-cli 新增 `login --bridge` 命令，从 Bridge 连接的 Chrome 提取登录态

## Impact

- 新增仓库 `job-hunter`，通过 subprocess 调用 `boss` CLI
- 依赖 boss-agent-cli 版本 ≥ 包含 `reply` 和 `login --bridge` 命令的版本
- 依赖 Bridge daemon + Chrome 扩展（boss-agent-cli 已有基础设施）
- 用户需关闭 boss-agent-cli 的 `low_risk_mode`
- 用户需配置 `boss ai config` 以启用 AI 评分和回复生成
- 数据目录：`~/.boss-agent/job-hunter/`（状态库、日报、会话上下文）
