---
title: Local Coding Agent
tech: [Python, LangGraph, LangChain, Ollama, OpenRouter, SambaNova, Groq, Pydantic, SQLAlchemy, PostgreSQL, Celery, Redis, Docker, BM25]
link: https://github.com/VishalLa/backend-agent
github: https://github.com/VishalLa/backend-agent
year: 2026
---

## Overview

Local Coding Agent is a Python coding assistant that routes requests to backend, ML/AI, Git, or algorithms specialists. Each specialist runs a LangGraph tool-use workflow with task-specific instructions and tools, confirmation gates for sensitive actions, optional isolated Git worktrees, and optional database persistence or Docker sandbox execution. It is primarily a reusable agent library with an interactive Rich terminal runner.

## Problem it solves

General coding assistants need to inspect and change code, but a single unrestricted agent is difficult to steer and risky to run against a real repository. This project separates work by task, limits each specialist to an allow-listed tool profile, asks before consequential operations, and can isolate changes in a scratch worktree. It also gives the models relevant project context through a local BM25 code search tool instead of requiring every source file to fit into one prompt.

## Key features

- **Four specialist agents:** Backend development, ML/AI and data work, Git operations, and algorithms/correctness-sensitive coding.
- **Automatic request routing:** Confident keyword rules select obvious requests; an LLM classifier handles ambiguous requests, with a deterministic keyword fallback if classification fails.
- **Tool-using agent workflow:** LangGraph coordinates model calls, confirmation checks, tool execution, retries, and final responses while preserving per-thread state.
- **Local-first model option:** Ollama supports local inference. Configurable API mode can fall through SambaNova, OpenRouter, Groq, and Ollama providers.
- **Human approval gates:** Shell execution, file mutations, deletion, Git push, and background process launch require approval by default. Approvals pause the graph and can be resumed using the original thread ID.
- **Repository-aware retrieval:** A dependency-free BM25 index searches local code and returns line-numbered snippets. It respects `.gitignore`, skips generated and secret-like paths, refreshes when files change, and keeps its cache outside the repository.
- **Optional Git worktree isolation:** Each conversation can work on its own scratch branch/worktree, then expose a diff for review before merge or discard.
- **Optional Docker execution sandbox:** Code can run in an ephemeral container with network disabled, a read-only root filesystem, resource limits, dropped Linux capabilities, and execution timeouts.
- **Optional conversation persistence:** SQLAlchemy stores sessions, messages, tool calls, approvals, summaries, sandbox runs, memory facts, agent-file versions, and provider usage. Celery and Redis queue persistence events.
- **Context management and recovery:** Long histories are summarized with a local Ollama model when context limits are reached; provider-specific input sizing, retry handling, and tool-call repair help recover from common model failures.
- **Evaluation and operations helpers:** A local eval harness measures case coverage and latency; launcher and Ollama scripts simplify local runs and model configuration.

## Architecture and request lifecycle

1. **Entry point:** `main.py` starts the Rich CLI, reads configuration, and creates one `AgentRunner`. A caller can also use the runner as a Python library.
2. **Routing:** The runner uses a selected agent key or `TaskRouter` to select a specialist. Each graph is constructed lazily, so unused agents do not initialize their model or tools.
3. **Scoped setup:** `task_profile.py` maps a specialist to its model setting and allowed tool names. `BaseAgent` filters the tool registry against this profile, loads the matching Markdown prompt, and binds the approved tools to the model.
4. **Graph execution:** The graph sends the system prompt and conversation state to the model. If the model returns tool calls, the graph validates/deduplicates them and checks confirmation policy before execution.
5. **Approval and tools:** A protected call returns a structured interrupt payload rather than running. After approval, the same agent/thread resumes, runs the tool, appends its result, and loops back to the model. The loop ends with a final answer, an error/cancellation, or the configured iteration limit.
6. **Optional isolation and persistence:** When enabled, project tools point to a per-conversation Git worktree. Graph events can also be written through `AgentStorage` to the database persistence service.

The compiled LangGraph graphs use an in-memory checkpointer. Keeping the same `AgentRunner` alive is necessary to resume confirmation interrupts and retain conversation state during the process lifetime. Database conversation history is an optional persistence layer; it is distinct from the graph checkpointer.

## Specialist agents and tool strategy

| Agent | Focus | Typical tools |
| --- | --- | --- |
| `backend` | Flask/FastAPI APIs, application logic, integrations, and tests | Shell, file editing, directory and code search, web search, HTTP requests, OpenAPI inspection, optional sandbox |
| `ml` | Model/data workflows and experiments | File and code search, web search, persistent Jupyter kernel, GPU status, background jobs/logs, optional sandbox |
| `git` | Version-control inspection and operations | Repository search, status/diff/log, branch/checkout, commit, and push |
| `algorithms` | Algorithm implementation and correctness/complexity-sensitive changes | Shell, file editing, code search, web search, HTTP/OpenAPI inspection, optional sandbox |

