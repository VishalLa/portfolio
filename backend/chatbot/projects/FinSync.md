---
title: FinSync — Bank Reconciliation and Accounting Platform
tech: [Vue 3, Vite, Pinia, Tailwind CSS, Python, Flask, Celery, Redis, PostgreSQL, SQLAlchemy, Ollama, PaddleOCR]
link: https://bank-rec-frontend.vercel.app
github: "https://github.com/VishalLa/finsync-backend"
year: 2026
---

## Overview

FinSync is a web application for reconciling a business ledger against bank statements and managing related accounting workflows. It combines a Vue frontend, a Flask API, background processing workers, a multi-stage transaction matcher, PDF/OCR ingestion, and an accounting ledger pipeline that supports Indian GST and TDS reporting.

## Problem it solves

Manually comparing bank statements with accounting records is repetitive and error-prone. Transactions may differ in posting date, narration, amount formatting, or grouping: one bank transfer may correspond to several ledger rows, and a bank fee may not yet have a ledger entry. FinSync automates the high-confidence comparisons, surfaces ambiguous cases with context, and lets a person inspect suggested matches and journal entries before posting them.

## Key features

- **Bank reconciliation:** Upload a ledger and bank statement, run reconciliation in the background, review saved runs, inspect matched and unmatched transactions, and export an Excel report or raw result data.
- **Progressive transaction matching:** Apply deterministic rules first, use remembered recurring patterns, optionally ask a local language model to resolve harder cases, and preserve uncertain cases for review.
- **PDF document ingestion:** Extract text and tables from digital and scanned PDFs, classify bank or ledger documents, reconstruct transaction rows, validate balances, and produce normalized CSV data for downstream workflows.
- **Accounting workflows:** Create journal entries from bills, post entries to a general ledger, and generate trial balance, cash book, GST summaries, GSTR-1 data, TDS registers, Form 26Q data, creditor ageing, and year-end closing entries.
- **Bill processing:** Submit bill images or PDFs for extraction and processing, or run a bill-to-bank workflow that creates bank-facing ledger rows and reconciles them against a statement.
- **Review and reporting UI:** Explore reconciliation runs and match breakdowns, inspect unreconciled items, review suggested journal entries, browse accounting screens, and download reports.
- **Accounts and access controls:** Register and verify accounts, sign in with JWT-based authentication, scope run history to the authenticated user, and apply route-level rate limits and reconciliation submission quotas.

## How the system is organized

The backend is split into domain-focused packages so HTTP handling, document parsing, matching, accounting rules, database access, and report generation have distinct responsibilities.

| Backend package | Responsibility |
| --- | --- |
| `api/` | Flask blueprints for authentication, reconciliation, bills, ledger endpoints, pipelines, and reports. Validates requests and dispatches work. |
| `app/shared/` | Shared settings, storage paths, queue message formats, status and failure helpers, logging, security utilities, rate limiting, and run quotas. |
| `entry_point/` | Loads and normalizes bank and ledger inputs. Its OCR package handles PDF page extraction, classification, parsing, validation, and evaluation. |
| `matcher/` | Runs the staged reconciliation engine and packages its results, confidence, warnings, proposals, and review queues. |
| `ledger/` | Accounting domain logic for journal construction, double-entry posting, TDS, GST, GSTR-1, and ledger reports. |
| `service/` | Owns PostgreSQL access, persistence, user operations, pipeline orchestration, report creation, and database-backed tasks. |
| `database/` and `schema/` | SQLAlchemy models and typed/domain data contracts used to store and pass accounting and reconciliation data. |

### Backend technology and architecture

