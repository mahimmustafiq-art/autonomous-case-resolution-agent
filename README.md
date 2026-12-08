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

> **Scope.** Portfolio project built on mock order, product and customer data. No payment is executed. Historical testing was confirmed as PASS by the developer; no tests were re-run while preparing this repository (see [Testing and QA](#testing-and-qa)). This repository contains documentation and diagrams only (see [Repository Contents](#repository-contents)).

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

| Capability | Implementation | Documentation |
|---|---|---|
| Multi-channel ingestion | Webhook (header authentication), IMAP, Telegram private chats | [Architecture](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/ARCHITECTURE.md) |
| Identity resolution | Deterministic channel identity to customer mapping; thread owned by another customer opens a review case | [System design](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SYSTEM_DESIGN.md) |
| AI-based task planning | `SW_Supervisor_Plan` with strict JSON schema; stored once per case | [Agent planning](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/AGENT_PLANNING.md) |
| Deterministic authorization | `fn_authz_check` (ownership, status, balance, 30-day window, auto limit 25 USD, max 500 USD) | [Adversarial defense](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/ADVERSARIAL_DEFENSE.md) |
| Task dependency management | Task engine: dependencies, retries, skip-on-failure, one running task per case | [System design](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SYSTEM_DESIGN.md) |
| Specialized handlers | Order status, refund and quote handlers; other intents escalate to a human | [Agent planning](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/AGENT_PLANNING.md) |
| Adversarial input defense | 15-rule sanitizer, LLM isolation, output guard, delivery gate | [Adversarial defense](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/ADVERSARIAL_DEFENSE.md) |
| Human approval | Named-reviewer decision, audit row, decision notice; approving never pays | [Security and privacy](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SECURITY_AND_PRIVACY.md) |
| Cost-aware LLM gateway | `SW_Groq_Call`: budgets, fallback model, usage ledger (cost values are estimates) | [System design](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SYSTEM_DESIGN.md) |
| Self-improving routing | Outcome recording and bounded threshold proposals, human-approved | [Self-improving routing](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SELF_IMPROVING_ROUTING.md) |
| Observability and audit trails | Redacted trace spans, hash-only security events, approval audit table | [Database documentation](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DATABASE_DOCUMENTATION.md) |
| Advisory resolution memory | `SW_Memory`: human-approved, PII-checked entries (not connected to the planner) | [Limitations](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md) |

## System Architecture

[![System architecture](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/raw/main/system-architecture.png)](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/system-architecture.png)

The diagram shows only components present in the exported workflows and SQL. Formats: [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/system-architecture.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/system-architecture.svg) · [Mermaid source](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/system-architecture.mmd). Workflow call graph: [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-call-graph.png) · [Mermaid source](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-call-graph.mmd). Details: [ARCHITECTURE.md](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/ARCHITECTURE.md).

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

31 canonical workflows. Diagram availability in this repository: **25** have PNG, SVG and Mermaid files; **1** (`SW_Record_Outcome`) has the Mermaid source only; **5** (`SW_Set_Outcome`, `SW_Optimize_Routing`, `SW_Memory`, `WF_Nightly_Regression`, `SW_Trace`) have no published diagram.

<details>
<summary><b>Ingress and inbound pipeline</b> (5)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 01 | `WF_Ingress_Webhook` | HTTP entry point for external systems (POST /ingest-webhook, header authentication). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-01-WF_Ingress_Webhook.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-01-WF_Ingress_Webhook.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-01-WF_Ingress_Webhook.mmd) |
| 02 | `WF_Ingress_IMAP` | E-mail entry point. Reads UNSEEN messages (the exported filter matches the subject marker `[TEST-INGEST]`). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-02-WF_Ingress_IMAP.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-02-WF_Ingress_IMAP.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-02-WF_Ingress_IMAP.mmd) |
| 03 | `WF_Ingress_Telegram` | Telegram entry point. Accepts only private 1:1 chats and ignores bot senders. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-03-WF_Ingress_Telegram.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-03-WF_Ingress_Telegram.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-03-WF_Ingress_Telegram.mmd) |
| 04 | `SW_Process_Inbound` | Top-level inbound pipeline: handle the message, then send the reply only if the gate allows it. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-04-SW_Process_Inbound.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-04-SW_Process_Inbound.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-04-SW_Process_Inbound.mmd) |
| 05 | `SW_Handle_Message` | Ingest a message, process the case if it is new and safe, evaluate the composed reply, and flag follow-ups on active cases. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-05-SW_Handle_Message.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-05-SW_Handle_Message.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-05-SW_Handle_Message.mmd) |

