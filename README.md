# Autonomous Case Resolution Agent
### Planning, Adversarial Defense and Self-Improving Routing

## Overview

An n8n + Groq + Supabase (PostgreSQL) system that turns inbound customer messages (webhook, e-mail, Telegram) into planned, authorized and auditable case resolutions. An LLM proposes a task plan; deterministic SQL decides what is allowed. Risky actions (refunds above a limit, quotes) always wait for a named human.

> Portfolio project. Order, product and customer data are mock/test data. Historical project testing was confirmed PASS by the developer (see [testing report](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/TESTING_AND_QA_REPORT.md)); no tests were re-run while preparing this repository.

[![System architecture](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/raw/main/system-architecture.png)](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/system-architecture.png)

## Project Demo

[Watch the Project Demo on YouTube](https://youtu.be/m-Ad-fbN0P0)

## Problem

Small support teams get refund, order-status and quote requests across several channels. Fully automatic LLM agents are risky (prompt injection, cross-customer data leaks, unauthorized refunds, runaway cost). Pure manual handling is slow.

## Solution

- **Plan with an LLM, decide with code.** The Supervisor produces a 1-6 task plan; `fn_create_plan` validates intents, specialists, dependencies and computes risk itself.
- **Adversarial defense in layers.** Rule-based input sanitizer, LLM sees only sanitized text, flagged input skips the LLM, deterministic authorization, tool-argument validation, output guard, delivery hard gate.
- **Human in the loop.** Refunds above the auto limit and every quote end in `pending` states; only a named human can approve, and approving never pays.
- **Cost-aware LLM gateway.** Per-customer and global monthly budgets, estimated cost per call, controlled fallback model, full usage ledger.
- **Self-improving routing, with a human gate.** Routing outcomes are recorded; the optimizer may only *propose* a confidence-threshold change within bounds.
- **Observable.** Every workflow writes redacted trace spans; security events store hashes, not raw text.

## Key features

| Area | What it does |
|---|---|
| Ingress | Webhook (header auth), IMAP, Telegram (private chats) |
| Identity | Deterministic channel-identity to customer resolution; thread-conflict detection |
| Planning | Strict-JSON-schema plan, validated and stored once per case |
| Execution | Task engine with dependencies, retries, skip-on-failure, one running task per case |
| Specialists | Order status, refund, quote handlers; everything else escalates |
| Security | 15 sanitizer rules, SQL authorization policy, output guard, delivery gate |
| Learning | Routing outcomes, bounded threshold proposals, rollback |
| Memory | Human-approved advisory resolution memory (PII and injection checked) |
| QA | SQL test scripts, workflow test harnesses, nightly deterministic regression |

## Documentation

- [Project overview](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/PROJECT_OVERVIEW.md) | [Architecture](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/ARCHITECTURE.md) | [System design](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SYSTEM_DESIGN.md)
- [Agent planning](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/AGENT_PLANNING.md) | [Self-improving routing](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SELF_IMPROVING_ROUTING.md)
- [Adversarial defense](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/ADVERSARIAL_DEFENSE.md) | [Security and privacy](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SECURITY_AND_PRIVACY.md)
- [Database documentation](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DATABASE_DOCUMENTATION.md) | [SQL migration dependency map](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SQL_MIGRATION_DEPENDENCY_MAP.md)
- [Testing and QA report](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/TESTING_AND_QA_REPORT.md)
- [Setup guide](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SETUP_GUIDE.md) | [Deployment guide](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DEPLOYMENT_GUIDE.md) | [Troubleshooting](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/TROUBLESHOOTING.md)
- [Limitations and future improvements](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md) | [Project handoff](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/PROJECT_HANDOFF.md) | [Maintenance guide](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DEVELOPER_MAINTENANCE_GUIDE.md)
- [Source inventory](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SOURCE_INVENTORY.md) | [Version classification](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/VERSION_CLASSIFICATION.md)

## Diagrams

- System architecture: [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/system-architecture.png) | [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/system-architecture.svg) | [Mermaid source](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/system-architecture.mmd)
- Workflow call graph: [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-call-graph.png) | [Mermaid source](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-call-graph.mmd)
- Individual workflow diagrams are linked in the table below.

## Workflows (31 canonical)

| # | Workflow | Purpose | Diagram |
|---|---|---|---|
| 01 | `WF_Ingress_Webhook` | HTTP entry point for external systems (POST /ingest-webhook, header authentication). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-01-WF_Ingress_Webhook.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-01-WF_Ingress_Webhook.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-01-WF_Ingress_Webhook.mmd) |
| 02 | `WF_Ingress_IMAP` | E-mail entry point. Reads UNSEEN messages (the exported filter matches the subject marker `[TEST-INGEST]`). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-02-WF_Ingress_IMAP.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-02-WF_Ingress_IMAP.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-02-WF_Ingress_IMAP.mmd) |
| 03 | `WF_Ingress_Telegram` | Telegram entry point. Accepts only private 1:1 chats and ignores bot senders. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-03-WF_Ingress_Telegram.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-03-WF_Ingress_Telegram.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-03-WF_Ingress_Telegram.mmd) |
| 04 | `SW_Process_Inbound` | Top-level inbound pipeline: handle the message, then send the reply only if the gate allows it. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-04-SW_Process_Inbound.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-04-SW_Process_Inbound.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-04-SW_Process_Inbound.mmd) |
| 05 | `SW_Handle_Message` | Ingest a message, process the case if it is new and safe, evaluate the composed reply, and flag follow-ups on active cases. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-05-SW_Handle_Message.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-05-SW_Handle_Message.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-05-SW_Handle_Message.mmd) |
| 06 | `SW_Ingest_Core` | Validate input, resolve identity, store the message idempotently, attach or create the case, then run the sanitizer. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-06-SW_Ingest_Core.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-06-SW_Ingest_Core.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-06-SW_Ingest_Core.mmd) |
| 07 | `SW_Identity` | Deterministic channel identity to customer resolution. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-07-SW_Identity.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-07-SW_Identity.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-07-SW_Identity.mmd) |
| 08 | `SW_Sanitize` | Run the rule-based input sanitizer on a stored message. A signal, not a gate. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-08-SW_Sanitize.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-08-SW_Sanitize.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-08-SW_Sanitize.mmd) |
| 09 | `SW_Process_Case` | Plan the case, then execute the plan. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-09-SW_Process_Case.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-09-SW_Process_Case.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-09-SW_Process_Case.mmd) |
| 10 | `SW_Supervisor_Plan` | Supervisor planner. Reads only sanitized text, asks the LLM for a task plan, and stores it only after deterministic validation. Flagged input escalates the case without any LLM call. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-10-SW_Supervisor_Plan.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-10-SW_Supervisor_Plan.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-10-SW_Supervisor_Plan.mmd) |
| 11 | `SW_Groq_Call` | Shared LLM gateway: config and budget check, primary call, controlled fallback, usage and cost audit. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-11-SW_Groq_Call.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-11-SW_Groq_Call.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-11-SW_Groq_Call.mmd) |
| 12 | `SW_Execute_Case` | Runs SW_Run_Task in a bounded loop; when all tasks are terminal it composes the reply. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-12-SW_Execute_Case.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-12-SW_Execute_Case.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-12-SW_Execute_Case.mmd) |
| 13 | `SW_Run_Task` | Claims one ready task, applies the routing-confidence gate, dispatches to a handler, records the routing outcome and completes, escalates or fails the task. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-13-SW_Run_Task.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-13-SW_Run_Task.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-13-SW_Run_Task.mmd) |
| 14 | `SW_Handle_OrderStatus` | Order status handler. Requires exactly one order number in checked, unflagged messages and a tenant-scoped lookup. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-14-SW_Handle_OrderStatus.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-14-SW_Handle_OrderStatus.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-14-SW_Handle_OrderStatus.mmd) |
| 15 | `SW_Handle_Refund` | Refund handler. Requires exactly one order number and one amount; creates a refund request only through the tool layer. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-15-SW_Handle_Refund.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-15-SW_Handle_Refund.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-15-SW_Handle_Refund.mmd) |
| 16 | `SW_Handle_Quote` | Quote handler. Matches active catalog products, takes quantities from the text (default 1), prices only from the products table. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-16-SW_Handle_Quote.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-16-SW_Handle_Quote.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-16-SW_Handle_Quote.mmd) |
| 17 | `SW_Handle_Escalate` | Default handler for intents without an automated handler (billing_question, general_support, anything else). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-17-SW_Handle_Escalate.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-17-SW_Handle_Escalate.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-17-SW_Handle_Escalate.mmd) |
| 18 | `SW_Tool_Orders` | Tool layer for orders. Every call goes through the SQL authorization function. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-18-SW_Tool_Orders.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-18-SW_Tool_Orders.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-18-SW_Tool_Orders.mmd) |
| 19 | `SW_AuthZ` | Standalone wrapper around the deterministic authorization check; logs non-allowed decisions as security events. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-19-SW_AuthZ.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-19-SW_AuthZ.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-19-SW_AuthZ.mmd) |
| 20 | `SW_Compose_Response` | Builds one template reply per case from DB task results (no LLM). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-20-SW_Compose_Response.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-20-SW_Compose_Response.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-20-SW_Compose_Response.mmd) |
| 21 | `SW_Evaluate_Response` | Deterministic output guard for the composed reply. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-21-SW_Evaluate_Response.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-21-SW_Evaluate_Response.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-21-SW_Evaluate_Response.mmd) |
| 22 | `SW_Send_Reply` | Delivery. The SQL gate re-runs the output guard and resolves the destination from the DB; sends via Telegram or SMTP, or records a dry run when `is_test` is true. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-22-SW_Send_Reply.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-22-SW_Send_Reply.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-22-SW_Send_Reply.mmd) |
| 23 | `SW_Review_Decision` | Human approve/reject of a pending refund or quote; then sends a decision notice. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-23-SW_Review_Decision.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-23-SW_Review_Decision.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-23-SW_Review_Decision.mmd) |
| 24 | `SW_Send_Decision_Notice` | Composes and delivers a template notice after a human decision, behind its own output guard. | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-24-SW_Send_Decision_Notice.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-24-SW_Send_Decision_Notice.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-24-SW_Send_Decision_Notice.mmd) |
| 25 | `WF_Review_Webhook` | HTTP entry point for human review decisions (POST /review-decision, header authentication). | [PNG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-25-WF_Review_Webhook.png) \| [SVG](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-25-WF_Review_Webhook.svg) \| [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-25-WF_Review_Webhook.mmd) |
| 26 | `SW_Record_Outcome` | Records one routing outcome per task (confidence, threshold used, decision). | [Mermaid](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/workflow-26-SW_Record_Outcome.mmd) (PNG/SVG not yet added) |
| 27 | `SW_Set_Outcome` | Sets the final outcome of a recorded routing decision (once). | Diagram not yet added |
| 28 | `SW_Optimize_Routing` | Proposes a change to the confidence threshold from recorded outcomes. Never activates a change. | Diagram not yet added |
| 29 | `SW_Memory` | Advisory resolution memory: propose, decide (named human) and search approved entries. | Diagram not yet added |
| 30 | `WF_Nightly_Regression` | Runs the deterministic SQL regression suite nightly (02:00 cron) or manually. | Diagram not yet added |
| 31 | `SW_Trace` | Shared tracing: validates and normalizes a span, redacts sensitive keys, inserts it into `traces`. | Diagram not yet added |

