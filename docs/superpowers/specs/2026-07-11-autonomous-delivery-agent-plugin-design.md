# Autonomous Delivery Agent Plugin 设计规格

日期：2026-07-11  
状态：待书面规格复核  
目标宿主：Codex Plugin（第一版）  
后续兼容目标：Claude Code

## 1. 背景与目标

本插件面向持续的软件研发交付任务。用户给出需求后，插件应帮助 Codex 完成需求理解、代码阅读、任务拆分、并行开发、审查、验证、补缺和汇报，并在最终 Git 提交前停下等待人工处理。

插件采用两类参考原则：

- Superpowers 的组合式 Skill、需求确认、细粒度实施计划、TDD、独立审查和完成前验证流程。
- autoresearch 的固定边界、可比较结果、持续记录、保留成功、丢弃失败和无人值守迭代思想。

第一版不实现独立 MCP 编排服务，也不拉起外部 Claude Code 或 Codex CLI 进程。它使用 Codex 原生多 Agent 能力，并通过轻量脚本提供确定性状态管理和产物校验。

## 2. 成功标准

插件成功时应具备以下行为：

1. 收到开发需求后先理解目标和边界，不直接写代码。
2. 存在 `.codegraph/` 时，代码定位、调用链和影响范围分析优先使用 CodeGraph。
3. 输出包含完整目标、依赖关系、上下任务衔接和可并行分支的任务 DAG。
4. 在需求与计划阶段反复与用户沟通，并复审任务拆分是否合理。
5. 用户批准需求与计划后，中间开发、审查、验证和补缺自动推进。
6. 开发 Agent、审查 Agent和验证 Agent职责隔离，禁止自审自证。
7. 所有功能和缺陷修复遵循 Superpowers 的 RED-GREEN-REFACTOR 流程。
8. 代码完成后依次通过规格审查、代码质量审查和独立验证。
9. 发现问题时生成新的补缺任务并完整重走开发、审查和验证流程。
10. 数据库变更保留升级与回滚脚本；运维接口保留说明；无法读取前端代码时生成前端实施交接文档。
11. 生成可审计的开发总结，并停在 `READY_FOR_HUMAN_COMMIT`。
12. 插件不自动执行最终 Git 提交、推送、发布或生产变更。

## 3. 人工门禁与自动化边界

流程只有两个正常人工门禁：

### 3.1 人工门禁 1：需求与计划批准

主 Agent 必须向用户确认：

- 需求目标、非目标和成功标准；
- 代码阅读结论与影响范围；
- 任务 DAG、上下游衔接和并行策略；
- 每个任务的允许修改范围、验收方式和条件产物；
- 风险、假设和需要外部权限的操作。

用户批准后，主 Agent 进入自动执行阶段。

### 3.2 人工门禁 2：最终提交

所有实现、审查和验证通过后，主 Agent 输出开发总结和建议提交信息，但不执行提交。用户人工检查并提交代码。

危险操作不属于正常门禁，它们是安全暂停点。生产写入、破坏性数据库操作、发布、推送和其他超出原任务授权范围的动作必须单独获得明确许可。

## 4. 总体架构

插件采用“Skills 决策层 + 确定性脚本层 + 仓库状态层”的混合架构。

### 4.1 Skills 决策层

计划包含四个 Skill：

| Skill | 触发场景 | 核心职责 |
|---|---|---|
| `orchestrating-delivery` | 用户要求完成开发任务、自动检查汇报或恢复未完成交付 | 入口、阶段路由、角色分派、状态裁决、恢复和最终汇报 |
| `planning-delivery` | 需求尚未形成获批规格和任务 DAG | 需求理解、CodeGraph 阅读、方案设计、计划拆分和人工门禁 1 |
| `executing-delivery` | 获批计划需要由多个 Agent 实施 | 依赖调度、并行开发、TDD、集成和补缺循环 |
| `auditing-delivery` | 实现需要审查、验证或最终汇报 | 规格审查、质量审查、独立验证、条件产物检查和总结 |

入口 Skill 只负责路由，不复制其他 Skill 的完整规则。每个 Skill 的 description 只描述触发条件，完整行为放在正文，避免模型只读描述后跳过流程。

### 4.2 确定性脚本层

脚本只承担机械性、可测试的职责，不替代 Agent 的工程判断：