- **Python and Flask** provide the HTTP API and domain implementation. Flask blueprints group endpoints by feature, while Pydantic-backed schemas and request validation help keep file and data contracts explicit.
- **Celery and Redis** move reconciliation, OCR, bill, and report work out of the request-response path. The API returns task/run identifiers; the frontend polls lightweight status endpoints and loads full results after processing completes.
- **PostgreSQL and SQLAlchemy** persist users, reconciliation runs, source transactions, matches, ledger data, and related records. Database credentials are concentrated in the service worker; API, parsing, and matcher processes communicate through queued messages and shared storage.
- **Shared file storage** keeps uploaded inputs, normalized intermediate data, and generated reports. Queue messages carry identifiers and storage references rather than large files or complete result payloads. Workers handling a run must see the same storage volume.
- **Optional Ollama integration** provides local LLM assistance for ambiguous matches and journal-draft descriptions. Core exact and heuristic matching can still run without AI enabled or available.
- **PaddleOCR, pdfplumber, OpenCV, and pandas** support scanned and text-based PDF extraction, image preprocessing, structured row reconstruction, and tabular data handling.
- **openpyxl** is used to produce downloadable spreadsheet reports. JWT authentication, password hashing, email verification, CORS configuration, and Redis-backed rate limits support the web API.

### Asynchronous reconciliation flow

1. The signed-in user uploads a ledger file and a bank statement through the frontend. The API validates the request, stores the files, creates a run, and enqueues parsing work.
2. The entry worker detects the input format, loads CSV/XLSX rows or runs the PDF ingestion flow, normalizes transactions into the shared schemas, and saves intermediate results.
3. The service worker stores the run and parsed source rows before matching starts. Persisting source rows first allows match results to reference stable database records.
4. The matcher worker runs the reconciliation pipeline against the normalized ledger and bank rows, then saves result artifacts for the service stage.
5. The service worker persists matches, audit items, unmatched rows, warnings, and run status, and prepares report output as needed.
6. The frontend polls run status, then loads the result view with a summary, match breakdown, reviewable suggestions, and report download actions.

This separation keeps long-running parsing and matching away from API requests and gives each worker a clear boundary. The service layer owns database operations; input and matcher workers do not need direct database credentials.

## Reconciliation matcher: modules and strategy

The matcher is deliberately staged. Each stage consumes only the rows left unmatched by earlier stages, so inexpensive and explainable checks get first chance to resolve a transaction.

| Stage/module | What it does and why it is used |
| --- | --- |
| `same_side_detect.py` | Samples amount pairs to infer whether ledger debits align with bank debits or credits. A confident disagreement with the configured orientation raises a warning; it does not silently change the caller's setting. |
| `exact_match.py` | Matches compatible direction, calendar date, and amount. It prefers matching IDs or extracted UTR/payment references, then allows date-and-amount matches. Amount comparisons use integer paise to avoid floating-point currency errors, and results record the confirmation method. |
| `fuzzy_matcher/fuzzy_match.py` | Applies ordered, deterministic strategies for timing differences, outstanding checks, bank charges, narration similarity, transposed digits, rounding, returned items, interest, tax/discount differences, and zero-sum/grouped entries. It also flags reversal-like or suspicious rows for investigation. |
| `fuzzy_matcher/relationship.py` | Handles one-to-many, many-to-one, and many-to-many relationships when several transactions balance as a group. Candidate sizes and search work are bounded to keep combinatorial matching manageable. |
| `fuzzy_matcher/subset_sum.py` | Supports bounded amount-combination searches for grouped transaction candidates. This helps find split settlements while controlling the amount of search work. |
| `fuzzy_matcher/business_calendar.py` | Provides business-day and holiday-aware date calculations for timing rules, including Indian bank holidays. |
| `memory_match.py` | Stores normalized ledger-counterparty/narration signatures from prior accepted matches. Repeated, amount- and direction-compatible patterns can be recognized in later runs. Backends include in-memory, JSON file, and SQLAlchemy implementations. |
| `ai_matcher/ai_matcher.py` and `ai_utils.py` | Optionally ask an Ollama model to choose among pre-filtered, amount/date/direction-eligible candidates. Structured output is parsed and validated; confidence thresholds, known candidate IDs, and deterministic amount/direction “bouncer” checks guard against invented or invalid matches. |
| `residual_reconciler.py` | Classifies leftovers as possible timing, split, missing-entry, or unclassifiable items. It resolves bounded timing/split cases and can draft journal-entry descriptions for a human to approve. |
| `utils/confidence.py` | Normalizes match confidence and summarizes match-quality statistics so downstream UI and review flows can explain how matches were produced. |
| `base.py` and `__init__.py` | Define shared matcher state, tolerances, direction helpers, and the top-level orchestration that combines phase outputs, warnings, proposals, and residuals. |

