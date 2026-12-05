# Fork 设计分歧 · Design Divergence

> 本文档记录 `DogTwoMey/MaiBot` 相对 `Mai-with-u/MaiBot` 在**业务/代码层面**的长期设计分歧。
> 工程/部署层面的差异见 [`deployment.md §0`](deployment.md#0-本-fork-相对-upstream-的改动-工程层)。
>
> **读者**：
> - 在本 fork 上做二次开发的人 — 了解哪些模块不能假设跟上游一致
> - 处理 upstream 合并的人 — 每次 sync 前先扫此文档，避免主动改造被 upstream 的新提交静默撤销
> - 向 upstream 贡献 PR 的人 — 判断哪些改动是"公共收益"可回传，哪些是 fork 专属不适合上游

---

## 2026-12-04 分叉收敛与多模态插件化整理

在不引入主体结构性分叉的前提下，清理历史遗留补丁与死模块，将多模态协同收敛至插件层：

- `src/A_memorix/core/utils/summary_importer.py`：移除破坏 URL 的 fork 私有 JSON 抢救补丁，恢复与 upstream 完全一致。
- 删除无引用死模块：`src/maisaka/buffer_reviewer/`、`src/maisaka/planner_interrupt_policy.py`、`src/maisaka/builtin_tool/query_person_info.py` 及废弃插件 `local_offline-message-review`。
- `src/chat/replyer/maisaka_generator_base.py` 与三语 `maisaka_replyer.prompt`：将 `{long_term_memory_block}` 从 `system_prompt` 移至历史消息后注入，消除每轮破坏 KV Cache 前缀的问题。
- `src/common/utils/path_utils.py`：改用 `get_instance_root()` 感知 `MAIBOT_INSTANCE_DIR`；`src/services/memory_flow_service.py` 同步计数查询放入 `asyncio.to_thread`，并以独立 `_last_idle_scan_at` 防止高活跃会话饿死安静私聊的空闲摘要。
- 重新执行 D4（移除 `_log_prompt_cache_usage`）；`openai_client.py` 放宽 Qwen-Omni 识别并支持 `extra_params["audio_prompt"]`；`apisource/_common.py` 与 `scripts/sync_upstream.py` 对齐最新字段与实例目录。

## 2026-09-23 upstream dev 同步基线

合并 `refs/remotes/upstream/dev` 的 `4117691c0`，接纳回复压缩合并时保留分隔符、统计查询列投影和图片记忆启动核对异步化修复。

- 图片资产核对遵循上游取消与资源释放顺序，避免阻塞主循环和插件握手。
- 保留 fork 的回复纠正引用、供应商路由和双实例认证；实例配置、人设和本地部署修改独立维护。

## 2026-09-20 upstream dev 同步基线

合并 `refs/remotes/upstream/dev` 的 `3a791cde8`，接纳记忆时间线批量查询、原生图片嵌入协议、模型分时计价、思考格式和可选复古回复模板。

- WebUI 阻塞接口采用上游同步执行方式，保留按端口隔离的登录 Cookie；插件版本列表也使用实例 Cookie。
- 回复生成器同时保留 fork 的供应商路由和上游复古模板；现有角色模板、模型参数与服务配置独立维护。
- 保留本地 Qwen 温度与模型池，新增分时计价字段；配置版本跟随上游 `8.14.47` / `1.17.11`。

## 2026-09-17 upstream dev 同步基线

合并 `refs/remotes/upstream/dev` 的 `582266b87`：引入图片记忆、长期记忆导入导出和管理界面、插件发布版本选择及上下文用量显示。

- 保留 fork 的回复供应商路由、Qwen/BaiLian 模型配置、强制回复策略与摘要 JSON 解析修复。
- 摘要使用上游的中英日外部模板，其中已包含增量提取、用户事实边界和图片证据校验约束。
- 配置模板版本更新到 `8.14.43`；已有模型与实例配置独立保留，图片嵌入模型默认不指定。
- 内置适配器和插件管理模块声明支持宿主 `1.3.0`；第三方插件仍需各自确认兼容范围。
- 合并验证修正嵌入模型确认按钮调用、补齐摘要元数据，并对齐记忆来源、时间线和旧插件清单迁移的回归预期。

## 2026-06-22 upstream 同步基线

本次同步依次合并：

- `refs/remotes/upstream/main`：`ca4b0720`
- `refs/remotes/upstream/dev`：`2193a39d`

已采用 dev 的 Maisaka 新控制模式、思考阶段工具调用、表达向量选取、行为/黑话学习重构、v31 数据库迁移，以及对应的 WebUI 和多语言 prompt 更新。冲突处理仍保留以下 fork 约束：

- D3：被 @ 或明确提及时，低 `talk_value` 场景仍可强制唤醒；与新模式策略并存。
- D4：不恢复 `_log_prompt_cache_usage` 的 INFO 日志。
- D5：发送 LLM 请求前继续执行 tool result 邻接整理和孤儿 tool call 裁剪。
- D7：`chat.talk_value_rules` 继续使用 `ChatTalkValueRulesVisualHook`。
- 数据库 schema 使用 v31，配置模板版本使用 `8.14.11`。

`src/A_memorix/core/` 的向量存储和摘要导入改动来自 MaiBot upstream dev，而非 fork 本地补丁；后续同步时仍需确认这些实现已与 A_Memorix `MaiBot_branch` 对齐。

---

## 🗂 索引

| 编号 | 分歧点 | 涉及模块 | 状态 |
|---|---|---|---|
| [D1](#d1-后端存储路径抽象pathutils) | 后端存储路径抽象 (path_utils) | `src/common/utils/path_utils.py` + 使用点 | 已落地 |
| [D2](#d2-webui-静态资源源) | WebUI 静态资源源（本地 dist only） | `src/webui/app.py` | 已落地 |
| [D3](#d3-提及--talk_value-低频时保活) | @/mention 在 talk_value 低时的保活 | `src/maisaka/runtime.py` | 已落地 |
| [D4](#d4-kv-cache-命中率日志revert) | KV cache 命中率日志 (长期 revert) | `src/maisaka/chat_loop_service.py` | ⚠️ 每次 sync 都会被撤销 |
| [D5](#d5-孤儿-tool-call-运行时兜底) | 孤儿 tool_call 的运行时兜底 | `src/maisaka/chat_loop_service.py` + `context/history.py` | 已落地 |
| [D6](#d6-talk_value-精度) | `talk_value` 配置精度 0.01 | `src/config/official_configs.py` | 已落地 |
| [D7](#d7-group-chat-rules-可视化-hook) | Talk Value Rules 可视化 Hook | `dashboard/src/routes/config/bot/hooks/` | 已落地 |
| [D8](#d8-apisource-切换与计费模板) | APISource 切换脚本与计费模板 | `apisource/` | 已落地 |
| [D9](#d9-插件-v1v2-manifest-兼容层) | 插件 v1→v2 manifest 兼容层 | `src/plugin_runtime/manifest_compat/` | 已落地 |
| [D10](#d10-deepseek-v4-flash-payload-补丁) | DeepSeek v4-flash payload 修复 | `src/llm_models/` | 已落地 |
| [D11](#d11-bot-级-user-id-感知) | Bot 级 user_id 感知（同 id 不同名问题） | `src/maisaka/runtime.py` | 已落地 |
| [D12](#d12-启发自-fork-但上游已官方支持的项) | 启发自 fork、但上游已官方支持的项 | 多处 | 合并时需转用上游方案 |
| [D13](#d13-已收敛的表达与黑话学习开关修复) | 已收敛的表达与黑话学习开关修复 | `src/maisaka/runtime.py` | 已转用 upstream 拆分方案 |
| [D14](#d14-德蕾琪娜自我视觉识别插件分支) | 德蕾琪娜自我视觉识别插件分支 | `plugins/DogTwoMey_self-identity-embedding-plugin/` | 已迁入独立插件（旧分支停用） |
| [D15](#d15-消息合批静默窗口与最大等待上限) | 消息合批静默窗口与最大等待上限 | `src/maisaka/runtime.py` + `ChatReplyTimingConfig` | 已落地 |

---

## D1: 后端存储路径抽象（path_utils）

**起因**：上游在 `data/emoji/<hash>.jpg` 这类路径上采取"绝对路径入库"的策略，数据库里存的是 `D:\Toy\MaiBot\data\emoji\xxx.jpg`。这让数据**不能跨机器/容器/CWD 迁移** —— 换一台机器就必须批量改数据库。

**fork 方案**：新建 [`src/common/utils/path_utils.py`](../../src/common/utils/path_utils.py)：

- `to_stored_path(absolute_path) -> str`：入库前基于 `get_instance_root()` 替换为实例相对路径（`data/emoji/xxx.jpg`），兼容 `MAIBOT_INSTANCE_DIR` 多实例隔离
- `resolve_stored_path(stored_path) -> Path`：读取时按当前实例根解析回绝对路径

**接入点**：当前直接接入集中在 [`src/common/utils/utils_file.py`](../../src/common/utils/utils_file.py)，二进制文件写入时调用 `to_stored_path`，读取时调用 `resolve_stored_path`；图片和表情包模块通过该公共文件接口间接使用路径抽象。

**⚠️ 合并风险**：upstream 周期性会独立改 emoji 相关的路径计算（如修正 `PROJECT_ROOT` 的 parent 链、新增 `_resolve_existing_emoji_path` 本地 helper）。自动合并会**留下两套机制共存**，需要在每次 sync 后手工巡检 `emoji_system/emoji_manager.py` 是否还有 `Path(raw).absolute().resolve()` 之类绕过 path_utils 的调用。

---

## D2: WebUI 静态资源源

**起因**：上游的 `src/webui/app.py::_resolve_static_path` 默认走 `maibot-dashboard` pip 包（发行版策略），本地仓库的 `dashboard/dist` 被注释掉。本 fork 的工作流是**必须在本地 build dashboard**（新 UI 在 dev 分支跑，而不是等官方包发版）。

**fork 方案**：彻底改写 `_resolve_static_path`：
```python
def _resolve_static_path() -> Path | None:
    # 仅使用仓库本地 dashboard/dist（由 pnpm build 产出），不再回退到 maibot-dashboard pip 包。
    base_dir = _get_project_root()
    static_path = base_dir / "dashboard" / "dist"
    if static_path.is_dir() and (static_path / "index.html").exists():
        return static_path
    return None
```

**同时清理**：
- 删除 `_DASHBOARD_PACKAGE_NAME` / `_MANUAL_INSTALL_COMMAND` 常量
- 删除 3 处"`pip install maibot-dashboard`"warning（与本 fork 策略相悖，会误导用户）

**⚠️ 合并风险**：upstream 已在后期官方支持通过 `MAIBOT_WEBUI_USE_LOCAL_DASHBOARD` 环境变量切换本地 dist。合并时建议改方案：**采 upstream 框架但默认 `True`**，这样同时兼容"不想 build 的人显式关掉走 pip 包"。

---

## D3: 提及 @ 在 talk_value 低频时的保活

**起因**：上游 `talk_value` 机制把主动发言概率拉到很低（例如 0.03）时，@ bot 的消息进入 Heart Flow 后会受 `trigger_threshold` 和历史回复延迟影响——**首次 @ 可能等几十秒才被处理，甚至永远不被处理**。

**fork 方案**：在 [`src/maisaka/runtime.py`](../../src/maisaka/runtime.py) 新增 `_force_next_timing_continue` 状态机：
- 被 @ / 显式提及 → `_arm_force_next_timing_continue(reason)` 预置 flag
- `_schedule_message_turn_if_needed` 首先检查 flag，直接唤醒消息轮；**绕过** trigger threshold 和延迟限制
- Timing Gate 调用时 `_consume_force_next_timing_continue_reason()` 消费 flag，视为 `continue`

**与 upstream 的协作**：upstream 在 `d32be474 / 500d5c11` 里给 Timing Gate 加了"非法工具重试 → no_reply"兜底。两套路径**完全正交**——fork 的短路发生在 Gate 调用**之前**，upstream 的兜底发生在 Gate 内部。合并时保持两者并存。

---

## D4: KV cache 命中率日志（**长期 revert**）

**起因**：upstream 在 `src/maisaka/chat_loop_service.py` 里加了 `_log_prompt_cache_usage` 静态方法和对应调用，每次 LLM 请求后打印 `Maisaka KV cache usage - hit_rate=X%` 一行 INFO。这在聊天高峰期会严重刷屏，信息噪声价值低于实用价值。

**fork 决策**：永久性删除方法定义 + 调用点（commit `eea6c6ef` 首次 revert）。

**⚠️ 这是 sync 过程中最容易被静默撤销的修改**：
- upstream 没把它删，每次上游有 `chat_loop_service.py` 改动时，auto-merge 会**把 `_log_prompt_cache_usage` 再次拉回来**
- 历史上已经发生过两次：首次 merge 后忘记再次 revert，下次才发现；第二次在 dry-run 期间确认存在
- **每次合并后必做检查**：
  ```bash
  grep -n "_log_prompt_cache_usage" src/maisaka/chat_loop_service.py
  ```
  **应返回空**。若有命中，手动删除方法定义（~26 行）和调用点（~6 行）。

---

## D5: 孤儿 tool_call 的运行时兜底

**起因**：OpenAI / 阿里云严格要求每个 `assistant.tool_calls` 必须有后续 `role=tool` 响应，否则 400 `tool_call_ids did not have response messages`。MaiBot 在上下文裁剪 / 打断 / 超时 / reply 工具后插入 bot 发言等路径都可能留下孤儿 tool_call。

**fork 方案**：在 `chat_loop_service.py` 发送前兜底：
1. `_enforce_tool_result_adjacency(messages)` — 把散落的 `role=tool` 响应重排紧贴各自的 assistant
2. `_prune_orphan_tool_calls(messages)` — 清除没有响应的 tool_call
3. [`src/maisaka/context/history.py::normalize_tool_result_order`](../../src/maisaka/context/history.py) — 历史入上下文时同步做一次排序

**设计理念**：
- 运行时兜底 ≠ 上游缺失。upstream 倾向于"发生时修业务上游路径"，fork 倾向于"在调用 LLM 前绝对保证格式正确"——兜底是**最后一道防线**
- 与 upstream 新引入的 `drop_leading_orphan_tool_results`、`sync_discovered_deferred_tools_with_context` 等没有冲突

---

## D6: `talk_value` 配置精度

**起因**：上游默认 `step: 0.1`，对本 fork 常用的 `0.01 / 0.03 / 0.05` 低频场景不够细。

**fork 方案**：[`src/config/official_configs.py`](../../src/config/official_configs.py) L170-177 中将 `ChatConfig.talk_value` 的 `json_schema_extra.step` 改为 `0.01`，文档字符串也加了"精度 0.01"。

**影响**：dashboard 的 slider 可以精调到 0.01。

---

## D7: Talk Value Rules 可视化 Hook

**起因**：上游的 `ChatTalkValueRulesHook` 是一个 JSON 纯文本编辑器。本 fork 添加了一个可视化版 [`TalkValueRulesVisualHook.tsx`](../../dashboard/src/routes/config/bot/hooks/TalkValueRulesVisualHook.tsx)（320 行），用图形化方式编辑群聊 talk_value 规则。

**接入**：[`dashboard/src/routes/config/bot.tsx`](../../dashboard/src/routes/config/bot.tsx) 中 `ChatTalkValueRulesHook` → `ChatTalkValueRulesVisualHook`。

**⚠️ 合并风险**：每次 upstream 在 `bot.tsx` 里增删 hook 导入 / hook 列表，auto-merge 很可能把 Visual Hook 替换回去。合并后检查：
```bash
grep -n "ChatTalkValueRulesVisualHook\|ChatTalkValueRulesHook" dashboard/src/routes/config/bot.tsx
```
应只见 Visual，不见 `ChatTalkValueRulesHook`。

---

## D8: APISource 切换与计费模板

**起因**：上游的 `model_config.toml` 是一锅端的文件，切换 LLM 供应商（Aliyun / DeepSeek / 自建）需要手工编辑；计费配置没有按"档位"组织的模板。

**fork 方案**：[`apisource/`](../../apisource/) 目录：
- `apisource/_common.py` / `apisource/manage.py` — 供应商切换主调度
- `apisource/aliyun/{provider.py, manage.py, tiers/*.toml, response_cn_*.json}` — 阿里云百炼
- `apisource/deepseek/{provider.py, models.toml}` — DeepSeek

使用：
```bash
uv run python apisource/manage.py --provider deepseek --tier high --apply
```

**为什么不上游化**：apisource 目录内容包含各家供应商的私有 API 契约细节、计费价格（会变动），作为工程层维护更合适。

---

## D9: 插件 v1→v2 manifest 兼容层

**起因**：upstream 在 plugin runtime 做了 manifest v1 → v2 的迁移，但没提供兼容层——旧插件直接不能加载。本 fork 的自写插件有些还是 v1 格式。

**fork 方案**：[`src/plugin_runtime/manifest_compat/`](../../src/plugin_runtime/manifest_compat/) 4 个文件（920+ 行）+ [`scripts/migrate_plugin_manifests.py`](../../scripts/migrate_plugin_manifests.py) 迁移工具。

- `base.py` / `registry.py` — v1/v2 manifest 的基础抽象和注册
- `v1_to_v2.py` — 自动转换逻辑

**合并策略**：upstream 自己对 plugin_runtime 有改动时，检查 `capabilities/` 和 `runner/` 下是否有 signature 变动影响 `manifest_compat`。

---

## D10: DeepSeek v4-flash payload 修复

**起因**：main 的 `ce232b39` + `6ef70171` 修复了两个 DeepSeek 问题：
- `utils` 调用 deepseek-v4-flash 时 payload 报错
- deepseek-v4-flash 的 payload 里某些字段需要特判

**fork 方案**：在 [`src/llm_models/utils.py`](../../src/llm_models/utils.py) 和 [`src/llm_models/model_client/openai_client.py`](../../src/llm_models/model_client/openai_client.py) 里添加模型名匹配分支。

**是否要上游化**：这些是供应商私有兼容层，可以尝试推给 upstream，但 upstream 未必维护 `deepseek-v4-flash` 的 full support。保持 fork 本地。

---

## D11: Bot 级 user_id 感知

**起因**：同一个 user_id 在不同时段的昵称可能不同（改名），上游只按昵称 + 群卡片识别人物，会把"改名前的 A"和"改名后的 A"当成两个人。

**fork 方案**：`src/maisaka/runtime.py` 在构造 `SessionMessage` 时额外传 `user_id=user_info.user_id`，下游消息处理 / 人物识别使用该字段做主键。

**是否要上游化**：值得，但需要协调 adapter 侧同步传递 user_id。

---

## D14: 德蕾琪娜自我视觉识别插件分支

**起因**：仅靠 prompt 做“这张图是不是我”的判断时容易两头出错：过严时会把已经在本地图库中的德蕾琪娜二创图否掉，过宽时又会把普通银发少女认作自己。

**fork 方案**：在 `plugins/sengokucola_self-identity-plugin/` 的 `codex/self-visual-identity` 分支上扩展插件工具，而不是改主程序视觉链路：

- 新增 `identify_self_in_image` 工具：先对目标图与 `self_image/` 原图做 SHA1 精确匹配，再分批调用 VLM 与图库缩略图比对。
- VLM prompt 必须分别输出三项评分：发型/发色/发饰、瞳色、服装/装束结构；闭眼或低清时瞳色不可编造，普通战术服、枪械、兔主题、银白发和幼态只作为弱辅助或负向区分线索。
- 工具返回 `confirmed / likely / possible / unlikely / not_self`，并携带 `component_scores`；插件侧会按分项阈值二次收紧模型结论，避免单项相似被抬高成确认。
- 本地 `bot_config.toml` 和 `data/custom_prompts/zh-CN/*` 已调整为：需要自我图像判断时优先调用工具；单凭银发/幼态不强认，但多项核心视觉锚点接近时不再因为缺少标题文字直接否定。

**合并策略**：`sengokucola_self-identity-plugin` 中的 `identity_match.enabled` 现已关闭，角色视觉身份核验已全面由独立插件 `DogTwoMey_self-identity-embedding-plugin`（CCIP 嵌入门控 + SoM 灰区视觉锚点复核 + `.persona.zip` 离线包）承接，`sengokucola_self-identity-plugin` 仅保留人设图库浏览与基础信息卡片。主程序与 upstream 保持零耦合。

---

## D15: 消息合批静默窗口与最大等待上限

**起因**：用户连续发送“图片/链接/卡片 + 补充文字”时，上游默认会在第一条消息到达后立即进入 Planner，容易把补充说明放到下一轮处理。典型表现是先对无文字图片做自我辨识或猜测，随后才看到用户紧跟的角色名、出处或问题。

**fork 方案**：在 [`src/maisaka/runtime.py`](../../src/maisaka/runtime.py) 为消息触发的 Planner 轮次增加可配置的合批等待：

- `message_debounce_seconds`：最后一条消息后安静多久再进入 Planner，默认 `4.0` 秒。
- `message_debounce_max_seconds`：同一波连续发言最多等待多久，默认 `10.0` 秒，避免群聊高活跃时静默窗口被无限刷新导致 bot 无暇回复。
- 第一条唤醒消息也会标记静默等待，不再只在运行中被打断时等待。
- 等待状态清理时同步清除 `_message_debounce_started_at`，防止下一波消息继承旧时间戳。

**前端配置**：两个字段都维护在 [`ChatReplyTimingConfig`](../../src/config/official_configs.py) 中，并带有 `json_schema_extra`，WebUI 通过配置 schema 自动展示在“聊天 / 什么时候发言”的高级设置里。`pytests/webui/test_config_schema.py` 覆盖了字段、控件类型、图标和约束范围。

**合并策略**：如果 upstream 后续实现了类似消息批处理机制，优先复用 upstream 调度入口，但保留“静默窗口 + 最大等待上限”的双阈值语义；不要退回只按最后一条消息无限刷新等待的实现。

---

## D12: 启发自 fork、但上游已官方支持的项

这些项当初在 fork 侧做了主动改造，后来 upstream 用类似思路或更好方案官方化了。**下次合并时应当切换到上游方案**，避免长期维护两套：

| 分歧点 | fork 当前做法 | upstream 已有方案 | 建议行动 |
|---|---|---|---|
| 本地 dashboard/dist | 永远本地 only | `MAIBOT_WEBUI_USE_LOCAL_DASHBOARD` 环境变量 | 采 upstream 框架，把 `_is_local_dashboard_enabled()` 默认改 True |
| webui session-scope 修复 | 手工 `data = [...]` 搬进 `with get_db_session()` | upstream 独立做过一次同义修复 | 已切到 upstream（convergent fix） |
| `EmojiResponse.format` / `usage_count` | 自己用 `os.path.splitext` | upstream 用 `Path(x).suffix` | 已切到 upstream |
| Emoji 删除 `image.emotion` fallback | fork 自改 | upstream 同时做过 | 已切到 upstream |

---

## D13: 已收敛的表达与黑话学习开关修复

旧实现由 `ExpressionConfigUtils.get_expression_config_for_chat` 一次返回表达使用、表达学习和黑话学习三个开关，fork 曾因返回值顺序错误交换后两个开关。

upstream dev 已拆分职责：

- `ExpressionConfigUtils.get_expression_config_for_chat` 只返回表达使用和表达学习。
- `JargonConfigUtils.get_jargon_config_for_chat` 独立解析黑话学习。
- `runtime.py` 分别创建 `ExpressionLearner` 与 `JargonLearner`。

本 fork 已转用该拆分方案，不应再恢复旧的三返回值兼容代码。

---

## 🧭 合并前必做清单

每次 `sync_upstream.py` 或手动合并 upstream **之前**先跑一次。仓库历史上存在名为 `upstream/main`、`upstream/dev` 的本地分支，因此命令必须使用完整远端引用 `refs/remotes/upstream/*`：

```bash
# 1. 预合并冲突扫描
git fetch upstream
git merge-tree $(git merge-base main refs/remotes/upstream/main) main refs/remotes/upstream/main \
  | grep "^changed in both" | wc -l

# 2. 分别预览 main 和 dev 对本 fork 关键文件的改动
git diff --name-only $(git merge-base main refs/remotes/upstream/main)..refs/remotes/upstream/main | grep -E \
  "runtime.py|chat_loop_service.py|app.py|official_configs.py|path_utils|emoji_manager"
git diff --name-only $(git merge-base main refs/remotes/upstream/dev)..refs/remotes/upstream/dev | grep -E \
  "runtime.py|chat_loop_service.py|app.py|official_configs.py|path_utils|emoji_manager"
```

**合并后**必做：

```bash
# 1. KV cache 日志是否被带回来（D4）
grep -n "_log_prompt_cache_usage" src/maisaka/chat_loop_service.py  # 应空

# 2. 表达/黑话学习已拆分（D13）
grep -n "ExpressionConfigUtils\|JargonConfigUtils" src/maisaka/runtime.py  # 应同时存在

# 3. Visual Hook 接回（D7）
grep -n "ChatTalkValueRulesVisualHook\|ChatTalkValueRulesHook" dashboard/src/routes/config/bot.tsx  # 应只见 Visual 版本

# 4. 本地 dist 策略（D2）
grep -n "pip install maibot-dashboard" src/webui/app.py  # 应空

# 5. 孤儿 tool call 兜底（D5）
grep -n "_enforce_tool_result_adjacency\|_prune_orphan_tool_calls" src/maisaka/chat_loop_service.py  # 两者都应在
grep -n "normalize_tool_result_order" src/maisaka/context/history.py  # 应在

# 6. path_utils 接入点（D1）
grep -n "resolve_stored_path\|to_stored_path" src/common/utils/utils_file.py  # 应有导入、读、写三处

# 7. 数据库迁移和配置模板版本
grep -n "LATEST_SCHEMA_VERSION = 31" src/common/database/migrations/builtin.py
grep -n 'CONFIG_VERSION: str = "8.14.11"' src/config/config.py
```

---

## 📦 与本文档协同的资源

- **日常合并记录**（private submodule）：[`docs/private/reviews/`](../private/reviews/)
- **部署文档**：[`docs/fork/deployment.md`](deployment.md)
- **上游资源**：README 中的 [上游 links](../../README.md#-upstream-resources--官方资源)