| 脚本 | 职责 |
|---|---|
| `task_state.py` | 初始化任务、验证状态转换、记录事件、读取恢复点、输出状态摘要 |
| `check_artifacts.py` | 根据任务标签和仓库差异检查 SQL/回滚、运维说明、前端交接、审查和验证产物 |
| `build_summary.py` | 从已验证状态和模板生成开发总结草稿 |

脚本使用 Python 标准库，第一版不增加第三方运行时依赖。

### 4.3 仓库状态层

可审计资产进入 Git；高噪声运行状态默认忽略。

进入 Git 的默认位置：

```text
docs/agent-delivery/<task-id>/
├── requirements.md
├── plan.md
├── review.md
├── verification.md
├── development-summary.md
├── operations.md          # 条件产物
└── frontend-handoff.md    # 条件产物
```

业务 SQL、回滚脚本、API 文档和测试优先放入目标仓库已有约定目录。交付文档引用这些文件，不复制业务产物。

默认忽略的位置：

```text
.agent-work/<task-id>/
├── state.json
├── events.jsonl
└── logs/
```

插件只建议补充 `.gitignore`，不得覆盖用户已有忽略规则。

## 5. 任务状态机

### 5.1 状态

```text
INTAKE
  -> DISCOVERY
  -> PLAN_DRAFT
  -> PLAN_REVIEW
  -> WAITING_FOR_PLAN_APPROVAL
  -> EXECUTING
  -> SPEC_REVIEW
  -> QUALITY_REVIEW
  -> VERIFYING
  -> READY_FOR_HUMAN_COMMIT
  -> CLOSED
```

异常与循环状态：

- `GAP_REPAIR`：审查或验证失败后生成补缺任务，再进入 `EXECUTING`。
- `BLOCKED`：同一不可替代的外部阻塞连续三轮出现，且安全替代已穷尽。
- `PAUSED_FOR_AUTHORITY`：需要新的危险操作授权或任务范围扩展。

### 5.2 状态约束

- 只有用户明确批准，才能从 `WAITING_FOR_PLAN_APPROVAL` 进入 `EXECUTING`。
- `SPEC_REVIEW` 必须 PASS 才能进入 `QUALITY_REVIEW`。
- `QUALITY_REVIEW` 必须 PASS 才能进入 `VERIFYING`。
- 任一审查或验证失败都进入 `GAP_REPAIR`，不能直接修补后宣布完成。
- 只有全部目标存在可观察证据，才能进入 `READY_FOR_HUMAN_COMMIT`。
- 只有用户完成或确认最终提交，任务才进入 `CLOSED`。
- 非法跳转由 `task_state.py` 拒绝并记录。

## 6. Agent 角色契约

### 6.1 主 Agent：Delivery Orchestrator

输入：用户需求、目标仓库状态、可用工具和已有任务状态。  
输出：需求规格、任务 DAG、角色分派、状态转换、补缺任务和最终总结。

必须：

- 先检查仓库说明、工作树和 `.codegraph/`；
- 将工作拆成边界清晰、可独立测试的任务；
- 只并行执行无共享写入或未满足依赖的任务；
- 保持开发、审查和验证角色隔离；
- 维护状态台账和恢复点；
- 根据证据决定继续、补缺、暂停或汇报。

禁止：

- 替开发 Agent 偷写功能以绕过角色流程；
- 替审查 Agent 放行；
- 把困难、耗时或资源紧张误报为阻塞；
- 自动执行最终提交、推送、发布或生产变更。

### 6.2 开发 Agent：Implementer

输入：一个任务包，包含目标、上下游契约、允许修改范围、依赖、测试命令、验收条件和条件产物。  
输出：实现、测试、业务脚本或文档，以及可复现的验证证据。

必须遵循 Superpowers TDD；先写并观察失败测试，再写最小实现，通过后重构。开发 Agent 不得审查自己的实现。

### 6.3 审查 Agent：Reviewer

审查分成两个独立阶段：

1. 规格审查：检查实现是否完整符合任务目标、是否越界、是否遗漏条件产物。
2. 质量审查：检查正确性、安全性、性能、可维护性、测试质量和优化空间。

审查输出必须是 `PASS`，或包含严重级别、文件、行号、理由和建议验收方法的问题列表。审查 Agent 只审查，不直接修复。

### 6.4 验证 Agent：Verifier

