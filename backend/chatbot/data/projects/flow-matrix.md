---
title: "FlowMatrix — Transaction Graph Analytics and Fraud Detection"
tech: [Python, FastAPI, Vue 3, NetworkX, pandas, NumPy, SciPy, scikit-learn, SQLAlchemy, PostgreSQL, sentence-transformers, FAISS, PyTorch, Pinia, Vite]
github: https://github.com/VishalLa/6th-sem-project
year: 2026
---

## Overview

FlowMatrix is a full-stack transaction-analysis application for exploring suspicious account activity and possible money-laundering networks. It accepts transaction CSV data, builds directed account graphs, detects suspicious patterns, calculates account and fraud-ring risk scores, persists tenant-scoped results, and presents them in a Vue dashboard with a natural-language transaction chatbot.

## Problem it solves

Reviewing large transaction tables row by row can hide relationships between accounts. A single transfer may look ordinary, while cycles, clusters of many-to-one transfers, fast pass-through chains, shared devices, or connected accounts with incomplete KYC can reveal a broader pattern. FlowMatrix turns tabular transaction data into network and risk summaries so an analyst can investigate suspicious accounts and rings from both a graph and dashboard view.

The detector is a graph-based, statistical, and rule-based analysis system. It does not claim that a trained machine-learning classifier has determined that a transaction is criminal; its scores are investigation signals that need analyst review.

## Key features

- **CSV ingestion:** Accepts transaction files, maps flexible header names to canonical fields, cleans amounts/dates/booleans, validates required columns, and builds normalized transaction data.
- **Graph-based pattern detection:** Builds a transaction-level directed multigraph and a simpler account network, then looks for cycles, fan-in/fan-out activity, intermediary shells, cross-border chains, unverified-KYC clusters, round amounts, shared devices, new-account bursts, velocity spikes, and rapid movement.
- **Risk scoring:** Combines structural, behavioral, statistical, network, contextual, and legitimate-account signals into 0–100 account scores and Low/Medium/High risk bands.
- **Fraud-ring summaries:** Groups suspicious account patterns into named rings with member accounts, pattern types, network characteristics, and ring-level risk scores.
- **Interactive dashboard:** Shows analysis summaries, ring tables, an account graph, metrics, searchable transactions, and a chatbot with a companion results table.
- **Natural-language data questions:** Parses supported queries into structured operations such as filtering, counting, sorting, grouping, aggregation, and fraud-summary lookup, then executes those operations against the tenant's transaction data.
- **Optional semantic retrieval:** Creates tenant-specific sentence embeddings and FAISS indexes for transaction and fraud-summary documents, with build, statistics, search utilities, and index deletion endpoints.
- **Multi-tenant persistence:** Stores users, transactions, fraud-ring summaries, and report references under the authenticated user's tenant ID.
- **Authentication and reports:** Provides registration/login with JWTs, user-scoped data endpoints, JSON/CSV report downloads, and report cleanup.
- **Optional evaluation metrics:** When ground-truth labels are supplied, computes classification metrics such as precision, recall, F1, ROC-AUC, confusion matrix, and MCC.

## System architecture

The project is organized as a Vue single-page frontend and a FastAPI backend. The main full-pipeline flow is:

1. A signed-in user uploads a CSV from the Home view.
2. The FastAPI upload endpoint checks the tenant and forwards the file to `DataIngestionService`.
3. The ingestion service reads and normalizes the CSV, constructs the transaction graph, and invokes `MainEngine`.
4. The engine detects patterns, scores accounts, forms rings, and builds a report and summary.
5. The service persists normalized transactions and fraud-ring summaries under the current user's tenant ID, stores report data, and optionally creates embeddings and updates that tenant's FAISS index.
6. The frontend reloads the user's transactions and ring summaries for the summary, graph, metrics, and transaction pages.
7. Chat questions use the tenant's stored data and fraud summaries, then return a formatted answer and optional table rows to the chat UI.

