# Project State

更新时间：2026-08-22

项目：`ai-agent-practice`

## 状态结论

当前项目已经完成：

- Level 0–1 基础 LLM 应用能力；
- Level 2 Task 生命周期基础；
- Level 3 Tool Calling；
- Level 4.x Runtime、Planner、Executor、Memory、Context 工程化能力；
- Level 4.6.6 Agent Runtime 解耦；
- Level 4.7 Task 1–4 核心实现；
- Level 4.7 Task 5 文档和架构审核材料。

当前结论：

```text
Level 4.7: READY_FOR_ARCHITECTURE_REVIEW
```

这表示当前实现和测试已经达到本阶段审核条件，不表示项目已经具备完整生产系统能力。

进入 Level 5 前的两个审核补强项已完成：

- Application Composition Root；
- Planner/Agent Action → Execution IR 演进路线记录。

## Git 基线

Task 4 的最新实现提交：

```text
3277321 Level 4.7 Task 4: add resumable task lifecycle transitions
```

Task 5 文档文件应作为独立提交提交。建议提交信息：

```text
Level 4.7 Task 5: document architecture and project state
```

## Level 4.7 任务记录

| 任务 | 状态 | 核心结果 | 提交 |
| --- | --- | --- | --- |
| Task 1 | COMPLETED | Runtime Protocol 契约 | `6ca0998` |
| Task 2 | COMPLETED | Action/Plan 统一执行边界 | `3643d16` |
| Task 3 | COMPLETED | Context Policy 与任务相关 Memory | `9aa850c` |
| Task 4 | COMPLETED | Task 恢复和状态迁移 | `3277321` |
| Task 5 | COMPLETED | README、项目状态和审核报告 | 当前文档变更 |

## 当前架构边界

```text
Application Composition Root
 └── AgentRuntime
      ├── Agent Protocol
      ├── Planner Protocol
      ├── Executor Protocol
      ├── ContextBuilder Protocol
      ├── MemoryManager Protocol
      ├── ExecutionRequest / ExecutionResult
      ├── Task Lifecycle
      └── Trace

Agent
 ├── decide()
 ├── select_action()
 └── generate_response()

Executor
 ├── execute_action()
 ├── execute_plan()
 └── legacy execute()
```

Runtime 是系统编排入口。Agent 不持有 Runtime-owned service。

## 当前核心能力

### Task 生命周期

- CREATED；
- RUNNING；
- READY；
- WAITING_FOR_INPUT；
- WAITING_FOR_CONFIRMATION；
- COMPLETED；
- FAILED。

Task 状态迁移由 `agent.py` 中的迁移表校验。

### 执行契约

`execution_contract.py` 定义：

- `ExecutionRequestKind`；
- `ExecutionRequest`；
- `ExecutionResult`。

`AgentRuntime.execute_request()` 统一分发 Agent Action 和 Planner Plan。

### Context

- Execution Context；
- Tool Selection Context；
- Context Policy；
- Snapshot Version；
- Runtime Data；
- Memory Context。

### Memory

- MemoryItem；
- MemoryStore；
- MemoryManager；
- MemoryRetriever；
- `retrieve_for_task()`；
- 默认记忆键兼容策略。

### Tool

- Tool 注册；
- 工具 Schema；
- 参数校验；
- 工具执行；
- 确认要求；
- 未知工具和执行错误处理。

## 测试基线

执行命令：

```powershell
conda run -n ai-agent-lab python -m pytest -q
```

结果：

```text
118 passed
```

附加检查：

- `compileall` 通过；
- `git diff --check` 通过；
- 未引入第三方依赖。

## 已知限制

1. 默认 CLI 尚未接入持久化 MemoryManager；
2. MemoryStore 仍为进程内存储；
3. Planner 仍是启发式实现；
4. Agent Action 和 Plan 共享执行边界，但尚未完全统一为同一种计划步骤表示；
5. Tool Selection 保留直接调用 fallback；
6. 仍存在部分 `Any` 和动态兼容检查；
7. 暂无任务取消、超时、重试、持久化 Trace 和多 Agent 协作。

## Level 5 建议

下一阶段可按以下顺序演进：

1. Task、Memory、Trace 持久化；
2. Planner/Agent 统一中间表示；
3. Executor 超时、重试和幂等；
4. 工具权限和安全策略；
5. 可观测性和业务评估体系。

## 审核入口

请优先阅读：

1. `AI_Agent_Level4.7_Architecture_Audit_Report.md`；
2. `README.md`；
3. `ARCHITECTURE_DECISION_RECORDS.md`；
4. `application.py`；
5. `runtime.py`；
6. `agent.py`；
7. `execution_contract.py`；
8. `tests/`。
