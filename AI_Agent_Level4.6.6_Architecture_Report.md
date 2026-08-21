# Level 4.6.6 重构报告

## 1. 修改前架构

修改前，`Agent` 同时承担推理能力和运行时编排职责，主要耦合点包括：

- 任务生命周期管理：启动、完成、失败、等待输入、等待确认；
- Trace 记录；
- `MemoryManager` 的读取和写入；
- `ContextBuilder` 的创建和调用；
- Planner 兼容调用；
- `ToolRegistry` 的持有、工具选择和工具执行；
- `Agent.run()` 作为系统主入口。

整体结构接近：

```text
Agent
 ├── MemoryManager
 ├── ContextBuilder
 ├── Planner
 ├── ToolRegistry
 ├── Task Lifecycle
 ├── Trace
 └── Reasoning / Action Selection
```

虽然 `AgentRuntime` 已经开始接管 Planner、Executor、Memory 和 Context，但旧的 Agent 兼容路径仍然存在，导致运行时职责并行。

## 2. 修改后架构

重构后，系统入口统一为 `AgentRuntime.run()`：

```text
                    AgentRuntime
        ┌──────────────┼──────────────┐
        │              │              │
   MemoryManager  ContextBuilder  Planner
        │              │              │
        └──────────────┼──────────────┘
                       │
                    Executor
                       │
                 ToolRegistry

                       │
                       ▼

                     Agent
              Reasoning / Decision
              Action Selection
              Response Generation
```

当前职责边界：

- `AgentRuntime`：运行时编排、Memory、Context、Task 生命周期、Trace 和 Action 执行调度；
- `Agent`：理解任务、做出决策、选择动作、生成响应；
- `Planner`：生成计划；
- `Executor`：执行计划和工具动作；
- `ToolRegistry`：注册、查询和调用工具；
- `ContextBuilder`：生成执行上下文和工具选择上下文；
- `MemoryManager`：负责记忆读写和策略判断。

## 3. Agent 删除的职责

已从 `Agent` 中删除：

1. Memory 生命周期

   - `load_memory_context()`；
   - `save_memory_from_input()`；
   - `MemoryManager` 依赖。

2. Context 生命周期

   - `context_builder` 构造参数；
   - `_legacy_context_builder`；
   - `_build_legacy_execution_context()`；
   - ContextBuilder 的创建和管理。

3. Planner 管理

   - `planner` 构造参数；
   - `_legacy_planner`；
   - `Agent.create_plan()`。

4. ToolRegistry 和工具执行

   - `tool_registry` 构造参数；
   - 工具查找；
   - 工具确认；
   - 工具调用；
   - `Agent.execute_action()`。

5. Task 生命周期

   - `Agent.run()`；
   - `Agent.run_action()`；
   - 状态迁移；
   - Trace 编排；
   - 完成和失败判断。

Agent 现在不再持有任何 Runtime-owned service，构造函数只接受文本生成器。

## 4. Runtime 新增职责

`AgentRuntime` 新增或完善了以下职责：

- `load_memory_context()`：在 Agent 决策前加载记忆上下文；
- `save_memory_from_input()`：通过 Runtime-owned `MemoryManager` 写入记忆；
- `build_context()`：通过 `ContextBuilder` 构建执行上下文；
- `build_tool_selection_context()`：在工具选择前准备工具上下文；
- `run()`：作为新的系统入口；
- `run_action()`：在 Runtime 生命周期下执行 Agent 选定的动作；
- Task 启动、完成、失败和等待状态管理；
- Trace 记录；
- Executor 调度和观察结果回写；
- Planner 的创建计划入口；
- Executor 的计划执行入口。

`Executor` 新增：

- `list_tools()`：向 Runtime/Agent 提供可用工具目录；
- `has_available_tools()`：报告工具目录是否配置；
- `execute_action()`：执行 Agent 选择的工具动作，并处理确认要求。

## 5. 修改文件列表

### 核心代码

- `agent.py`
- `agent_context.py`
- `runtime.py`
- `executor.py`
- `tool_selection.py`
- `main.py`

### 测试迁移与新增

- `tests/test_agent.py`
- `tests/test_agent_constructor_compatibility.py`
- `tests/test_agent_memory_context.py`
- `tests/test_agent_memory_write.py`
- `tests/test_agent_planning.py`
- `tests/test_context_integration.py`
- `tests/test_context_state.py`
- `tests/test_tool_selection_context_integration.py`
- `tests/test_runtime_agent_actions.py`
- `tests/test_runtime_context.py`
- `tests/test_runtime_memory.py`
- `tests/test_runtime_memory_write.py`

其中，原先直接验证 `Agent` 生命周期、ContextBuilder 和工具执行的测试，已迁移为 Runtime/Executor 集成测试；Agent 测试保留推理、决策和动作选择行为。

## 6. 测试变化

测试结果：

```text
修改前：96 passed
最终：  97 passed
```

测试变化包括：

- Memory 测试从 `Agent + MemoryManager` 迁移到 `AgentRuntime + MemoryManager`；
- Context 测试从 `Agent + ContextBuilder` 迁移到 `AgentRuntime + ContextBuilder`；
- Agent 生命周期测试迁移到 Runtime；
- 新增 Runtime 对响应生成、工具调用、错误处理、工具确认和等待输入的测试；
- 新增 Agent 构造函数边界测试，确保 Agent 不接受 Runtime-owned 依赖。

额外验证：

- `pytest -q`：通过；
- `python -m compileall -q .`：通过；
- `git diff --check`：通过。

## 7. Remaining Technical Debt

当前仍存在以下技术债务：

1. `AgentRuntime.run()` 仍保留对不具备 `select_action()` 的通用 Agent 的 Planner/Executor 兼容路径。这有利于兼容旧式 FakeAgent，但长期可以收敛为统一协议。

2. `Planner` 当前仍是独立计划流，Agent Action 流和 Planner Plan 流尚未完全统一为一个标准中间表示。

3. `load_memory_context()` 当前按固定键读取 `language`，记忆检索策略仍可以进一步抽象为任务相关检索。

4. `tool_selection.select_tool()` 作为独立函数调用时仍支持自行创建 `ContextBuilder`。Agent 本身已经不持有 ContextBuilder，但该 fallback 仍可继续收敛到 Runtime 注入上下文快照。

5. 部分历史接口仍使用较宽泛的 `Any` 类型，以兼容现有 FakeExecutor、FakeContextBuilder 和迁移测试，后续可以引入更明确的 Protocol。

6. `AgentTask`、生命周期状态和 Trace 数据结构仍与 `agent.py` 位于同一模块。当前不影响职责边界，但后续可在任务模型稳定后独立整理领域模型。

## 8. 后续建议

建议按以下顺序继续演进：

1. 为 `AgentRuntime`、`Planner`、`Executor` 和 `ContextBuilder` 定义轻量 Protocol，减少运行时的动态属性判断。
2. 统一 Planner 输出和 Agent Action 的执行中间表示，避免存在两套并行执行模型。
3. 将 Memory 检索从固定键读取升级为基于任务上下文的检索接口。
4. 移除 `tool_selection.select_tool()` 内部创建 ContextBuilder 的 fallback，强制由 Runtime 提供上下文快照。
5. 在下一阶段再考虑拆分 `AgentTask`、`AgentState` 和 Trace 模型；该工作不属于本次 Level 4.6.6 Agent 瘦身的必要范围。

