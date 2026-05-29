## 1. boss-agent-cli 能力补充

- [x] 1.1 发现 BOSS 直聘聊天消息发送 API 端点，添加到 boss.yaml（若不可行，降级为 Bridge DOM 操作方案）
- [x] 1.2 在 BossClient 中实现 send_message() 方法，走 Bridge 通道（BridgeClient.fetch_json 代理 API 调用）
- [x] 1.3 在 Platform 基类中新增 send_message() 抽象方法
- [x] 1.4 实现 boss reply 命令（参数：security_id, --message，内部通过 friend_list 查询 gid）
- [x] 1.5 实现 boss login --bridge 命令（从 Bridge 提取 Chrome 登录态）
- [x] 1.6 在 BossPlatform 中委托实现 send_message() 和 login_bridge()
- [x] 1.7 为 reply 和 login --bridge 添加合规门控

## 2. job-hunter 项目初始化

- [x] 2.1 创建项目骨架：pyproject.toml、src/job_hunter/ 目录结构
- [x] 2.2 实现配置系统：config.yaml 加载、默认值、校验
- [x] 2.3 实现 CLI 入口：job-hunter start/stop/status/run 命令
- [x] 2.4 创建 SQLite 状态数据库 schema（候选池、投递记录、会话状态、反馈）

## 3. 调度器

- [x] 3.1 实现 Bridge 连接状态监听（轮询 daemon /status 端点）
- [x] 3.2 实现每日执行标记检查（是否已完成今日任务）
- [x] 3.3 实现触发逻辑：Bridge 在线 + 到时间 + 今日未执行 → 启动 pipeline
- [x] 3.4 实现健康检查：Bridge 状态、登录态、AI 服务、磁盘空间
- [x] 3.5 实现登录态自动续期（过期时通过 Bridge 提取 Cookie）
- [x] 3.6 实现 systemd user service 配置文件（开机自启 + 崩溃重启）

## 4. 岗位匹配与评分

- [x] 4.1 实现 preset 遍历和 watch 结果收集（subprocess 调 boss watch run）
- [x] 4.2 实现跨 preset 去重（security_id + job_id 唯一键）
- [x] 4.3 实现 L1 规则粗筛过滤器（城市、薪资、学历、公司黑名单）
- [x] 4.4 实现 JD 详情获取与缓存（boss detail + 本地文件缓存）
- [x] 4.5 实现 AI 评分调用（boss ai analyze-jd，解析 match_score）
- [x] 4.6 实现全局排序（匹配分 + 新鲜度 + Boss 活跃度 + 公司偏好）
- [x] 4.7 实现候选池管理（pending/expired 状态流转，7 天过期）

## 5. 自动投递

- [x] 5.1 实现投递队列（全局排序后取 top N）
- [x] 5.2 实现每日配额限制（用户配置上限、平台 RATE_LIMITED 熔断）
- [x] 5.3 实现投递间隔随机化（可配置范围）
- [x] 5.4 实现同公司 7 天内投递上限（默认 2 个）
- [x] 5.5 实现已投递去重（本地记录 + ALREADY_APPLIED 错误码）
- [x] 5.6 实现投递结果记录（成功/失败/跳过，写入状态库）

## 6. 对话跟踪与自动回复

- [x] 6.1 实现轮询循环（每 N 分钟调 boss chat，检测 unread > 0）
- [x] 6.2 实现工作时间窗口控制（默认 09:00-21:00）
- [x] 6.3 实现完整聊天记录获取（boss chatmsg + 上下文）
- [x] 6.4 实现 AI 意图分析调用（boss ai reply + boss ai chat-coach）
- [x] 6.5 实现三级响应路由（auto_reply / notify_user / urgent_notify）
- [x] 6.6 实现面试意图检测与关键词匹配
- [x] 6.7 实现自动回复发送（boss reply via Bridge，含失败重试）
- [x] 6.8 实现 Bridge 离线时的 pending 队列（重连后补发）
- [x] 6.9 实现对话深度管理（轮次计数、阈值调整、深度退出自动）
- [x] 6.10 实现上下文摘要压缩（8+ 轮使用 AI 摘要替代全文）
- [x] 6.11 实现会话状态文件持久化（~/.boss-agent/job-hunter/conversations/）

## 7. 面试生命周期

- [x] 7.1 实现面试检测时 stage 切换（chatting → interview_scheduled）
- [x] 7.2 实现面试元数据提取（时间、地点、面试官、轮次）
- [x] 7.3 实现面试前提醒（提前 N 天 + 当天，日报高亮）
- [x] 7.4 实现面试准备材料生成（boss ai interview-prep）
- [x] 7.5 实现面试后跟进建议（感谢信草稿、追问时机、凉了标记）

## 8. 隐私保护

- [x] 8.1 实现简历 PII 字段脱敏（姓名、手机、邮箱、微信、年龄）
- [x] 8.2 实现聊天记录通用 PII 正则脱敏（手机号、邮箱、微信号）
- [x] 8.3 实现回复草稿占位符还原（[姓名] → 真实姓名）
- [x] 8.4 实现本地模型端点支持（配置 local_model_endpoint 后绕过外部 API）
- [x] 8.5 实现隐私配置开关与日报提醒

## 9. 日报生成

- [x] 9.1 实现日报数据结构组装（概览指标、投递列表、跟进列表、面试列表）
- [x] 9.2 实现 Markdown 渲染（含中文表格、emoji 状态标识、复选框标记）
- [x] 9.3 实现日报文件写入（日期命名、输出目录）
- [x] 9.4 实现系统健康状态表（Bridge、登录态、AI 服务、配额、执行状态）
- [x] 9.5 实现 AI 草稿嵌入（回复草稿、跟进文案、感谢信）

## 10. 用户反馈闭环

- [x] 10.1 实现日报反馈标记解析（读取前一天日报中的 [x] 标记）
- [x] 10.2 实现配置文件规则加载（公司黑/白名单、行业排除、薪资底线）
- [x] 10.3 实现反馈数据持久化（feedback.json）
- [x] 10.4 实现反馈注入 AI prompt（历史跳过记录、回复纠正记录作为 few-shot 上下文）

## 11. 集成与测试

- [x] 11.1 实现主 pipeline 串联（scheduler → matcher → applier → tracker → reporter）
- [x] 11.2 实现双循环协调（每日 pipeline 与对话轮询并发运行，apply 期间的消息排队处理）
- [x] 11.3 实现错误恢复（单步失败不中断流程，错误记录到日报）
- [x] 11.4 实现日志系统（按日滚动、可配置级别）
- [x] 11.5 端到端集成测试（mock boss CLI 输出）
- [x] 11.6 配置文件示例与文档（config.example.yaml + README）
- [x] 11.7 DOM 降级方案实现（API 发送不可用时，通过 BridgeClient.evaluate 操作聊天 DOM 发送消息）