</details>

<details>
<summary><b>Identity and ingestion</b> (2)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 06 | `SW_Ingest_Core` | Validate input, resolve identity, store the message idempotently, attach or create the case, then run the sanitizer. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-06-SW_Ingest_Core.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-06-SW_Ingest_Core.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-06-SW_Ingest_Core.mmd) |
| 07 | `SW_Identity` | Deterministic channel identity to customer resolution. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-07-SW_Identity.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-07-SW_Identity.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-07-SW_Identity.mmd) |

</details>

<details>
<summary><b>Planning and execution</b> (5)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 09 | `SW_Process_Case` | Plan the case, then execute the plan. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-09-SW_Process_Case.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-09-SW_Process_Case.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-09-SW_Process_Case.mmd) |
| 10 | `SW_Supervisor_Plan` | Supervisor planner. Reads only sanitized text, asks the LLM for a task plan, and stores it only after deterministic validation. Flagged input escalates the case without any LLM call. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-10-SW_Supervisor_Plan.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-10-SW_Supervisor_Plan.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-10-SW_Supervisor_Plan.mmd) |
| 11 | `SW_Groq_Call` | Shared LLM gateway: config and budget check, primary call, controlled fallback, usage and cost audit. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-11-SW_Groq_Call.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-11-SW_Groq_Call.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-11-SW_Groq_Call.mmd) |
| 12 | `SW_Execute_Case` | Runs SW_Run_Task in a bounded loop; when all tasks are terminal it composes the reply. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-12-SW_Execute_Case.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-12-SW_Execute_Case.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-12-SW_Execute_Case.mmd) |
| 13 | `SW_Run_Task` | Claims one ready task, applies the routing-confidence gate, dispatches to a handler, records the routing outcome and completes, escalates or fails the task. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-13-SW_Run_Task.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-13-SW_Run_Task.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-13-SW_Run_Task.mmd) |

</details>

<details>
<summary><b>Specialized handlers and tools</b> (5)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 14 | `SW_Handle_OrderStatus` | Order status handler. Requires exactly one order number in checked, unflagged messages and a tenant-scoped lookup. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-14-SW_Handle_OrderStatus.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-14-SW_Handle_OrderStatus.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-14-SW_Handle_OrderStatus.mmd) |
| 15 | `SW_Handle_Refund` | Refund handler. Requires exactly one order number and one amount; creates a refund request only through the tool layer. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-15-SW_Handle_Refund.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-15-SW_Handle_Refund.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-15-SW_Handle_Refund.mmd) |
| 16 | `SW_Handle_Quote` | Quote handler. Matches active catalog products, takes quantities from the text (default 1), prices only from the products table. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-16-SW_Handle_Quote.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-16-SW_Handle_Quote.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-16-SW_Handle_Quote.mmd) |
| 17 | `SW_Handle_Escalate` | Default handler for intents without an automated handler (billing_question, general_support, anything else). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-17-SW_Handle_Escalate.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-17-SW_Handle_Escalate.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-17-SW_Handle_Escalate.mmd) |
| 18 | `SW_Tool_Orders` | Tool layer for orders. Every call goes through the SQL authorization function. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-18-SW_Tool_Orders.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-18-SW_Tool_Orders.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-18-SW_Tool_Orders.mmd) |

