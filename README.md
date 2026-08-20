<<<<<<< HEAD
\# AI Agent Practice



AI Agent 工程实战学习项目。



当前项目已经完成：



\* \*\*Level 0：真实 Python / LLM API 基础\*\*

\* \*\*Level 1：最小可测试 LLM 应用\*\*



\---



\## Level 0



Level 0 已完成：



\* 创建独立 Conda 环境 `ai-agent-lab`

\* 建立 Python 项目目录

\* 初始化 Git 仓库

\* 安装 OpenAI-compatible Python SDK

\* 使用 DeepSeek API 完成真实 LLM 调用

\* 读取 `ChatCompletion` Response

\* 查看 Token Usage

\* 处理真实 API 错误

\* 使用 `.env` 管理 API Key

\* 使用 `.gitignore` 防止 Secret 进入 Git



\---



\## Level 1



Level 1 将原来的单文件 LLM API Demo 重构为一个：



> \*\*最小可测试 LLM 应用\*\*



当前应用名称：



> \*\*Task Brief Generator\*\*



它接收一段自然语言任务需求，并将其转换为结构化 Task Brief。



\### Structured Output



当前输出包含以下字段：



\* `summary`

\* `deliverable`

\* `constraints`

\* `acceptance\_criteria`

\* `missing\_information`



\### Level 1 已实现能力



\* CLI 用户输入

\* 独立 Prompt 模块

\* 独立 Configuration 模块

\* 独立 LLM 调用层

\* JSON Structured Output

\* Task Brief Schema Validation

\* `LLMError`

\* `TaskBriefError`

\* Exception Chaining

\* 最小运行状态输出

\* pytest 自动化测试

\* 基础 Business Evaluation Cases



\---



\## Project Structure



```text

ai-agent-practice/

├── main.py

├── config.py

├── llm.py

├── prompts.py

├── task\_brief.py

├── tests/

│   ├── test\_llm.py

│   └── test\_task\_brief.py

├── .env

├── .env.example

├── .gitignore

├── requirements.txt

└── README.md

```



其中：



\* `main.py`：应用入口与主运行流程

\* `config.py`：非敏感运行配置

\* `prompts.py`：Task Brief System Prompt

\* `llm.py`：LLM 调用边界与 `LLMError`

\* `task\_brief.py`：JSON 解析、Schema Validation 与 `TaskBriefError`

\* `tests/`：pytest 自动化测试

\* `.env`：本机 Secret，不进入 Git

\* `.env.example`：环境变量模板

\* `requirements.txt`：项目直接依赖



\---



\## Environment



当前已验证环境：



\* OS：Windows

\* Shell：PowerShell

\* Python：`3.13.14`

\* Conda environment：`ai-agent-lab`

\* LLM Provider：DeepSeek

\* Model：`deepseek-v4-flash`

\* OpenAI-compatible SDK：`openai==3.0.0`

\* `python-dotenv==1.2.3`

\* `pytest==9.1.1`



\---



\## Setup



\### 1. 创建并激活 Conda 环境



```powershell

conda create -n ai-agent-lab python=3.13

conda activate ai-agent-lab

```



\### 2. 进入项目目录



```powershell

E:

cd E:\\ai-agent-practice

```



\### 3. 安装项目依赖



```powershell

python -m pip install -r requirements.txt

```



\### 4. 配置 API Key



在项目根目录创建：



```text

.env

```



内容：



```text

DEEPSEEK\_API\_KEY=<your-api-key>

```



不要将真实 API Key：



\* 写入 Python 源码

\* 写入 `README.md`

\* 提交到 Git



Git 中只保留：



```text

.env.example

```



\---



\## Run



运行应用：



```powershell

python main.py

```



程序会提示：



```text

请输入一个任务需求：

```



输入自然语言任务后，程序执行以下流程：



```text

User Input

&#x20;   ↓

System Prompt

&#x20;   ↓

LLM

&#x20;   ↓

JSON Output

&#x20;   ↓

JSON Parsing

&#x20;   ↓

Schema Validation

&#x20;   ↓

Validated Task Brief

```



成功时会输出类似：



```text

\[INFO] Sending request to LLM...

\[INFO] LLM response received.

\[INFO] Task brief validated.



=== Task Brief ===

Summary: ...

Deliverable: ...

Constraints: \[...]

Acceptance Criteria: \[...]

Missing Information: \[...]

```



\---



\## Structured Task Brief



当前 Task Brief 使用以下基本结构：