The registry in `agent/tools/__init__.py` defines concrete LangChain tools. `agent/task_profile.py` applies a second allow-list per agent; an empty filtered toolset is an error rather than a reason to fall back to unrestricted tools. Prompts in `agent/graphs/md/` describe the role and expected working style. New specialists can subclass `BaseAgent`, supply a task mode and prompt, and receive the shared graph behavior without implementing a separate loop.

## Backend modules and responsibilities

| Module | Responsibility |
| --- | --- |
| `config.py` | Pydantic settings for provider credentials and URLs, per-agent model names, context/retry limits, confirmation policy, PostgreSQL, and Celery. Environment loading is supported through `Config.from_env()`. |
| `agent/__init__.py` | Public orchestration interface: agent catalog, `TaskRouter`, lazy specialist creation, run results, thread continuation, confirmation resume, and worktree lifecycle. |
| `agent/task_profile.py` | Maps each task mode to its model setting and tool-name allow-list; filters the global registry. |
| `agent/graphs/base_graph.py` | Shared LangGraph implementation for prompts, model/tool calls, retries, confirmation routing, state updates, logging, context recovery, and checkpointed execution. |
| `agent/graphs/backend_graph.py`, `ml_graph.py`, `git_graph.py`, `algo_graph.py` | Thin role-specific subclasses that set the task mode and use the corresponding prompts and tools. |
| `agent/graphs/helper.py` | Shared helpers for provider error classification, retry delays, project-root path enforcement, leaked tool-call repair, bounded tool output, and read-only-loop detection. |
| `agent/confirmation.py` | Defines which tools need approval, serializes confirmation requests and decisions, and implements the Rich CLI approval interaction. |
| `agent/llm.py` | Builds task-specific LangChain model clients, binds tools, caches clients, and performs explicit provider fallback with context-aware input sizing and provider failure logging. |
| `agent/context_window.py` | Estimates message size, preserves recent turns, summarizes older messages with local Ollama when needed, and has a bounded truncation fallback. |
| `agent/codebase_index.py` | Builds and refreshes the local line-aware BM25 code index, applies ignore rules, caches it in temporary storage, and formats ranked search results. |
| `agent/worktree.py` | Creates a scratch branch/worktree for a conversation and supports worktree listing, diff summaries, merge, discard, and cleanup. |
| `agent/storage.py` | Adapts graph state and lifecycle events into validated persistence events for sessions, messages, tool calls, and approval decisions. |
| `agent/eval.py` | Runs a small evaluation suite and scores response keyword coverage and elapsed time for local-model comparisons. |
| `agent/tools/` | Implements shell, filesystem, ripgrep/codebase search, web search, HTTP/OpenAPI, Git, Jupyter, system/background-process, and optional sandbox tools. |
| `schema/agent_schema.py` | Pydantic models for graph state, agent results, and confirmation messages/decisions. |
| `schema/database_schema.py` | Validates the structured persistence payloads sent to the database service. |
| `log/log_event.py` | Writes best-effort structured JSON-lines lifecycle and diagnostic events without making logging failures fatal. |

## Tool confirmation and safety design

The confirmation module classifies actions before the graph executes a model-requested tool. Shell commands, file writes/edits/appends, deletion, Git push, and background process launches require explicit approval by default; read-only local actions can proceed without an extra prompt. An optional configuration can require approval for every tool. If a model prints a tool call as plain text and the system repairs it into a structured call, the repaired action also receives an approval check unless it is read-only.

Confirmation uses LangGraph interrupts so the agent does not block inside the reasoning loop waiting for terminal input. The CLI displays the tool name, reason, and arguments, then resumes with a validated approval/denial object. Non-interactive CLI sessions deny pending actions when no controlling terminal is available. Tool profiles, project-root path checks, output limits, loop/iteration limits, and optional sandbox isolation provide additional boundaries.

The sandbox is intended for self-contained execution that does not need host project files. It is a separate FastAPI service inside Docker; the manager builds and starts a temporary container, checks its health, sends code, captures bounded output, enforces timeout/resource settings, and removes it afterward. The Git specialist intentionally has no sandbox execution tool.

## Codebase retrieval (BM25)

`agent/codebase_index.py` provides local lexical retrieval for code without requiring a vector database or embedding service. It tokenizes eligible project files into overlapping, line-aware chunks, computes BM25 relevance, and returns source paths with line ranges and snippets. On later searches it checks file fingerprints and `.gitignore` changes so only stale data needs rebuilding. Gitignored files, environment files, generated content, and common dependency/build directories are excluded, and the serialized index stays outside the repository in the operating system's temporary directory.