</details>

<details>
<summary><b>Security and authorization</b> (3)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 08 | `SW_Sanitize` | Run the rule-based input sanitizer on a stored message. A signal, not a gate. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-08-SW_Sanitize.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-08-SW_Sanitize.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-08-SW_Sanitize.mmd) |
| 19 | `SW_AuthZ` | Standalone wrapper around the deterministic authorization check; logs non-allowed decisions as security events. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-19-SW_AuthZ.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-19-SW_AuthZ.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-19-SW_AuthZ.mmd) |
| 21 | `SW_Evaluate_Response` | Deterministic output guard for the composed reply. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-21-SW_Evaluate_Response.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-21-SW_Evaluate_Response.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-21-SW_Evaluate_Response.mmd) |

</details>

<details>
<summary><b>Response, delivery and human review</b> (5)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 20 | `SW_Compose_Response` | Builds one template reply per case from DB task results (no LLM). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-20-SW_Compose_Response.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-20-SW_Compose_Response.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-20-SW_Compose_Response.mmd) |
| 22 | `SW_Send_Reply` | Delivery. The SQL gate re-runs the output guard and resolves the destination from the DB; sends via Telegram or SMTP, or records a dry run when `is_test` is true. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-22-SW_Send_Reply.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-22-SW_Send_Reply.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-22-SW_Send_Reply.mmd) |
| 23 | `SW_Review_Decision` | Human approve/reject of a pending refund or quote; then sends a decision notice. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-23-SW_Review_Decision.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-23-SW_Review_Decision.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-23-SW_Review_Decision.mmd) |
| 24 | `SW_Send_Decision_Notice` | Composes and delivers a template notice after a human decision, behind its own output guard. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-24-SW_Send_Decision_Notice.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-24-SW_Send_Decision_Notice.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-24-SW_Send_Decision_Notice.mmd) |
| 25 | `WF_Review_Webhook` | HTTP entry point for human review decisions (POST /review-decision, header authentication). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-25-WF_Review_Webhook.png) · [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-25-WF_Review_Webhook.svg) · [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-25-WF_Review_Webhook.mmd) |

</details>

<details>
<summary><b>Learning, memory and observability</b> (6)</summary>

| # | Workflow | Responsibility | Diagram formats |
|---|---|---|---|
| 26 | `SW_Record_Outcome` | Records one routing outcome per task (confidence, threshold used, decision). | [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-26-SW_Record_Outcome.mmd) (PNG/SVG not published) |
| 27 | `SW_Set_Outcome` | Sets the final outcome of a recorded routing decision (once). | Not published |
| 28 | `SW_Optimize_Routing` | Proposes a change to the confidence threshold from recorded outcomes. Never activates a change. | Not published |
| 29 | `SW_Memory` | Advisory resolution memory: propose, decide (named human) and search approved entries. | Not published |
| 30 | `WF_Nightly_Regression` | Runs the deterministic SQL regression suite nightly (02:00 cron) or manually. | Not published |
| 31 | `SW_Trace` | Shared tracing: validates and normalizes a span, redacts sensitive keys, inserts it into `traces`. | Not published |

</details>

## Technology Stack

| Technology | Responsibility |
|---|---|
| n8n | Workflow orchestration: 31 canonical workflows and shared sub-workflows (tracing, LLM gateway, tools) |
| Groq API | LLM inference for task planning: `openai/gpt-oss-120b` primary, `openai/gpt-oss-20b` fallback |
| PostgreSQL / Supabase | Application data, row-level security enabled, configuration, audit tables |
| PL/pgSQL | Business rules: authorization, plan validation, task engine, guards, routing, memory, regression |
| Telegram Bot API | Inbound private chats and outbound replies |
| SMTP / IMAP | Outbound e-mail and inbound e-mail |
| Webhooks | Ingest and review endpoints with header authentication |
| Mermaid | Architecture and workflow diagrams |

## Database Overview

