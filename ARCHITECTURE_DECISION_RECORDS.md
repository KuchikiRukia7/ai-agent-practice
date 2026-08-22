# Architecture Decision Records

项目：`ai-agent-practice`

目的：记录 Level 4.7 的关键架构选择，以及 Planner/Agent Action 向统一 Execution IR 的后续演进路线。

## ADR-001：使用 Application Composition Root 组装 Runtime

状态：Accepted

背景：

此前 `main.py` 直接创建 `Agent`、`Planner`、`Executor` 和 `ContextBuilder`，默认 CLI 没有统一装配 `MemoryStore`、`MemoryManager` 和 Memory-aware ContextBuilder。随着组件增加，入口文件会逐渐变成依赖组装和业务流程的混合体。

决策：

新增 `application.py`，由 `create_application_runtime()` 集中创建默认依赖图：

```text
MemoryStore
    ↓
MemoryManager
    ↓
ContextBuilder(memory_retriever=...)

Agent + Planner + Executor
            ↓
       AgentRuntime
```

`main.py` 只负责 CLI 输入、Task Brief 生成和结果展示。Composition Root 接受显式组件覆盖，以保持测试和嵌入式调用的可替换性。

结果：

- 默认 CLI 和测试装配使用同一套依赖关系；
- Memory 生命周期不再由 CLI 手工拼接；
- 组件替换仍可通过参数注入完成；
- 没有把依赖容器或大型框架引入项目。

## ADR-002：用 ExecutionRequest 统一 Runtime 调度入口

状态：Accepted

背景：

系统同时存在两种上层执行来源：

```text
Agent.select_action() → AgentAction
Planner.create_plan() → Plan / PlanStep
```

如果 Runtime 和 Executor 直接分别处理两种对象，未来的重试、暂停、恢复、评估和 Trace 都需要理解两套入口。

决策：

当前阶段使用轻量统一边界，而不是立即替换所有上层模型：

```text
AgentAction / Plan
        ↓
ExecutionRequest
        ↓
AgentRuntime.execute_request()
        ↓
ExecutionResult
```

保留以下兼容接口：

- `AgentRuntime.execute_action()`；
- `AgentRuntime.execute_plan()`；
- 旧式 Executor 的 `execute()`。

结果：

- Runtime 调度入口统一；
- 现有测试 Fake 和旧接口不被破坏；
- 上层 Plan 和 Action 的语义差异仍然显式存在。

## ADR-003：Planner/Agent Action 向 Execution IR 演进

状态：Proposed for Level 5

### 当前问题

`ExecutionRequest` 统一了 Runtime 的调度入口，但没有完全统一上层语义：

```text
AgentAction
    = 当前需要执行的动作

PlanStep
    = 计划中的描述性步骤
```

两者在执行时有重叠，但生命周期和来源不同。直接把其中一个强行改名或删除，会造成不必要的兼容破坏。

### 目标模型

Level 5 建议逐步引入：

```text
ExecutionIntent
        ↓
ExecutionPlan
        ↓
ExecutionStep
        ↓
Executor
        ↓
ExecutionResult / Observation
```

建议的 `ExecutionStep` 最小语义包括：

- `step_id`；
- `operation`；
- `tool_name` 或 response operation；
- `arguments`；
- `requires_confirmation`；
- `retry_policy`；
- `status`。

### 分阶段迁移路线

#### Phase 1：保持当前边界

当前 Level 4.7 已完成：

- `AgentAction` 和 `Plan` 都可以包装成 `ExecutionRequest`；
- Runtime 通过统一入口分发；
- 不要求 Planner 和 Agent 立即共享同一数据类。

#### Phase 2：增加适配器

Level 5 初期新增：

- `AgentAction → ExecutionStep` 适配器；
- `PlanStep → ExecutionStep` 适配器；
- 统一的 Step 执行结果转换。

验收要求：

- 两种来源产生等价的工具调用语义；
- 工具确认、失败和 Trace 字段一致；
- 旧 `AgentAction` 和 `PlanStep` 测试继续通过。

#### Phase 3：统一上层输出

在适配器稳定后，再考虑让 Planner 和 Agent 输出统一的 `ExecutionIntent` 或 `ExecutionPlan`。

此阶段才允许评估：

- 是否删除重复字段；
- 是否收紧 Executor 入参；
- 是否移除旧兼容接口。

### 明确的非目标

本记录不要求当前阶段：

- 立即实现完整 Execution IR；
- 删除 `AgentAction`；
- 删除 `PlanStep`；
- 引入复杂工作流引擎；
- 引入 Multi-Agent 或动态 Replanning。

## ADR-004：Level 5 开始前的验收边界

进入 Level 5 前应确认：

- Composition Root 已被默认 CLI 使用；
- 默认 Runtime 拥有统一的 Memory/Context 装配；
- Execution IR 路线已记录，但未因路线记录而提前引入第三套执行模型；
- 当前全量测试继续通过；
- Level 5 的第一项实现可以从 ExecutionStep 适配器或持久化 Runtime 中择一开始。