## Technology stack

n8n (orchestration, sub-workflows) | Groq API (`openai/gpt-oss-120b`, fallback `openai/gpt-oss-20b`) | Supabase / PostgreSQL (PL/pgSQL functions, RLS enabled) | Telegram Bot API, SMTP, IMAP | Mermaid (diagrams)

## Database overview

22 tables, 3 views and 33 SQL functions across 22 migration files. See [database documentation](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/DATABASE_DOCUMENTATION.md).

## Security mechanisms

Fail-closed defaults, tenant-scoped lookups, deterministic authorization, never-trust-LLM-text rule, redacted traces, hash-only security events, header-authenticated webhooks, RLS with no public policies. See [security and privacy](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SECURITY_AND_PRIVACY.md).

## Testing summary

| Category | Historical status (developer-confirmed) |
|---|---|
| Project Completion | PASS |
| Overall QA | PASS |
| Overall Testing | PASS |
| Database Validation | PASS |
| SQL Validation | PASS |
| Workflow Validation | PASS |
| Agent Planning | PASS |
| Adversarial Defense | PASS |
| Self-Improving Routing | PASS |
| Integration Validation | PASS |
| Error Handling | PASS |
| Final Project Acceptance | PASS |

The original project includes 18 SQL test/fixture scripts and 25 workflow test/diagnostic files; these files are not part of this repository. Details: [testing and QA report](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/TESTING_AND_QA_REPORT.md).