22 tables, 3 views and 33 SQL functions defined across 22 migration files (the SQL files are not published here). Core tables: `customers`, `customer_identities`, `cases`, `messages`, `case_tasks`, `orders`, `refund_requests`, `quote_requests`, `approval_decisions`, `outbound_deliveries`, `routing_config`, `routing_outcomes`, `resolution_memory`, `security_events`, `usage_ledger`, `traces`, `system_config`. Details: [Database documentation](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DATABASE_DOCUMENTATION.md) and [SQL migration dependency map](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SQL_MIGRATION_DEPENDENCY_MAP.md).

## Security and Authorization

- **Fail-closed defaults:** missing configuration, unchecked messages, unknown actions and database errors stop or escalate.
- **Deterministic authorization:** SQL policy; LLM text is never an input.
- **Tenant-scoped data access:** order lookups use customer and order together; a missing order and another tenant's order return the same answer.
- **Input sanitization:** 15 regex rules after Unicode normalization; a signal rather than a gate.
- **Tool argument validation:** UUID and amount checks; prices come only from the products table.
- **Output guard and delivery gate:** blocks unsafe wording, secret-like text, other-tenant identifiers and unsupported amounts; destination comes from the database.
- **RLS:** enabled on application tables with no public policies.
- **Redacted traces and hash-only security events:** message bodies are not logged.

These controls reduce risk; they are not a guarantee. The sanitizer is English-only and regex-based, and retention and consent handling are not implemented. See [Adversarial defense](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/ADVERSARIAL_DEFENSE.md) and [Security and privacy](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SECURITY_AND_PRIVACY.md).

## Human-in-the-Loop Mechanism

- Every refund request is stored as `pending_approval` and every quote as `pending_review`; the case then waits (`awaiting_human`).
- Refunds above the auto limit (25 USD) also stop the task as `needs_human`; amounts above the maximum (500 USD) are never auto-allowed.
- Flagged input, low routing confidence, unsupported intents, output-guard violations and unresolved identity also end in a human-visible state.
- Decisions arrive through `WF_Review_Webhook` (header authentication) with a named reviewer; names such as `agent`, `system` or `bot` are rejected in SQL.
- Approving re-checks balance and window, records an audit row and never pays; the decision notice contains only database-derived text.

## Self-Improving Routing

`SW_Run_Task` records each routed task (confidence, threshold used, decision). Outcomes are set later via `SW_Set_Outcome`. `SW_Optimize_Routing` can raise or lower an intent's confidence threshold only as a **proposal**, using minimum sample sizes, error-rate rules, a maximum step of 0.10 and fixed bounds. A named human approves or rolls back through SQL functions. The optimizer never changes the refund-approval policy flag. Outcome setting and proposal decisions are manual; no workflow sets outcomes automatically. See [Self-improving routing](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SELF_IMPROVING_ROUTING.md).

## Testing and QA

**Historical developer-confirmed results** (not re-run for this repository):

| Area | Status |
|---|---|
| Project Completion, Overall QA, Overall Testing | PASS |
| Database Validation, SQL Validation | PASS |
| Workflow Validation, Integration Validation | PASS |
| Agent Planning, Adversarial Defense, Self-Improving Routing | PASS |
| Error Handling, Final Project Acceptance | PASS |

**Tests in the original project (not published here):** 18 SQL test scripts and 1 fixture script (each test runs in a transaction and rolls back), 25 workflow test harness and diagnostic files, and a deterministic SQL regression suite run nightly by `WF_Nightly_Regression`.

**In this repository:** no executable tests. No logs, counts or timestamps are claimed. Not every migration has an archived test file; this is an archive gap, not a failed test. Details: [Testing and QA report](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/TESTING_AND_QA_REPORT.md).

## Repository Contents

This repository currently contains documentation and diagrams, all in the root folder.

