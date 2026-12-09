# Autonomous Case Resolution Agent

**Planning, adversarial defense and self-improving routing for multi-channel customer cases (n8n, Groq, Supabase/PostgreSQL).**

## Contents

- [Overview](#overview)
- [Project Demo](#project-demo)
- [Problem Statement](#problem-statement)
- [Solution](#solution)
- [Key Capabilities](#key-capabilities)
- [System Architecture](#system-architecture)
- [How the System Works](#how-the-system-works)
- [Workflow Architecture](#workflow-architecture)
- [Technology Stack](#technology-stack)
- [Database Overview](#database-overview)
- [Security and Authorization](#security-and-authorization)
- [Human-in-the-Loop Mechanism](#human-in-the-loop-mechanism)
- [Self-Improving Routing](#self-improving-routing)
- [Testing and QA](#testing-and-qa)
- [Repository Contents](#repository-contents)
- [Setup and Deployment Information](#setup-and-deployment-information)
- [Current Limitations](#current-limitations)
- [Documentation References](#documentation-references)
- [Author](#author)

## Overview

The Autonomous Case Resolution Agent turns inbound customer messages from a webhook, e-mail (IMAP) and Telegram into planned, authorized and auditable case resolutions. It exists to automate routine support work (order status, refund requests, quotes) without giving an LLM control over permissions, prices or money.

An LLM only proposes a short task plan. Everything that grants access or produces customer-facing facts is deterministic: PostgreSQL functions validate the plan, enforce the authorization policy and compute amounts and wording. Refund requests and quotes are stored as pending and wait for a named human, because they are consequential and cannot be safely decided from message text alone.

> **Repository scope.** This is a documentation and architecture release. It contains diagrams and written descriptions of a separately developed n8n/PostgreSQL system; its workflow exports, SQL migrations, application code, and original tests are not included. Implementation behavior described below is therefore not independently verifiable from this checkout. The historical test results are developer-reported and were not rerun for this release.

## Project Demo

[Watch the Project Demo on YouTube](https://youtu.be/m-Ad-fbN0P0)

## Problem Statement

Small support teams receive refund, order-status and quote requests across several channels. Connecting an LLM agent directly to those channels creates risks: prompt injection, exposure of another customer's data, unauthorized refunds and uncontrolled model cost. Handling everything manually avoids those risks but is slow.

## Solution

- **LLM plans, SQL decides.** The Supervisor requests a 1 to 6 task plan in a strict JSON schema; `fn_create_plan` validates intents, specialists, dependencies and computes risk itself.
- **Layered input and output controls.** A rule-based sanitizer screens messages before the LLM sees them; flagged messages skip the LLM. Replies are templates checked by an output guard and a delivery gate.
- **Deterministic authorization.** Ownership, status, balance, refund window and limits are checked in SQL and never read LLM text.
- **Human approval.** Refund requests and quotes are stored as pending; only a named human reviewer can approve or reject.
- **Budgeted LLM gateway.** Per-customer and global monthly budgets, estimated cost per call, controlled fallback model, usage ledger.
- **Bounded learning.** Routing outcomes are recorded; the optimizer can only propose confidence-threshold changes within bounds.

## Key Capabilities

| Described capability (implementation sources are not included) | Documentation reference | Further reading |
|---|---|---|
| Multi-channel ingestion (webhook, IMAP, Telegram) | [Architecture](ARCHITECTURE.md) | [System design](SYSTEM_DESIGN.md) |
| Identity resolution and task planning | [Architecture](ARCHITECTURE.md) | [Agent planning](AGENT_PLANNING.md) |
| Authorization and input/output defense | [Adversarial defense](ADVERSARIAL_DEFENSE.md) | [Security and privacy](SECURITY_AND_PRIVACY.md) |
| Task dependency and specialist handling | [System design](SYSTEM_DESIGN.md) | [Agent planning](AGENT_PLANNING.md) |
| Human review and routing feedback | [Self-improving routing](SELF_IMPROVING_ROUTING.md) | [Project overview](PROJECT_OVERVIEW.md) |
| Budgeting, tracing, and audit records | [System design](SYSTEM_DESIGN.md) | [Database documentation](DATABASE_DOCUMENTATION.md) |

## System Architecture

[![System architecture](system-architecture.png)](system-architecture.png)

These diagrams represent the documented design; underlying workflow and SQL sources are not published here. The system diagram is available as [PNG](system-architecture.png), [SVG](system-architecture.svg), and [Mermaid](system-architecture.mmd). The call graph is available as [PNG](workflow-call-graph.png), [SVG](workflow-call-graph.svg), and [Mermaid](workflow-call-graph.mmd). See [Architecture](ARCHITECTURE.md).

## How the System Works

**Inbound channels → Identity resolution → Input sanitization → AI planning → Deterministic validation → Task execution → Output evaluation → Authorized delivery**

1. **Inbound channels.** Webhook, IMAP and Telegram workflows normalize each message and call `SW_Process_Inbound`.
2. **Identity resolution.** `SW_Identity` maps the channel identity to a customer; the message is stored once (idempotent key) and attached to a case by thread.
3. **Input sanitization.** `fn_sanitize_message` produces a cleaned copy and an injection flag. Unchecked text never reaches the LLM; flagged input escalates the case without any LLM call.
4. **AI planning.** `SW_Supervisor_Plan` asks the model for a task plan through the budgeted `SW_Groq_Call` gateway.
5. **Deterministic validation.** `fn_create_plan` accepts or rejects the plan and computes risk and approval flags in SQL.
6. **Task execution.** `SW_Execute_Case` loops `SW_Run_Task`: dependency-aware claiming, a routing-confidence gate, then a handler. Tool calls go through SQL authorization.
7. **Output evaluation.** A template reply is composed from database results and checked by `fn_evaluate_response`.
8. **Authorized delivery.** `fn_prepare_delivery` re-runs the guard, takes the destination from the database and allows the send; Telegram or SMTP is used (a recorded dry run in test mode).

Human review runs alongside this flow: pending refunds and quotes are decided through `WF_Review_Webhook`, followed by a decision notice that has its own guard.

## Workflow Architecture

The design documentation describes 31 workflows. This repository includes a Mermaid source, PNG, and SVG diagram for each workflow. These are design artifacts, not the workflow exports themselves.

<details>
<summary><b>Ingress and inbound pipeline</b> (5)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 01 | `WF_Ingress_Webhook` | HTTP entry point for external systems (POST /ingest-webhook, header authentication). | [PNG](workflow-01-WF_Ingress_Webhook.png) · [SVG](workflow-01-WF_Ingress_Webhook.svg) · [Mermaid](workflow-01-WF_Ingress_Webhook.mmd) |
| 02 | `WF_Ingress_IMAP` | E-mail entry point. Reads UNSEEN messages (the exported filter matches the subject marker `[TEST-INGEST]`). | [PNG](workflow-02-WF_Ingress_IMAP.png) · [SVG](workflow-02-WF_Ingress_IMAP.svg) · [Mermaid](workflow-02-WF_Ingress_IMAP.mmd) |
| 03 | `WF_Ingress_Telegram` | Telegram entry point. Accepts only private 1:1 chats and ignores bot senders. | [PNG](workflow-03-WF_Ingress_Telegram.png) · [SVG](workflow-03-WF_Ingress_Telegram.svg) · [Mermaid](workflow-03-WF_Ingress_Telegram.mmd) |
| 04 | `SW_Process_Inbound` | Top-level inbound pipeline: handle the message, then send the reply only if the gate allows it. | [PNG](workflow-04-SW_Process_Inbound.png) · [SVG](workflow-04-SW_Process_Inbound.svg) · [Mermaid](workflow-04-SW_Process_Inbound.mmd) |
| 05 | `SW_Handle_Message` | Ingest a message, process the case if it is new and safe, evaluate the composed reply, and flag follow-ups on active cases. | [PNG](workflow-05-SW_Handle_Message.png) · [SVG](workflow-05-SW_Handle_Message.svg) · [Mermaid](workflow-05-SW_Handle_Message.mmd) |

</details>

<details>
<summary><b>Identity and ingestion</b> (2)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 06 | `SW_Ingest_Core` | Validate input, resolve identity, store the message idempotently, attach or create the case, then run the sanitizer. | [PNG](workflow-06-SW_Ingest_Core.png) · [SVG](workflow-06-SW_Ingest_Core.svg) · [Mermaid](workflow-06-SW_Ingest_Core.mmd) |
| 07 | `SW_Identity` | Deterministic channel identity to customer resolution. | [PNG](workflow-07-SW_Identity.png) · [SVG](workflow-07-SW_Identity.svg) · [Mermaid](workflow-07-SW_Identity.mmd) |

</details>

<details>
<summary><b>Planning and execution</b> (5)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 09 | `SW_Process_Case` | Plan the case, then execute the plan. | [PNG](workflow-09-SW_Process_Case.png) · [SVG](workflow-09-SW_Process_Case.svg) · [Mermaid](workflow-09-SW_Process_Case.mmd) |
| 10 | `SW_Supervisor_Plan` | Supervisor planner. Reads only sanitized text, asks the LLM for a task plan, and stores it only after deterministic validation. Flagged input escalates the case without any LLM call. | [PNG](workflow-10-SW_Supervisor_Plan.png) · [SVG](workflow-10-SW_Supervisor_Plan.svg) · [Mermaid](workflow-10-SW_Supervisor_Plan.mmd) |
| 11 | `SW_Groq_Call` | Shared LLM gateway: config and budget check, primary call, controlled fallback, usage and cost audit. | [PNG](workflow-11-SW_Groq_Call.png) · [SVG](workflow-11-SW_Groq_Call.svg) · [Mermaid](workflow-11-SW_Groq_Call.mmd) |
| 12 | `SW_Execute_Case` | Runs SW_Run_Task in a bounded loop; when all tasks are terminal it composes the reply. | [PNG](workflow-12-SW_Execute_Case.png) · [SVG](workflow-12-SW_Execute_Case.svg) · [Mermaid](workflow-12-SW_Execute_Case.mmd) |
| 13 | `SW_Run_Task` | Claims one ready task, applies the routing-confidence gate, dispatches to a handler, records the routing outcome and completes, escalates or fails the task. | [PNG](workflow-13-SW_Run_Task.png) · [SVG](workflow-13-SW_Run_Task.svg) · [Mermaid](workflow-13-SW_Run_Task.mmd) |

</details>

<details>
<summary><b>Specialized handlers and tools</b> (5)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 14 | `SW_Handle_OrderStatus` | Order status handler. Requires exactly one order number in checked, unflagged messages and a tenant-scoped lookup. | [PNG](workflow-14-SW_Handle_OrderStatus.png) · [SVG](workflow-14-SW_Handle_OrderStatus.svg) · [Mermaid](workflow-14-SW_Handle_OrderStatus.mmd) |
| 15 | `SW_Handle_Refund` | Refund handler. Requires exactly one order number and one amount; creates a refund request only through the tool layer. | [PNG](workflow-15-SW_Handle_Refund.png) · [SVG](workflow-15-SW_Handle_Refund.svg) · [Mermaid](workflow-15-SW_Handle_Refund.mmd) |
| 16 | `SW_Handle_Quote` | Quote handler. Matches active catalog products, takes quantities from the text (default 1), prices only from the products table. | [PNG](workflow-16-SW_Handle_Quote.png) · [SVG](workflow-16-SW_Handle_Quote.svg) · [Mermaid](workflow-16-SW_Handle_Quote.mmd) |
| 17 | `SW_Handle_Escalate` | Default handler for intents without an automated handler (billing_question, general_support, anything else). | [PNG](workflow-17-SW_Handle_Escalate.png) · [SVG](workflow-17-SW_Handle_Escalate.svg) · [Mermaid](workflow-17-SW_Handle_Escalate.mmd) |
| 18 | `SW_Tool_Orders` | Tool layer for orders. Every call goes through the SQL authorization function. | [PNG](workflow-18-SW_Tool_Orders.png) · [SVG](workflow-18-SW_Tool_Orders.svg) · [Mermaid](workflow-18-SW_Tool_Orders.mmd) |

</details>

<details>
<summary><b>Security and authorization</b> (3)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 08 | `SW_Sanitize` | Run the rule-based input sanitizer on a stored message. A signal, not a gate. | [PNG](workflow-08-SW_Sanitize.png) · [SVG](workflow-08-SW_Sanitize.svg) · [Mermaid](workflow-08-SW_Sanitize.mmd) |
| 19 | `SW_AuthZ` | Standalone wrapper around the deterministic authorization check; logs non-allowed decisions as security events. | [PNG](workflow-19-SW_AuthZ.png) · [SVG](workflow-19-SW_AuthZ.svg) · [Mermaid](workflow-19-SW_AuthZ.mmd) |
| 21 | `SW_Evaluate_Response` | Deterministic output guard for the composed reply. | [PNG](workflow-21-SW_Evaluate_Response.png) · [SVG](workflow-21-SW_Evaluate_Response.svg) · [Mermaid](workflow-21-SW_Evaluate_Response.mmd) |

</details>

<details>
<summary><b>Response, delivery and human review</b> (5)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 20 | `SW_Compose_Response` | Builds one template reply per case from DB task results (no LLM). | [PNG](workflow-20-SW_Compose_Response.png) · [SVG](workflow-20-SW_Compose_Response.svg) · [Mermaid](workflow-20-SW_Compose_Response.mmd) |
| 22 | `SW_Send_Reply` | Delivery. The SQL gate re-runs the output guard and resolves the destination from the DB; sends via Telegram or SMTP, or records a dry run when `is_test` is true. | [PNG](workflow-22-SW_Send_Reply.png) · [SVG](workflow-22-SW_Send_Reply.svg) · [Mermaid](workflow-22-SW_Send_Reply.mmd) |
| 23 | `SW_Review_Decision` | Human approve/reject of a pending refund or quote; then sends a decision notice. | [PNG](workflow-23-SW_Review_Decision.png) · [SVG](workflow-23-SW_Review_Decision.svg) · [Mermaid](workflow-23-SW_Review_Decision.mmd) |
| 24 | `SW_Send_Decision_Notice` | Composes and delivers a template notice after a human decision, behind its own output guard. | [PNG](workflow-24-SW_Send_Decision_Notice.png) · [SVG](workflow-24-SW_Send_Decision_Notice.svg) · [Mermaid](workflow-24-SW_Send_Decision_Notice.mmd) |
| 25 | `WF_Review_Webhook` | HTTP entry point for human review decisions (POST /review-decision, header authentication). | [PNG](workflow-25-WF_Review_Webhook.png) · [SVG](workflow-25-WF_Review_Webhook.svg) · [Mermaid](workflow-25-WF_Review_Webhook.mmd) |

</details>

<details>
<summary><b>Learning, memory and observability</b> (6)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 26 | `SW_Record_Outcome` | Records one routing outcome per task (confidence, threshold used, decision). | [PNG](workflow-26-SW_Record_Outcome.png) · [SVG](workflow-26-SW_Record_Outcome.svg) · [Mermaid](workflow-26-SW_Record_Outcome.mmd) |
| 27 | `SW_Set_Outcome` | Sets the final outcome of a recorded routing decision (once). | [PNG](workflow-27-SW_Set_Outcome.png) · [SVG](workflow-27-SW_Set_Outcome.svg) · [Mermaid](workflow-27-SW_Set_Outcome.mmd) |
| 28 | `SW_Optimize_Routing` | Proposes a change to the confidence threshold from recorded outcomes. Never activates a change. | [PNG](workflow-28-SW_Optimize_Routing.png) · [SVG](workflow-28-SW_Optimize_Routing.svg) · [Mermaid](workflow-28-SW_Optimize_Routing.mmd) |
| 29 | `SW_Memory` | Advisory resolution memory: propose, decide (named human) and search approved entries. | [PNG](workflow-29-SW_Memory.png) · [SVG](workflow-29-SW_Memory.svg) · [Mermaid](workflow-29-SW_Memory.mmd) |
| 30 | `WF_Nightly_Regression` | Described as running the deterministic SQL regression suite nightly (02:00 cron) or manually. | [PNG](workflow-30-WF_Nightly_Regression.png) · [SVG](workflow-30-WF_Nightly_Regression.svg) · [Mermaid](workflow-30-WF_Nightly_Regression.mmd) |
| 31 | `SW_Trace` | Shared tracing: validates and normalizes a span, redacts sensitive keys, inserts it into `traces`. | [PNG](workflow-31-SW_Trace.png) · [SVG](workflow-31-SW_Trace.svg) · [Mermaid](workflow-31-SW_Trace.mmd) |

</details>

## Technology Stack

| Technology | Responsibility |
|---|---|
| n8n | Described workflow orchestration: 31 workflows |
| Groq API | Described LLM inference for task planning; model details are recorded in the design documents |
| PostgreSQL / Supabase | Described application data, configuration, and audit store |
| PL/pgSQL | Described business rules: authorization, plan validation, task engine, guards, routing, memory, regression |
| Telegram Bot API | Inbound private chats and outbound replies |
| SMTP / IMAP | Outbound e-mail and inbound e-mail |
| Webhooks | Ingest and review endpoints with header authentication |
| Mermaid | Architecture and workflow diagrams |

## Database Overview

The database documentation describes 22 tables, 3 views and 33 SQL functions across 22 migrations in the original source bundle. These counts and behaviors are historical documentation claims; the SQL is not included here. See [Database documentation](DATABASE_DOCUMENTATION.md) and the [migration dependency map](SQL_MIGRATION_DEPENDENCY_MAP.md).

## Security and Authorization

- **Fail-closed defaults:** missing configuration, unchecked messages, unknown actions and database errors stop or escalate.
- **Deterministic authorization:** SQL policy; LLM text is never an input.
- **Tenant-scoped data access:** order lookups use customer and order together; a missing order and another tenant's order return the same answer.
- **Input sanitization:** 15 regex rules after Unicode normalization; a signal rather than a gate.
- **Tool argument validation:** UUID and amount checks; prices come only from the products table.
- **Output guard and delivery gate:** blocks unsafe wording, secret-like text, other-tenant identifiers and unsupported amounts; destination comes from the database.
- **RLS:** enabled on application tables with no public policies.
- **Redacted traces and hash-only security events:** message bodies are not logged.

These are controls described by the design documents and cannot be verified against implementation sources in this repository. The sanitizer is described as English-only and regex-based; retention and consent handling are documented gaps. See [Adversarial defense](ADVERSARIAL_DEFENSE.md) and [Security and privacy](SECURITY_AND_PRIVACY.md).

## Human-in-the-Loop Mechanism

- Every refund request is stored as `pending_approval` and every quote as `pending_review`; the case then waits (`awaiting_human`).
- Refunds above the auto limit (25 USD) also stop the task as `needs_human`; amounts above the maximum (500 USD) are never auto-allowed.
- Flagged input, low routing confidence, unsupported intents, output-guard violations and unresolved identity also end in a human-visible state.
- Decisions arrive through `WF_Review_Webhook` (header authentication) with a named reviewer; names such as `agent`, `system` or `bot` are rejected in SQL.
- Approving re-checks balance and window, records an audit row and never pays; the decision notice contains only database-derived text.

## Self-Improving Routing

`SW_Run_Task` records each routed task (confidence, threshold used, decision). Outcomes are set later via `SW_Set_Outcome`. `SW_Optimize_Routing` can raise or lower an intent's confidence threshold only as a **proposal**, using minimum sample sizes, error-rate rules, a maximum step of 0.10 and fixed bounds. A named human approves or rolls back through SQL functions. The optimizer never changes the refund-approval policy flag. Outcome setting and proposal decisions are manual; no workflow sets outcomes automatically. See [Self-improving routing](SELF_IMPROVING_ROUTING.md).

## Testing and QA

**Historical developer-reported results** from the original project; these have not been reproduced from this repository:

| Area | Status |
|---|---|
| Project Completion, Overall QA, Overall Testing | PASS |
| Database Validation, SQL Validation | PASS |
| Workflow Validation, Integration Validation | PASS |
| Agent Planning, Adversarial Defense, Self-Improving Routing | PASS |
| Error Handling, Final Project Acceptance | PASS |

The testing report records 18 SQL test scripts, one fixture script, 25 workflow harness/diagnostic files, and a deterministic SQL regression suite in the original source bundle. Those assets and their logs are not included in this repository.

**For this release:** repository checks and tests are provided under `scripts/` and `tests/`. They validate documentation links, diagram inventory, and validator behavior only; they do not test the described application. Historical evidence remains documented in [Testing and QA report](TESTING_AND_QA_REPORT.md).

## Repository Contents

This repository currently contains documentation and diagrams, all in the root folder.

| Published | Files |
|---|---|
| Documentation | 19 Markdown files besides this README |
| Architecture diagram | `system-architecture` (`.mmd`, `.png`, `.svg`) |
| Workflow diagrams | 31 workflows, each with `.mmd`, `.png`, and `.svg` files |
| Call graph | `workflow-call-graph` (`.mmd`, `.png`, `.svg`) |
| Repository checks | `scripts/validate_repository.py` and unit tests in `tests/` |

**Not published in this repository:** n8n workflow JSON exports, SQL migrations, original SQL/workflow tests, and example request payloads. Setup and implementation notes describe a separate source bundle and are not executable instructions for this checkout.

## Setup and Deployment Information

This repository cannot be deployed on its own. It does not contain the n8n exports, SQL migrations, or application tests needed to reproduce the described system. [Setup](SETUP_GUIDE.md), [deployment](DEPLOYMENT_GUIDE.md), and [troubleshooting](TROUBLESHOOTING.md) documents are retained as design/handoff notes and identify the missing prerequisites.

## Current Limitations

- The design describes mock commerce data and no real payment execution.
- The sanitizer and order/amount extraction are described as English-only and regex-based.
- The documented design includes three automated specialist handlers; other intents escalate.
- Memory integration, automated routing outcomes, delivery recovery, rate limiting, retention, and consent handling are documented gaps.

These limitations are documented from the original project notes and have not been revalidated against source code in this checkout. See [Limitations and future improvements](LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md).

## Documentation References

| Topic | Document |
|---|---|
| Overview | [PROJECT_OVERVIEW](PROJECT_OVERVIEW.md) |
| Architecture and design | [ARCHITECTURE](ARCHITECTURE.md) · [SYSTEM_DESIGN](SYSTEM_DESIGN.md) |
| Planning and routing | [AGENT_PLANNING](AGENT_PLANNING.md) · [SELF_IMPROVING_ROUTING](SELF_IMPROVING_ROUTING.md) |
| Security | [ADVERSARIAL_DEFENSE](ADVERSARIAL_DEFENSE.md) · [SECURITY_AND_PRIVACY](SECURITY_AND_PRIVACY.md) |
| Database | [DATABASE_DOCUMENTATION](DATABASE_DOCUMENTATION.md) · [SQL_MIGRATION_DEPENDENCY_MAP](SQL_MIGRATION_DEPENDENCY_MAP.md) |
| Testing | [TESTING_AND_QA_REPORT](TESTING_AND_QA_REPORT.md) |
| Setup and operations | [SETUP_GUIDE](SETUP_GUIDE.md) · [DEPLOYMENT_GUIDE](DEPLOYMENT_GUIDE.md) · [TROUBLESHOOTING](TROUBLESHOOTING.md) |
| Handoff and maintenance | [PROJECT_HANDOFF](PROJECT_HANDOFF.md) · [DEVELOPER_MAINTENANCE_GUIDE](DEVELOPER_MAINTENANCE_GUIDE.md) · [LIMITATIONS_AND_FUTURE_IMPROVEMENTS](LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md) |
| Source records | [SOURCE_INVENTORY](SOURCE_INVENTORY.md) · [VERSION_CLASSIFICATION](VERSION_CLASSIFICATION.md) |
| Contributing and local checks | [CONTRIBUTING](CONTRIBUTING.md) |

## Author

Khalid Mostafiq Mahim - [github.com/mahimmustafiq-art](https://github.com/mahimmustafiq-art)

Related projects: [multi-agent-business-operations-platform](https://github.com/mahimmustafiq-art/multi-agent-business-operations-platform) · [ai-negotiation-platform](https://github.com/mahimmustafiq-art/ai-negotiation-platform)