The API also retains a legacy `/upload/detect` route for temporary multi-file analysis. The current dashboard uses `/upload/full-pipeline`, which persists results for later dashboard pages and chatbot access.

## Backend modules

| Module | Responsibility |
| --- | --- |
| `backend/main.py` | Creates the FastAPI application, configures CORS, registers authentication, user, detection, and chatbot routers, and initializes database tables for the development entry point. |
| `backend/core/config.py` | Loads environment-backed application, database, and vector-index settings, including the sentence-transformer model and storage paths. |
| `backend/api/auth.py`, `api/user.py`, `auth/` | Handle registration, login, current-user lookup, password hashing/verification, JWT creation, and resolving the authenticated tenant. |
| `backend/api/routes.py` | Exposes upload/detection, report listing/download/delete, session cleanup, paginated tenant transactions and rings, index deletion, and health endpoints. |
| `backend/api/chatbot_route.py` | Exposes chatbot query/session/dataset endpoints and vector-index build, statistics, deletion, and cache management. |
| `backend/graphs/build_graph.py` | Uses regular-expression header mapping to translate variable CSV column names into canonical transaction fields, cleans values, validates input, and builds a NetworkX `MultiDiGraph` plus an account-level `DiGraph`. |
| `backend/graphs/engine.py` | Implements `MainEngine`: detection algorithms, per-account feature aggregation, score calculation, thresholding, ring formation, report summaries, and optional ground-truth evaluation metrics. |
| `backend/graphs/validation.py` | Defines validation errors for missing or invalid transaction columns. |
| `backend/service/ingestion.py` | Main persisted pipeline: read/normalize a CSV, run detection, serialize outputs, insert transaction and ring records, create semantic documents, and manage tenant FAISS indexing. |
| `backend/service/run_pipeline.py` | Supports the original temporary-file, multi-file detection flow used by the legacy upload route. |
| `backend/service/download.py` | Lists tenant reports and serves JSON or CSV report downloads while enforcing report ownership. |
| `backend/service/chatbot_service.py` | Loads a user's database rows into dataframes, initializes/caches a tenant chatbot, connects embeddings and the vector store, indexes fraud summaries, and converts table responses for JSON. |
| `backend/service/embeddings/create_vector_db.py` | Wraps the configured sentence-transformer as a LangChain-compatible embedding provider, normalizes embeddings, forces CPU in deployment mode, and caches text vectors locally. |
| `backend/service/embeddings/fiass_calculate.py` | Manages per-tenant FAISS indexes: create/load, add documents with metadata, search with filters, report index statistics, persist artifacts, and delete indexes. |
| `backend/chatbot/` | Contains query preprocessing and analysis, domain vocabulary, table-query execution, optional vector retrieval, answer formatting, fallback behavior, and in-memory conversation context. |
| `backend/database/` and `backend/schema/` | Define SQLAlchemy models/session management and Pydantic request, response, user, report, and chatbot schemas. |

### Graph construction and detection strategy

`Graph` first maps input headers to canonical fields such as `sender`, `receiver`, `amount`, `timestamp`, country, KYC status, payment method, device ID, account age, transaction velocity, and round-amount flag. It preserves individual transfers as edges in a `MultiDiGraph` and creates an account-level `DiGraph` for topology checks. The engine precomputes account degrees, neighbor lists, transaction aggregates, and a sparse adjacency matrix for repeated scoring calculations.

The detector combines ten rule and topology-based signals:

| Detection rule | Pattern it is intended to surface |
| --- | --- |
| Cycle detection | Circular paths that return funds to an earlier account; optimized triangle detection and bounded searches for longer cycles. |
| Smurfing / fan-in and fan-out | Accounts receiving from or paying many distinct accounts. |
| Layered shells | Low-activity intermediary accounts between senders and later recipients. |
| Cross-border chains | Accounts and connected flows spanning multiple countries. |
| Unverified-KYC clusters | Connected groups containing accounts with missing, pending, or unknown verification. |
| Round amounts | Accounts with an unusually high share of round-value transfers. |
| Device sharing | Multiple accounts associated with the same device or IP identifier. |
| New-account bursts | Recently opened accounts with elevated transaction counts. |
| Velocity spikes | Accounts with unusually short gaps between transactions. |
| Rapid movement | Multi-hop flows that pass through several accounts within a short time window. |