| Published | Files |
|---|---|
| Documentation | 18 Markdown files besides this README (see [Documentation References](#documentation-references)) |
| Architecture diagram | `system-architecture` (`.mmd`, `.png`, `.svg`) |
| Workflow diagrams | `workflow-NN-<name>` files for workflows 01 to 25 (`.mmd`, `.png`, `.svg`) and `workflow-26` (`.mmd` only) |
| Call graph | `workflow-call-graph` (`.mmd`, `.png`) |

**Not published in this repository:** workflow JSON exports, SQL migration files, SQL and workflow test files, example request payloads, and diagrams for workflows 27 to 31. Some documents refer to these artifacts; they are not here.

## Setup and Deployment Information

This repository cannot be cloned and deployed on its own. A deployment needs artifacts that are not published here: the 31 canonical n8n workflow exports, the 22 SQL migration files, and your own Supabase project, Groq API key and n8n credentials (plus Telegram, SMTP and IMAP accounts for those channels). The guides describe the intended procedure: [Setup guide](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SETUP_GUIDE.md) · [Deployment guide](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DEPLOYMENT_GUIDE.md) · [Troubleshooting](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/TROUBLESHOOTING.md).

## Current Limitations

- Mock commerce data; no real payment execution (`processed` refunds and `sent` quotes are never set by a workflow).
- English-only, regex-based sanitizer; regex extraction of order number and amount (exactly one of each is required).
- Three automated specialist handlers; other intents escalate. One plan per case (no re-planning).
- `SW_Memory` is not connected to the planner; `SW_AuthZ` is not called by other workflows (authorization runs inside SQL tool functions).
- Routing proposals are decided in SQL; no automatic outcome feedback.
- A delivery stuck in `sending` is not recovered automatically.
- No rate limiting, retention policy or consent handling.

Full list, including an open question about missing confidence values: [Limitations and future improvements](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md).

## Documentation References

| Topic | Document |
|---|---|
| Overview | [PROJECT_OVERVIEW](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/PROJECT_OVERVIEW.md) |
| Architecture and design | [ARCHITECTURE](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/ARCHITECTURE.md) · [SYSTEM_DESIGN](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SYSTEM_DESIGN.md) |
| Planning and routing | [AGENT_PLANNING](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/AGENT_PLANNING.md) · [SELF_IMPROVING_ROUTING](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SELF_IMPROVING_ROUTING.md) |
| Security | [ADVERSARIAL_DEFENSE](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/ADVERSARIAL_DEFENSE.md) · [SECURITY_AND_PRIVACY](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SECURITY_AND_PRIVACY.md) |
| Database | [DATABASE_DOCUMENTATION](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DATABASE_DOCUMENTATION.md) · [SQL_MIGRATION_DEPENDENCY_MAP](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SQL_MIGRATION_DEPENDENCY_MAP.md) |
| Testing | [TESTING_AND_QA_REPORT](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/TESTING_AND_QA_REPORT.md) |
| Setup and operations | [SETUP_GUIDE](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SETUP_GUIDE.md) · [DEPLOYMENT_GUIDE](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DEPLOYMENT_GUIDE.md) · [TROUBLESHOOTING](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/TROUBLESHOOTING.md) |
| Handoff and maintenance | [PROJECT_HANDOFF](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/PROJECT_HANDOFF.md) · [DEVELOPER_MAINTENANCE_GUIDE](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DEVELOPER_MAINTENANCE_GUIDE.md) · [LIMITATIONS_AND_FUTURE_IMPROVEMENTS](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md) |
| Source records | [SOURCE_INVENTORY](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SOURCE_INVENTORY.md) · [VERSION_CLASSIFICATION](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/VERSION_CLASSIFICATION.md) |

## Author

Khalid Mostafiq Mahim - [github.com/mahimmustafiq-art](https://github.com/mahimmustafiq-art)

Related projects: [multi-agent-business-operations-platform](https://github.com/mahimmustafiq-art/multi-agent-business-operations-platform) · [ai-negotiation-platform](https://github.com/mahimmustafiq-art/ai-negotiation-platform)