验证 Agent 从需求目标重新构造验收清单，不能沿用开发 Agent 的完成结论。它应复跑测试和关键路径，逐项目标记录命令、结果和证据。失败时输出可转化为补缺任务的问题。

### 6.5 集成责任

主 Agent 可分派独立集成 Agent，处理跨任务接口、合并后的回归和端到端路径。集成 Agent仍属于开发角色，不能承担最终审查或验证。

## 7. 任务 DAG 与并行策略

每个任务节点必须包含：

- 唯一 ID 和完整目标；
- 前置依赖与下游消费者；
- 允许修改的文件或模块；
- 输入、输出和接口约束；
- 测试与验收命令；
- SQL/回滚、运维说明、前端交接等条件标签；
- 预期 Agent 角色；
- 完成证据。

并行规则：

- 只有依赖已满足且写入范围不冲突的任务才能并行。
- 多个只读代码调查可以并行。
- 共享文件、共享 schema 或同一接口的修改默认串行，除非计划明确建立集成边界。
- 子 Agent 名额不足时自动串行，不改变验收标准。
- 每个实现任务完成后先经过规格审查，再经过质量审查；不得把多个未审查的大改动堆到最后统一处理。

## 8. CodeGraph 与 MCP 工具策略

### 8.1 CodeGraph

- 仓库根目录存在 `.codegraph/` 时，理解或定位代码必须优先使用 `codegraph_explore` 或 `codegraph explore`。
- 查询应包含目标符号、文件、调用路径或影响范围问题。
- CodeGraph 不存在时直接回退到 `rg`、文件读取和语言工具；插件不擅自运行 `codegraph init`。
- CodeGraph 输出仍需结合当前 diff、测试和运行结果验证。

### 8.2 PostgreSQL MCP

- 默认只读调查。
- 写入必须属于已批准任务范围。
- schema 或数据迁移必须保存升级与回滚脚本，并记录验证和回滚方法。
- 生产环境写入或破坏性操作进入 `PAUSED_FOR_AUTHORITY`。

### 8.3 Playwright 与 Chrome MCP

- Playwright 用于可重复的前端自动化、回归和证据留存。
- Chrome MCP 用于需要现有登录态的探索、诊断或人工验收辅助。
- Chrome 探索不能替代自动化测试；有条件时将确认过的路径固化为 Playwright 测试。

### 8.4 工具缺失与降级

插件不要求所有 MCP 始终存在。只有任务实际需要时才检查。缺少非关键工具时，主 Agent 记录降级理由并使用安全等价方案；缺少不可替代权限、源码或环境时才进入阻塞审计。

## 9. 自动补缺循环

审查或验证发现问题后：

1. 将问题映射到原需求目标和受影响任务。
2. 创建新的补缺任务，包含根因假设、允许范围和验收条件。
3. 分派开发 Agent 按 Superpowers 系统调试与 TDD 流程修复。
4. 重新执行规格审查、质量审查和独立验证。
5. 记录本轮改变、证据和结论。

每轮必须产生新的证据或新的根因假设。禁止在没有新信息时重复相同操作。相同外部阻塞连续三轮出现，且安全替代已穷尽后，才能进入 `BLOCKED`。

## 10. 异常与安全处理

| 情况 | 行为 |
|---|---|
| 测试失败、审查问题、目标未实现 | 进入 `GAP_REPAIR`，自动补缺 |
| 脏工作树或用户已有改动 | 保留用户改动，不重置、不覆盖；缩小范围或报告冲突 |
| 子 Agent 名额不足 | 自动串行并保存恢复点 |
| 长任务或上下文压缩 | 写入状态后从最后未通过门禁恢复 |
| 需要新权限或范围扩展 | 进入 `PAUSED_FOR_AUTHORITY` 并向用户说明 |
| 生产写入、发布、推送、最终提交 | 未明确授权时禁止执行 |
| 同一不可替代外部阻塞连续三轮 | 进入 `BLOCKED`，输出证据、已尝试方案和解除方法 |

## 11. 条件产物规则

### 11.1 数据库变更

检测到 schema、迁移或数据修复时，必须存在：

- 升级 SQL 或等价迁移；
- 回滚 SQL 或明确的不可逆说明及恢复策略；
- 执行顺序、前置条件、验证查询和风险说明。

### 11.2 运维接口