The scoring system combines six dimensions using the documented weighting:

```text
Raw score = 0.30 × structural
          + 0.20 × behavioral
          + 0.10 × statistical
          + 0.10 × network
          + 0.20 × contextual
          - 0.20 × legitimate-account adjustment

Final score = 100 / (1 + exp(-5 × Raw score))
```

Structural score reflects pattern membership, behavioral/statistical signals reflect account activity and outlier behavior, network score propagates neighboring risk through a sparse adjacency representation, contextual score uses attributes such as KYC/country/device/age, and legitimate-account signals reduce risk for some established high-activity accounts. An adaptive threshold based on the score distribution selects suspicious accounts; scores are also grouped into Low, Medium, and High bands. Fraud-ring summaries combine member risk and ring structure for analyst review.

These rules are heuristics for screening. Ground-truth evaluation metrics are available only when labels are provided, and a high score should be treated as a lead to investigate rather than proof of wrongdoing.

## Chatbot and semantic retrieval

The chatbot combines structured dataframe analytics with optional vector search. This separation lets numerical questions be answered from actual rows and aggregations rather than from a generated guess.

1. `EnhancedQueryAnalyzer` normalizes the question, uses domain vocabulary and spelling/keyword helpers, identifies intent, columns, entities, filters, numeric conditions, sorting/grouping/aggregation needs, and can split supported multi-part questions into sub-questions.
2. It produces a query specification with an operation such as `COUNT`, `FILTER`, `SORT`, `AGGREGATE`, `GROUP_BY`, `CALCULATE`, `FRAUD_DETECT`, or `HELP`.
3. `DataExecutor` applies the filters and operations to the tenant's pandas dataframe. A separate fraud-summary executor answers ring/pattern questions from persisted ring summaries.
4. `RuleBasedAnswerConstructor` formats values, explanations, and tables; low-confidence or unsupported requests use `LowConfidenceFallback` rather than fabricated results.
5. `ConversationMemoryManager` stores per-session interactions in process memory and supplies follow-up context/suggestions. `ReasoningTracer` can record the steps used to handle a query.

For semantic retrieval, `CPUEmbeddings` uses the configured sentence-transformer (the documented default is `intfloat/e5-small-v2`) to create normalized vectors, and `FAISSVectorStore` keeps indexes scoped to each tenant. The ingestion service converts transactions and fraud summaries into searchable text documents with metadata. The retriever and vector-index endpoints support semantic lookup and index management. In the current query path, deterministic intent analysis and dataframe execution construct chatbot answers; the vector index is an optional semantic search facility rather than an LLM-generated answer engine.

## Database, API, and security

- FastAPI handles typed request validation and async endpoint execution. SQLAlchemy provides ORM models and async sessions for database operations; PostgreSQL via `asyncpg` is supported, with SQLite/local configuration available for development.
- SQL records include users, transactions, fraud-ring summaries, report metadata/JSON storage, and vector-index metadata. Tenant ownership is attached to each user's data and used by list, query, download, deletion, and chatbot operations.
- Passwords are hashed; authentication returns JWT bearer tokens. Protected API routes resolve the current user from the token before accessing tenant data.
- Pydantic schemas define API and persistence contracts, while database and vector operations are kept in service modules rather than the view components.
- The project has two backend start paths: `backend/start.sh` starts Uvicorn on port `10000`, while running `backend/main.py` directly initializes the development database and starts on port `8000`. The frontend API client currently targets `http://127.0.0.1:8000/`, so those settings need to agree when running the shell script.