This is a lightweight retrieval-augmented code search feature rather than a hosted document RAG service: retrieved source excerpts are returned through the `search_codebase` tool and become context for whichever specialist is working.

## Model provider and context strategy

The project can run locally with Ollama or use an API provider configuration. Local configuration defaults to a tool-calling DeepSeek Coder variant, with an optional Q4_K_M quantized model setting. API configuration uses a provider fallback sequence; each available provider is attempted explicitly, failures are logged per provider, and the response records which provider succeeded. Before each attempt, `FallbackChatModel` fits the conversation to that provider's context budget to avoid passing a payload sized for a much larger model into a smaller local context window.

`ContextWindowHandler` estimates message/token cost, including tool overhead, keeps recent conversational turns intact, and compresses older history with a local Ollama summarizer when the context budget is exceeded. The shared graph also bounds tool outputs and retries recoverable provider/tool-call errors rather than looping indefinitely.

## Optional persistence layer

`database/` uses SQLAlchemy with PostgreSQL as the configured persistent backend and SQLite as a convenient local default. `DatabaseManager` creates the engine and sessions, initializes the schema, performs transactions with rollback-on-error, and exposes a health check. ORM tables capture sessions, messages, tool calls, sandbox runs, confirmation requests, summaries, structured memory facts, versioned agent files, and provider usage.

`AgentStorage` maps in-memory graph events into JSON-safe schema payloads. `database/service/persistence.py` validates each named event and applies it in a short SQLAlchemy transaction. `database/service/tasks.py` provides a Celery task to persist events asynchronously through Redis. The main agent run can function without this integration; persistence is opt-in and configured by passing a storage adapter to `AgentRunner`.

## CLI and configuration

The current built-in interface is an interactive Rich CLI, not a bundled web frontend. It supports automatic routing or a pinned specialist, a project root, and optional worktree isolation:

```bash
python3 main.py
python3 main.py --agent backend --project /path/to/repo
python3 main.py --worktree --project /path/to/repo
```

`Config.from_env()` loads provider and runtime settings. The README documents API keys for API-provider mode; local Ollama mode can be selected without those API calls. Database persistence needs a PostgreSQL URL, and sandbox execution needs a running Docker daemon. `run.sh`, `run_ollama.sh`, and `validate.sh` support local setup, model startup/inspection, and evaluation.

## Tech stack summary

- **Language and validation:** Python 3.13+, Pydantic, pytest.
- **Agent orchestration:** LangGraph graphs, LangChain message/tool abstractions, task-specific prompts, and in-memory graph checkpointing.
- **Models:** Ollama for local inference and summarization; LangChain OpenAI-compatible clients for configured SambaNova, OpenRouter, and Groq APIs.
- **Retrieval:** Custom dependency-free BM25 indexing with line-aware snippets and filesystem fingerprint freshness checks.
- **Tools:** Python subprocess and filesystem utilities, ripgrep, HTTPX/Requests, DuckDuckGo search, Jupyter/IPython, and Docker SDK.
- **Persistence and queueing:** SQLAlchemy, PostgreSQL (or local SQLite), Celery, and Redis.
- **Isolated execution:** Docker, FastAPI, and Pydantic request/response schemas inside the sandbox service.
- **CLI and diagnostics:** Rich terminal components, JSON-lines event logging, and a simple local evaluation harness.

## Challenges and what I learned

- **Making agent behavior task-specific:** A specialist is only useful if the model, prompt, and available tools agree. Centralizing profiles and filtering twice keeps each role's capability surface predictable.
- **Pausing safely for human decisions:** Tool approval must suspend and later resume a graph without losing its state. Structured interrupt payloads and thread IDs let a caller approve or deny actions without putting blocking input inside the agent loop.
- **Supporting models with different tool and context behavior:** Providers vary in context length and tool-call reliability. Explicit fallback iteration, per-provider message sizing, bounded retries, and repaired-call checks make failures visible and recoverable.
- **Finding code under limited context:** A repository is too large to include in every model request. BM25 retrieval supplies relevant line-numbered snippets while keeping indexing local, fast, and independent of an embedding service.
- **Keeping automated edits reviewable:** A per-thread Git worktree separates an agent's changes from the active project tree and gives the user a diff plus explicit merge/discard choices.
- **Containing code execution:** Running model-suggested code requires a narrower environment than the host. Docker resource limits, no network, a read-only root filesystem, and automatic cleanup reduce the sandbox's reach.
- **Preserving context without unbounded prompts:** Rolling summaries keep recent exchanges and condense older history so context recovery can work across different provider limits.
- **Separating optional services from the core loop:** Database storage and sandbox execution can be enabled independently, keeping the core runner usable as a library or CLI without requiring every integration.

## Project links

- **Source repository:** [VishalLa/backend-agent](https://github.com/VishalLa/backend-agent)