### Why use several matching strategies?

An exact-only matcher would miss valid transactions that clear a few days later, use a different narration, or are posted as a group. A fuzzy-only or LLM-only matcher would be harder to audit and could accept plausible but incorrect pairs. FinSync therefore uses rules with traceable reasons for routine cases, bounded relationship searches for grouped transactions, reusable memory for recurring cases, and optional AI only for eligible ambiguous candidates. Low-confidence or contradictory cases remain visible for human review instead of being treated as certain matches.

The model is not allowed to create an unrestricted match from the full transaction universe: candidate filtering and deterministic validation constrain its role. AI matching can be disabled, and a failure to initialize the optional local model leaves residual transactions for the remaining reconciliation/review behavior.

## Ledger and accounting modules

The `ledger/` package models a double-entry accounting workflow and derives reports from posted journal lines.

| Module | Responsibility |
| --- | --- |
| `journal.py` | Converts purchase, sales, purchase-return, and sales-return bill data into balanced debit/credit journal entries. Also builds GST settlement entries and optional year-end closing entries. |
| `tds.py` | Detects likely TDS sections from descriptions, tracks per-deductee and per-section thresholds for a financial year, adjusts payable journal lines, records TDS entries, and supports deposit tracking and quarterly Form 26Q output. |
| `general_ledger_class.py` | Provides the in-memory `GeneralLedger` and account postings. Posting journal entries creates/updates accounts and records particulars based on the other side of each entry. |
| `ledger.py` | Builds the ledger and computes trial balance, GST input/output summaries and set-off, cash book, and creditor ageing. It also exposes a slimmer ledger-building path when the full reporting pipeline is not needed. |
| `opening_balances.py` | Loads opening balances and manual opening journals, resolves account names against the chart of accounts, and balances opening entries against capital where necessary. |
| `gstr1.py` | Builds outward-supply GSTR-1 data from sales bills, including B2B, B2C large, nil/exempt/non-GST, HSN summary, totals, and data-quality warnings. |
| `__init__.py` | `build_complete_ledger()` coordinates opening balances, journal creation, TDS processing, posting, optional book closing, and downstream report generation. |
| `helper.py` | Shared parsing and safe conversion helpers used by ledger calculations. |

The underlying data contracts live in `schema/`: account/group types, debit-credit lines, journal entries, ledger postings, trial balance and GST result structures, TDS records, and Form 26Q structures. Keeping these records explicit makes the accounting operations and report outputs easier to validate and pass between modules.

## PDF/OCR ingestion strategy

The OCR package handles digital PDFs and scanned statements through a mixed extraction path. It first uses `pdfplumber` text and word coordinates where the page contains usable text. Sparse-text pages, or all pages when OCR is forced, are rasterized and sent through PaddleOCR; OpenCV preprocessing supports deskewing and denoising. Extracted text, confidence, and bounding boxes are preserved so table columns can be reconstructed across pages and sources.

Document classification chooses a parser for supported bank formats, a unified ledger format, or a generic fallback. Parsed rows are normalized to bank/ledger schemas and written with sidecar metadata and warnings. Validation checks transaction totals and running balances; problematic PDFs can be quarantined rather than silently handed to reconciliation. OCR dependencies are loaded only for the OCR path, so ordinary CSV loading does not require the OCR runtime.

## Frontend

The frontend is a single-page application built with Vue 3, Vite, Vue Router, Pinia, Axios, Tailwind CSS, and a small amount of custom CSS. Bootstrap is also present as a dependency. The main application shell and layout provide shared navigation, while route-level views and reusable components keep each workflow modular.