## Frontend

The frontend is a Vue 3 single-page application built with Vite, Vue Router hash history, Pinia, and Axios.

| Frontend area | Responsibility |
| --- | --- |
| `src/main.js` and `App.vue` | Initialize Vue/Pinia/router and the shared application shell. |
| `src/router/index.js` | Routes to authentication, CSV upload, ring summary, graph, metrics, transactions, and chat pages; redirects unauthenticated users to login. |
| `src/services/api.js` | Central Axios client; attaches JWTs, handles expired/invalid sessions, and wraps auth, upload, transaction, ring, report, chatbot, and vector-index endpoints. |
| `src/stores/auth.js` | Manages login, registration, token persistence, profile loading, startup token validation, and logout. |
| `src/stores/results.js` | Holds transactions/reports/rings, computes dashboard metrics, normalizes legacy and database result shapes, and builds graph data for display. |
| `src/views/HomeView.vue` | CSV dropzone, full-pipeline action, progress state, and initial analysis summary. |
| `SummaryView.vue`, `GraphView.vue`, `MetricsView.vue`, `TransactionsView.vue` | Ring summaries, interactive account network, risk/transaction metrics, and searchable/paginated transaction data. |
| `ChatView.vue` and `components/ChatSidebar.vue` | Chat conversation interface with follow-up suggestions and an adjacent searchable, sortable, paginated, CSV-exportable result table. |
| `components/` | Reusable upload, navigation, summary/stat cards, and graph display. |

The UI shows upload progress and pipeline results, visually distinguishes risk categories, and lets analysts move between ring summaries, network topology, aggregate metrics, source transactions, and natural-language questions.

## Tech stack summary

- **Backend API:** Python, FastAPI, Uvicorn, Pydantic, pydantic-settings.
- **Detection and data:** pandas, NetworkX, NumPy, SciPy sparse matrices, scikit-learn evaluation metrics.
- **Storage and tenancy:** SQLAlchemy, PostgreSQL/asyncpg, SQLite development configuration, JWT, Passlib/bcrypt hashing.
- **Semantic retrieval:** sentence-transformers (`intfloat/e5-small-v2` by default), PyTorch, LangChain embedding interface, CPU FAISS indexes, normalized vectors and metadata filters.
- **Frontend:** Vue 3, JavaScript, Vite, Vue Router, Pinia, Axios, gh-pages deployment script.

## Challenges and what I learned

- **Finding risk in relationships:** A transaction graph reveals cycles, hubs, and short paths that are hard to identify from flat rows, but the graph must retain transaction attributes as well as account topology.
- **Balancing signals into interpretable risk:** Combining independent topology, activity, statistical, network, and contextual features gives a broader screening score; risk bands and ring summaries make those signals easier to review.
- **Controlling search cost:** Longer cycle and path searches can grow quickly, so the engine uses bounds, cached neighbor lists, sparse matrix operations, and limits on generated candidate patterns.
- **Handling inconsistent CSV schemas:** Real datasets use different header names and value formats. Header-pattern mapping and explicit normalization make supported files easier to ingest while clear validation errors expose missing required fields.
- **Separating numeric analysis from semantic search:** Exact counts and financial aggregates should come from the user's rows. A structured query plan and pandas executor keep those operations deterministic, while embeddings and FAISS provide a separate route for semantic document lookup.
- **Isolating customer data:** Authentication, tenant IDs, and tenant-specific report/vector operations must be applied consistently across uploads, chatbot data loading, downloads, and deletion.
- **Making graph results usable:** Analysts need both a ring-level overview and the path/account details behind it, so the UI combines summary tables, metrics, transaction rows, and a visual graph.
- **Keeping limitations visible:** Rule-based scores are screening signals, not proof of fraud. Ground-truth metrics are meaningful only when reliable labels are available.

## Project links

- **Source repository:** [6th-sem-project](https://github.com/VishalLa/6th-sem-project)