## Repository structure

This repository currently contains documentation and diagrams, all in the root folder:

- Documentation: `*.md` files listed in the Documentation section above
- Architecture diagram: `system-architecture.mmd`, `.png`, `.svg`
- Workflow diagrams: `workflow-NN-<WorkflowName>.mmd`, `.png`, `.svg` (see the Workflows table for which formats exist)
- Call graph: `workflow-call-graph.mmd`, `.png`

The workflow JSON exports, SQL migration files and example request payloads are not published in this repository.

## Setup

Short version: run the migrations in order, create the n8n credentials, import the workflows in dependency order, relink the sub-workflow ids, test with `is_test: true`. Full steps: [setup guide](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/SETUP_GUIDE.md). The migration and workflow files referenced there are not included in this repository.

## Limitations

Mock commerce data, English-only sanitizer patterns, regex-based order/amount extraction, no real payment execution, memory not wired into the planner. Full list: [limitations](https://github.com/mahimmustafiq-art/autonomous-case-resolution-agent/blob/main/LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md).

## Author

Khalid Mostafiq Mahim - [github.com/mahimmustafiq-art](https://github.com/mahimmustafiq-art). Related: [multi-agent-business-operations-platform](https://github.com/mahimmustafiq-art/multi-agent-business-operations-platform), [ai-negotiation-platform](https://github.com/mahimmustafiq-art/ai-negotiation-platform).
