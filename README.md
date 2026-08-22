# AI Agent Practice

这是一个基于 Python 的 AI Agent Framework 原型项目，目标是通过逐级演进实现具备任务生命周期、工具调用、上下文工程、记忆管理、计划执行和可恢复运行能力的 Agent 系统。

当前项目已经完成 Level 4.7 的 Task 1–4，并在本阶段补充了项目状态文档和架构审核报告。

## 当前架构

主流程：

```text
User Input
    ↓
Task Brief Generator
    ↓
create_task()
    ↓
AgentRuntime.run()
    ├── Memory Context
    ├── Execution Context
    ├── Agent Decision
    ├── Agent Action / Planner Plan
    ├── Unified ExecutionRequest
    ├── Executor
    └── Task State + Trace
```

当前 Runtime 同时兼容两类任务来源：

1. Agent Action 流：`Agent.select_action()` → `AgentRuntime.execute_request()`；
2. Planner Plan 流：`Planner.create_plan()` → `AgentRuntime.execute_request()`。

两条路径共享 `ExecutionRequest` / `ExecutionResult` 执行边界，同时保留旧式 Executor 的 `execute()` 兼容接口。

## 核心模块

| 模块 | 职责 |
| --- | --- |
| `agent.py` | Agent 决策、Action 选择、Task/State/Trace 模型、状态迁移校验 |
| `runtime.py` | Runtime 编排、Context/Memory、生命周期、恢复、统一执行分发 |
| `application.py` | Application Composition Root，集中组装默认 Runtime 依赖 |
| `runtime_protocols.py` | Agent、Planner、Executor、Context、Memory 的结构化协议 |
| `execution_contract.py` | `ExecutionRequest` 与 `ExecutionResult` |
| `agent_context.py` | Task Brief、Runtime Data、Memory Context、Context Snapshot |
| `context_builder.py` | Execution Context、Tool Selection Context 和版本管理 |
| `context_policy.py` | 控制 Runtime Context 和 Memory Context 是否进入 Snapshot |
| `memory.py` | 内存型 Memory Store 与 MemoryItem |
| `memory_manager.py` | Memory 写入、按任务检索和默认记忆配置 |
| `memory_retriever.py` | 基于任务文本的相关记忆检索 |
| `planner.py` / `plan.py` | 计划生成与计划数据结构 |
| `executor.py` | 工具 Action 和 Plan Step 执行 |
| `tools.py` | Tool、ToolRegistry、ToolResult 和参数验证 |
| `tool_selection.py` | LLM 工具选择结果解析和工具存在性验证 |
| `main.py` | CLI 入口、Task Brief 生成和 Runtime 组装 |

## Level 4.7 完成内容

### Task 1：Runtime Protocol 契约

- 定义 Agent、Planner、Executor、ContextBuilder、MemoryManager Protocol；
- 为 Runtime 组件补充明确类型；
- 保留旧式 Fake 组件兼容能力。

### Task 2：统一执行契约

- 新增 `ExecutionRequest`；
- 新增 `ExecutionResult`；
- Action 和 Plan 都经过 `AgentRuntime.execute_request()`；
- 保留 `execute_action()`、`execute_plan()` 和旧式 `execute()`。

### Task 3：Context 与 Memory 契约

- `ContextPolicy` 控制 Runtime/Memory Context 是否进入 Snapshot；
- Tool Selection Context 使用统一版本管理；
- MemoryManager 支持 `retrieve_for_task()`；
- Runtime 优先使用任务相关 Memory 检索。

### Task 4：可恢复 Task 生命周期

- 增加合法状态迁移校验；
- 增加 `resume_with_input()`；
- 增加 `resume_with_confirmation()`；
- 支持部分输入继续等待；
- 防止已完成或已失败任务重复启动。

### Task 5：文档与架构审核

- 更新本 README；
- 新增 `PROJECT_STATE.md`；
- 新增 `AI_Agent_Level4.7_Architecture_Audit_Report.md`。

## Level 5 前置小修

根据架构审核结果，进入 Level 5 前完成了两项轻量补强：

1. 新增 `application.py`，让默认 CLI 通过 Composition Root 统一装配 Memory、Context 和 Runtime；
2. 新增 `ARCHITECTURE_DECISION_RECORDS.md`，记录 Planner/Agent Action 向 Execution IR 的分阶段路线。

## Task 状态

当前状态包括：

```text
CREATED
RUNNING
READY
WAITING_FOR_INPUT
WAITING_FOR_CONFIRMATION
COMPLETED
FAILED
```

恢复接口示例：

```python
runtime.resume_with_input(
    task,
    {"Meeting date": "2026-08-22"},
)

runtime.resume_with_confirmation(
    task,
    confirmed=True,
)
```

## 测试

在项目约定的 Conda 环境中运行：

```powershell
conda run -n ai-agent-lab python -m pytest -q
```

当前基线：

```text
118 passed
```

额外检查：

```powershell
conda run -n ai-agent-lab python -m compileall -q .
git diff --check
```

## 运行 CLI

```powershell
conda run -n ai-agent-lab python main.py
```

运行前需要在 `.env` 中配置：

```text
DEEPSEEK_API_KEY=<your-api-key>
```

真实 LLM 调用不属于常规 pytest 测试范围。

## 当前限制与技术债务

- `main.py` 当前默认组装流程尚未接入持久化 MemoryManager；Memory 能力主要通过 Runtime 和集成测试验证；
- MemoryStore 仍是进程内存储，不具备数据库或向量检索能力；
- Planner 仍是启发式实现，Plan 与 Agent Action 尚未完全转换为同一种细粒度步骤表示；
- `tool_selection.select_tool()` 为保持直接调用兼容，仍保留 ContextBuilder fallback；Runtime 主路径已经注入 Snapshot；
- 部分历史兼容接口仍使用 `Any` 和动态方法检查；
- 当前没有取消任务、超时、重试、持久化 Trace 和多 Agent 协作能力。

## 下一阶段建议

Level 5 可优先考虑：

1. 持久化 Task、Memory 和 Trace；
2. Planner 与 Agent Action 的统一中间表示；
3. Executor 重试、超时和幂等策略；
4. 更严格的工具权限与确认策略；
5. 可观测性、评估集和真实 LLM 集成测试隔离。

## 审核文档

- 当前项目状态：`PROJECT_STATE.md`
- Level 4.6.6 历史报告：`AI_Agent_Level4.6.6_Architecture_Report.md`
- Level 4.7 架构审核报告：`AI_Agent_Level4.7_Architecture_Audit_Report.md`
- 架构决策记录：`ARCHITECTURE_DECISION_RECORDS.md`