| Frontend module | Responsibility |
| --- | --- |
| `src/router.js` | Defines routes for authentication, reconciliation, run results, journal, ledger, TDS, GSTR-1, and bills. It bootstraps authentication and protects private routes. |
| `src/api/axios.js` and `reports.js` | Configure the API base URL, attach the saved bearer token, handle common API errors, and download generated reports. |
| `src/stores/auth.js` | Holds authentication state and account actions. |
| `src/stores/reconciliation.js` | Uploads reconciliation files, starts runs, polls lightweight task status, fetches prior runs, approves suggested journal entries, and requests reconciliation reports. |
| `src/stores/ledgerSuite.js` | Loads accounting views, requests GSTR-1/bill work, polls tasks, and exports ledger, journal, TDS, and GSTR-1 reports. |
| `src/stores/toast.js` | Manages user-facing success and error notifications. |
| `src/views/` | Supplies the landing/upload and run-history experience, result review, authentication, ledger, journal, TDS, GSTR-1, and bill screens. |
| `src/components/` | Reuses layout/shell, upload dropzone, data grid, statistics card, match breakdown, loading, modal, toast, and journal-entry review components. |

The reconciliation screen validates file types and required inputs, exposes the optional AI-matching toggle, and shows asynchronous progress. Results present a summary and match categories, separate unreconciled ledger and bank rows, allow review of proposed journal entries, and provide Excel/JSON exports. The accounting screens request data from focused API endpoints and support report downloads.

## Data, API, and security practices

- API endpoints require bearer tokens for protected operations. The frontend attaches the token through an Axios request interceptor, and the router redirects unauthenticated users to sign-in.
- Run history is requested for the authenticated account; the API checks the JWT identity against the requested user ID.
- API-level validation and upload checks reject missing or unsupported inputs before queueing work.
- Redis-backed rate limits distinguish authentication, ordinary requests, heavy operations, and polling. Reconciliation submissions also have an active-run quota.
- Queue payloads favor task IDs and storage references over large files. Shared storage is required across workers in the current deployment design.
- Generated suggestions are explicitly reviewable; approval is a separate action from generating the suggestion.

## Tech stack summary

- **Frontend:** Vue 3, JavaScript, Vite, Vue Router, Pinia, Axios, Tailwind CSS, custom CSS, Lucide icons.
- **Backend:** Python 3.10+, Flask, Pydantic, SQLAlchemy, Celery, Redis, PostgreSQL.
- **Matching and AI:** Deterministic Python rules, RapidFuzz text similarity, bounded subset/group searches, optional LangChain/Ollama integration (`gemma3:4b` by default in the project configuration).
- **Documents and reports:** pdfplumber, PaddleOCR, PaddlePaddle, OpenCV, pandas, openpyxl.
- **Operations:** Docker/Compose, Gunicorn configuration, Redis queues, shared persistent file storage.

## Challenges and what I learned

- **Designing matching as a pipeline:** Different transaction problems need different techniques. Ordering strict rules before fuzzy, group, memory, and AI stages improves efficiency and keeps match reasons explainable.
- **Controlling false positives:** Similar text is not enough to prove a financial match. Candidate filters, direction/date/amount checks, integer-paise comparisons, confidence thresholds, one-to-one consumption, and a human review queue provide several independent safeguards.
- **Handling many-to-many cases:** Group reconciliation can grow combinatorially. Bounding candidate sizes and node/search budgets makes the search useful without allowing it to become unbounded.
- **Making asynchronous processing reliable:** Reconciliation and OCR can outlast an HTTP request. Celery tasks, Redis status, persisted source rows, stable run IDs, and shared file references give the frontend a way to report progress while workers process data.
- **Extracting data from inconsistent documents:** Digital PDFs and scanned statements require different extraction paths. Preserving page coordinates and OCR confidence, validating totals and balances, and recording warnings helps avoid treating uncertain extraction as clean input.
- **Representing accounting correctly:** Double-entry posting, opening balances, GST set-off, TDS threshold tracking, and period-specific returns need explicit data structures and clear separation between transaction creation and reporting.
- **Separating responsibilities:** Keeping API, matcher, entry/OCR, service/database, and ledger concerns in separate packages makes boundaries easier to understand and lets workers avoid dependencies they do not need.
- **Building a review-oriented UI:** Users need to see why transactions matched and what remains unresolved. Match breakdowns, audit items, raw results, and editable journal suggestions make automation inspectable.

## Project links

- **Live demo:** [FinSync frontend](https://bank-rec-frontend.vercel.app)
- **Source repository:** [repo](https://github.com/VishalLa/finsync-backend)