新增或修改健康检查、指标、管理端点、任务脚本、环境变量或部署步骤时，必须更新运维说明，包括用途、权限、调用方法、返回结果和故障处理。

### 11.3 前后端分离

需求影响前端但当前工作空间无法读取前端源码时，不假装完成前端实现。必须输出 `frontend-handoff.md`，包含接口契约、页面或组件范围、状态处理、验收案例、依赖顺序和前端实施计划。

## 12. 测试策略

### 12.1 脚本单元测试

覆盖：

- 合法和非法状态转换；
- 初始化与重复初始化的幂等性；
- 事件追加和损坏状态处理；
- 跨会话恢复；
- SQL/回滚、运维和前端交接检查；
- 开发总结生成和缺失证据拒绝。

### 12.2 Skill 行为测试

按照 Superpowers `writing-skills` 的 RED-GREEN-REFACTOR 流程逐个 Skill 开发：

1. 在没有目标 Skill 的情况下运行压力场景，记录 Agent 的失败行为和借口。
2. 编写最小 Skill 解决已观察到的问题。
3. 使用相同场景验证 Agent 遵守规则。
4. 根据新借口补充约束并重测。

压力场景至少覆盖：跳过需求沟通、没有 CodeGraph 优先、错误并行、先写代码后补测试、自审自证、遗漏 SQL 回滚、无前端源码却宣称完成、审查失败后直接放行、提前提交。

每个 Skill 必须单独完成 RED-GREEN-REFACTOR 和部署检查，再开始下一个 Skill。

### 12.3 集成夹具

最少包含以下示例仓库：

- 无 `.codegraph/` 的普通代码库；
- 有 `.codegraph/` 的代码库；
- 包含数据库迁移的后端任务；
- 后端可读但前端不可读的前后端任务；
- 首轮审查失败后自动补缺的任务；
- 中断后从状态恢复的任务。

### 12.4 交付验证

- 对每个 Skill 运行 quick validation。
- 对插件运行 plugin validation。
- 运行全部脚本和集成测试。
- 在示例仓库进行一次端到端演练，最终状态必须为 `READY_FOR_HUMAN_COMMIT`，且 Git 历史没有插件创建的最终提交。

## 13. 开发总结格式

`development-summary.md` 至少包含：

1. 需求目标与完成状态；
2. 实际修改范围；
3. 任务 DAG 和 Agent 分工摘要；
4. 测试、审查和验证证据；
5. SQL/回滚、运维说明、前端交接等条件产物索引；
6. 已知风险、遗留事项和未执行动作；
7. 建议提交信息；
8. 明确声明“等待人工提交”。

## 14. 插件结构

```text
delivery-agent/
├── .codex-plugin/
│   └── plugin.json
├── skills/
│   ├── orchestrating-delivery/
│   │   └── SKILL.md
│   ├── planning-delivery/
│   │   └── SKILL.md
│   ├── executing-delivery/
│   │   └── SKILL.md
│   └── auditing-delivery/
│       └── SKILL.md
├── scripts/
│   ├── task_state.py
│   ├── check_artifacts.py
│   └── build_summary.py
├── templates/
│   ├── requirements.md
│   ├── plan.md
│   ├── review.md
│   ├── verification.md
│   ├── development-summary.md
│   ├── operations.md
│   └── frontend-handoff.md
├── tests/
│   ├── unit/
│   ├── scenarios/
│   └── fixtures/
├── README.md
└── LICENSE
```

第一版不包含 `.mcp.json`。插件调用宿主已有的 CodeGraph、PostgreSQL、Playwright 或 Chrome 能力，不重复安装或托管这些服务。

## 15. 非目标

第一版不包括：

- 独立后台守护进程或任务队列服务；
- 外部 Claude Code/Codex CLI 进程管理；
- 自动安装或配置第三方 MCP；
- 自动创建 CodeGraph 索引；
- 自动 Git 提交、推送、PR、发布或生产部署；
- 通用项目管理 UI；
- 跨多仓库分布式事务式编排。

## 16. 参考实现

- Superpowers：https://github.com/obra/superpowers
- autoresearch：https://github.com/karpathy/autoresearch
- CodeGraph：https://github.com/colbymchenry/codegraph

这些项目用于借鉴流程架构和思想。新插件将使用自己的名称、说明、测试和实现，不复制超出许可证允许范围的内容。