```json

{

&#x20; "summary": "string",

&#x20; "deliverable": "string",

&#x20; "constraints": \["string"],

&#x20; "acceptance\_criteria": \["string"],

&#x20; "missing\_information": \["string"]

}

```



应用会检查：



\* 输出是否为合法 JSON

\* 是否为 JSON Object

\* 必需字段是否完整

\* 是否存在额外字段

\* 字段类型是否正确



不符合 Schema 的模型输出会被拒绝。



\---



\## Error Boundaries



当前项目定义了两个主要应用异常。



\### `LLMError`



用于表示 LLM 调用层错误，例如：



```text

DEEPSEEK\_API\_KEY is not set.

```



\### `TaskBriefError`



用于表示 Task Brief 输出解析或校验失败，例如：



\* 模型输出不是合法 JSON

\* 缺少必需字段

\* 出现未允许字段

\* 字段类型错误



底层异常通过 Exception Chaining 保留，便于调试根因。



\---



\## Tests



运行全部自动化测试：



```powershell

python -m pytest -v

```



当前 Level 1 自动化测试基线：



```text

6 passed

```



当前 pytest 主要覆盖：



1\. 合法 Task Brief 可以正常解析

2\. 非法 JSON 被拒绝

3\. 缺失必需字段被拒绝

4\. 额外字段被拒绝

5\. 错误字段类型被拒绝

6\. 缺少 API Key 时产生 `LLMError`



当前测试主要属于：



> \*\*快速、确定性的 Unit Tests\*\*



真实 DeepSeek API 调用目前保留为手工端到端验收，不放入常规 pytest 单元测试中。



\---



\## Business Evaluation



除 pytest 外，Level 1 还使用固定业务 Case 检查 LLM 的语义行为。



当前主要 Evaluation Case 包括：



1\. CSV 编程任务

2\. 缺失论文正文的论文总结任务

3\. 信息完整的会议通知任务

4\. 带明确禁止项的用户注册需求

5\. 缺少关键参数的贷款计算任务



这些 Case 主要检查：



\* Grounding

\* Constraint Preservation

\* Missing Information Detection

\* Over-clarification

\* Field Classification

\* Generalization



需要注意：



> pytest 全部通过，并不代表 LLM 的业务语义输出一定完全正确。



确定性 Python 测试与 LLM Business Evaluation 是两个不同层次的验证。



\---



\## Secret Management



真实 Secret 保存在：



```text

.env

```



`.gitignore` 必须至少包含：



```gitignore

.env

\_\_pycache\_\_/

.pytest\_cache/

```



Git 中只允许保存：



```text

.env.example

```



`.env.example` 当前格式：



```text

DEEPSEEK\_API\_KEY=

```



\---



\## Current Architecture



当前 Level 1 应用数据流：



```text

.env

&#x20; │

&#x20; └── DEEPSEEK\_API\_KEY

&#x20;         │

&#x20;         ▼

&#x20;      main.py

&#x20;         │

&#x20;         ├───────────────┐

&#x20;         │               │

&#x20;         ▼               ▼

&#x20;     prompts.py       config.py

&#x20;         │               │

&#x20;         └───────┬───────┘

&#x20;                 ▼

&#x20;               llm.py

&#x20;                 │

&#x20;                 ▼

&#x20;            DeepSeek API

&#x20;                 │

&#x20;                 ▼

&#x20;            JSON Output

&#x20;                 │

&#x20;                 ▼

&#x20;          task\_brief.py

&#x20;                 │

&#x20;         Parse + Validate

&#x20;                 │

&#x20;                 ▼

&#x20;         Validated Python dict

&#x20;                 │

&#x20;                 ▼

&#x20;              main.py

```



当前项目仍然属于：



> \*\*LLM Application\*\*



而不是完整的：



> \*\*AI Agent\*\*



真正的 `Agent.run()`、Task State、Trace、Tool Calling、Memory、RAG、Planner / Executor 等能力将在后续 Level 中逐步实现。



\---



\## Current Status



\### Level 0



```text

COMPLETED

```



\### Level 1



```text

Final engineering acceptance in progress

```



Level 1 当前已完成：



\* 明确业务任务

\* Prompt 模块化

\* Configuration

\* LLM 调用层

\* Structured Output

\* Schema Validation

\* Exception Boundary

\* 最小 Observability

\* pytest

\* 6 个自动化测试

\* Business Evaluation Cases



最终 Git Baseline 建立后，Level 1 将正式标记为：



```text

COMPLETED

```
=======
# ai-agent-practice
learning
>>>>>>> 057a4d5e986628143f4ebf6fcdaf52edc3b42e94
