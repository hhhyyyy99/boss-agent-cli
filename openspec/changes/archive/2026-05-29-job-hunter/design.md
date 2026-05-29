## Context

boss-agent-cli 已提供 BOSS 直聘的完整 CLI 能力（搜索、投递、沟通、AI 评分、日报），且拥有 Bridge 基础设施（Chrome 扩展 + daemon）作为真实浏览器通道。用户需要在这些原子能力之上构建完整的自动化求职流程，而非手动逐条执行命令。

job-hunter 是一个独立 Python 项目，通过 subprocess 调用 `boss` CLI，自身不实现任何平台交互逻辑。

## Goals / Non-Goals

**Goals:**
- 每日自动执行搜索 → 评分 → 投递全流程
- 持续轮询并自动回复已沟通岗位的 HR 消息
- 每日生成 Markdown 日报供用户审核
- 检测面试倾向时切换为通知模式
- 隐私数据在发送 LLM 前脱敏
- 用户可通过日报和配置文件反馈纠正系统行为

**Non-Goals:**
- 不修改 boss-agent-cli（仅依赖其 CLI 接口，需要的新命令通过在 boss-agent-cli 仓库独立 PR 实现）
- 不支持多个 BOSS 账号
- 不提供 Web UI 或 GUI
- 不处理招聘者（HR）侧场景

## Decisions

### D1: 独立项目，subprocess 调用 boss CLI

**选择**: job-hunter 为独立 Python 项目，所有平台操作通过 `subprocess.run("boss", ...)` 执行，解析 stdout JSON 信封。

**备选**: 内嵌为 boss-agent-cli 的插件/子命令。拒绝理由：boss-agent-cli 定位为低风险本地辅助工具，自动化求职则属于高风险场景，混在一起会污染项目的合规边界和用户认知。

### D2: Bridge 作为消息发送通道

**选择**: 新增的 `boss reply` 命令通过 Bridge → Chrome 扩展 → 用户真实浏览器发送消息。现有的 `boss apply`/`boss greet` 保持不变，走 browser channel（patchright headless）。

**理由**: reply 是 net-new 命令，从一开始就应该用抗风控最强的通道。apply/greet 已在 browser channel 稳定运行，改通道代价大且非紧急。长期看可逐步将 apply/greet 也迁移到 Bridge，但不是 V1 范围。

**影响**: `boss reply` 依赖 Bridge daemon 在线 + Chrome 扩展已连接。Bridge 不在线时消息入 pending 队列等待恢复。

### D3: 事件驱动调度而非 cron 定时

**选择**: 调度逻辑监听 Bridge 连接状态 + 时间条件，而非固定 cron。

**理由**: 写操作依赖 Bridge，强制固定时间执行在 Bridge 不在线时会静默失败。事件驱动确保 Bridge 在线时立即执行，用户打开电脑就自动跑。

### D4: AI 评分用职位详情而非摘要

**选择**: L2 AI 评分阶段先调 `boss detail` 获取完整 JD，再调 `boss ai analyze-jd` 做语义匹配。

**理由**: watch 返回的摘要只有技能标签和薪资等结构化字段，缺失岗位职责描述，无法支撑有效的语义匹配。L1 规则粗筛阶段用摘要即可（城市/薪资/经验/学历）。

### D5: 默认复用 boss ai config，可选覆盖

**选择**: AI 配置默认走 `boss ai config` 的配置。用户不需要重复配置 API key 和 base URL。如需按任务区分模型，可在 job-hunter config.yaml 中覆盖。

**理由**: 零额外配置门槛。`boss ai` 已支持 OpenAI / DeepSeek / Moonshot / Qwen / Zhipu / SiliconFlow / OpenRouter / Custom。

### D6: 三层跟进响应策略

**选择**: `auto_reply`（自动回复常态消息）、`notify_user`（日报中提示，不自动回复）、`urgent_notify`（立即通知）三级响应。

**auto_reply 适用**: HR 寒暄、确认基本信息、询问简历已有内容、过渡确认消息。
**notify_user 适用**: 面试邀请、薪资试探、敏感问题、AI 不确定。
**urgent_notify 适用**: 明确面试时间地点、offer、对方要求电话沟通。

### D7: 对话深度越深越保守

**选择**: 轮次 ≤3 正常 auto_reply，轮次 4-5 阈值更高（confidence > 0.85），轮次 ≥6 完全退出自动模式仅 notify_user。

**理由**: 对话越深入越接近谈判阶段，每句话传递的信号需要人的判断力。超过阈值后系统仅生成草稿和分析，不自动发送。

### D8: 同公司投递限制

**选择**: 同一公司 7 天内最多投递 N 个岗位（默认 N=2），超出只保留匹配分最高的。

**理由**: 同一个人向同一公司多个岗位投递，在 HR 端可见且显得异常。

### D9: 隐私脱敏默认开启

**选择**: 简历和聊天记录在发送 LLM 前，将姓名、手机、邮箱、微信等 PII 字段替换为占位符。生成的回复草稿中还原占位符。

**理由**: 用户可能使用外部 LLM API（OpenAI 等），数据不会离开机器学习服务提供商的服务器。脱敏确保即使传输过程中被截获也不泄露可关联的个人身份信息。

## Risks / Trade-offs

- **[Bridge 离线时写操作暂停]** → pending 队列缓存，Bridge 重连后自动补执行。日报提醒用户。
- **[BOSS 平台限流/风控]** → 限流器（每日上限、间隔随机），达到平台上限自动停止。风控异常时立即停止所有写操作并通知用户。
- **[AI 误判导致不当回复]** → 三级响应策略降低风险，面试/薪资等场景不自动回复。用户可通过日报 [x] 反馈修正。
- **[登录态过期]** → 每天健康检查，过期时通过 Bridge 从 Chrome 提取登录态自动续期。双重过期（Chrome 也过期）时通知用户手动登录。
- **[BOSS API 变更]** → job-hunter 不直接调 API，依赖 boss-agent-cli 的 CLI 接口。API 变更由 boss-agent-cli 适配，job-hunter 仅需更新依赖版本。
- **[BOSS 聊天发送 API 未发现]** → 1.1 为调研任务，如果 API 找不到或加了签名验证无法调用，降级为 Bridge DOM 操作发送（BridgeClient.evaluate 操作聊天输入框和发送按钮）。
- **[长期运行的资源泄露]** → systemd 管理 daemon 生命周期，Restart=on-failure 守护。Chrome 进程残留通过超时清理。
