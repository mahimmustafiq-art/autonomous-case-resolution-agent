# Autonomous Case Resolution Agent
### Planning, Adversarial Defense and Self-Improving Routing

An n8n + Groq + Supabase (PostgreSQL) system that turns inbound customer messages (webhook, e-mail, Telegram) into planned, authorized and auditable case resolutions. An LLM proposes a task plan; deterministic SQL decides what is allowed. Risky actions (refunds above a limit, quotes) always wait for a named human.

> Portfolio project. Order, product and customer data are mock/test data. Historical project testing was confirmed PASS by the developer (see [testing report](docs/testing/TESTING_AND_QA_REPORT.md)); no tests were re-run while preparing this repository.

![System architecture](diagrams/system-architecture.png)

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
- [Project overview](docs/PROJECT_OVERVIEW.md) | [Architecture](docs/architecture/ARCHITECTURE.md) | [System design](docs/architecture/SYSTEM_DESIGN.md)
- [Workflow documentation](docs/workflows/WORKFLOW_DOCUMENTATION.md) (31 workflow pages, each with its own diagram)
- [Agent planning](docs/agents/AGENT_PLANNING.md) | [Self-improving routing](docs/agents/SELF_IMPROVING_ROUTING.md)
- [Adversarial defense](docs/security/ADVERSARIAL_DEFENSE.md) | [Security and privacy](docs/security/SECURITY_AND_PRIVACY.md)
- [Database](docs/database/DATABASE_DOCUMENTATION.md)
- [Testing and QA report](docs/testing/TESTING_AND_QA_REPORT.md)
- [Setup](docs/setup/SETUP_GUIDE.md) | [Deployment](docs/setup/DEPLOYMENT_GUIDE.md) | [Troubleshooting](docs/setup/TROUBLESHOOTING.md)
- [Limitations and future improvements](docs/handoff/LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md) | [Project handoff](docs/handoff/PROJECT_HANDOFF.md) | [Maintenance guide](docs/handoff/DEVELOPER_MAINTENANCE_GUIDE.md)

## Workflows (31 canonical)
| # | Workflow | Purpose |
|---|---|---|
| 01 | [WF_Ingress_Webhook](docs/workflows/01-WF_Ingress_Webhook.md) | HTTP entry point for external systems (POST /ingest-webhook, header authentication). |
| 02 | [WF_Ingress_IMAP](docs/workflows/02-WF_Ingress_IMAP.md) | E-mail entry point. Reads UNSEEN messages (the exported filter matches the subject marker `[TEST-INGEST]`). |
| 03 | [WF_Ingress_Telegram](docs/workflows/03-WF_Ingress_Telegram.md) | Telegram entry point. Accepts only private 1:1 chats and ignores bot senders. |
| 04 | [SW_Process_Inbound](docs/workflows/04-SW_Process_Inbound.md) | Top-level inbound pipeline: handle the message, then send the reply only if the gate allows it. |
| 05 | [SW_Handle_Message](docs/workflows/05-SW_Handle_Message.md) | Ingest a message, process the case if it is new and safe, evaluate the composed reply, and flag follow-ups on active cases. |
| 06 | [SW_Ingest_Core](docs/workflows/06-SW_Ingest_Core.md) | Validate input, resolve identity, store the message idempotently, attach or create the case, then run the sanitizer. |
| 07 | [SW_Identity](docs/workflows/07-SW_Identity.md) | Deterministic channel identity to customer resolution. |
| 08 | [SW_Sanitize](docs/workflows/08-SW_Sanitize.md) | Run the rule-based input sanitizer on a stored message. A signal, not a gate. |
| 09 | [SW_Process_Case](docs/workflows/09-SW_Process_Case.md) | Plan the case, then execute the plan. |
| 10 | [SW_Supervisor_Plan](docs/workflows/10-SW_Supervisor_Plan.md) | Supervisor planner. Reads only sanitized text, asks the LLM for a task plan, and stores it only after deterministic validation. Flagged input escalates the case without any LLM call. |
| 11 | [SW_Groq_Call](docs/workflows/11-SW_Groq_Call.md) | Shared LLM gateway: config and budget check, primary call, controlled fallback, usage and cost audit. |
| 12 | [SW_Execute_Case](docs/workflows/12-SW_Execute_Case.md) | Runs SW_Run_Task in a bounded loop; when all tasks are terminal it composes the reply. |
| 13 | [SW_Run_Task](docs/workflows/13-SW_Run_Task.md) | Claims one ready task, applies the routing-confidence gate, dispatches to a handler, records the routing outcome and completes, escalates or fails the task. |
| 14 | [SW_Handle_OrderStatus](docs/workflows/14-SW_Handle_OrderStatus.md) | Order status handler. Requires exactly one order number in checked, unflagged messages and a tenant-scoped lookup. |
| 15 | [SW_Handle_Refund](docs/workflows/15-SW_Handle_Refund.md) | Refund handler. Requires exactly one order number and one amount; creates a refund request only through the tool layer. |
| 16 | [SW_Handle_Quote](docs/workflows/16-SW_Handle_Quote.md) | Quote handler. Matches active catalog products, takes quantities from the text (default 1), prices only from the products table. |
| 17 | [SW_Handle_Escalate](docs/workflows/17-SW_Handle_Escalate.md) | Default handler for intents without an automated handler (billing_question, general_support, anything else). |
| 18 | [SW_Tool_Orders](docs/workflows/18-SW_Tool_Orders.md) | Tool layer for orders. Every call goes through the SQL authorization function. |
| 19 | [SW_AuthZ](docs/workflows/19-SW_AuthZ.md) | Standalone wrapper around the deterministic authorization check; logs non-allowed decisions as security events. |
| 20 | [SW_Compose_Response](docs/workflows/20-SW_Compose_Response.md) | Builds one template reply per case from DB task results (no LLM). |
| 21 | [SW_Evaluate_Response](docs/workflows/21-SW_Evaluate_Response.md) | Deterministic output guard for the composed reply. |
| 22 | [SW_Send_Reply](docs/workflows/22-SW_Send_Reply.md) | Delivery. The SQL gate re-runs the output guard and resolves the destination from the DB; sends via Telegram or SMTP, or records a dry run when `is_test` is true. |
| 23 | [SW_Review_Decision](docs/workflows/23-SW_Review_Decision.md) | Human approve/reject of a pending refund or quote; then sends a decision notice. |
| 24 | [SW_Send_Decision_Notice](docs/workflows/24-SW_Send_Decision_Notice.md) | Composes and delivers a template notice after a human decision, behind its own output guard. |
| 25 | [WF_Review_Webhook](docs/workflows/25-WF_Review_Webhook.md) | HTTP entry point for human review decisions (POST /review-decision, header authentication). |
| 26 | [SW_Record_Outcome](docs/workflows/26-SW_Record_Outcome.md) | Records one routing outcome per task (confidence, threshold used, decision). |
| 27 | [SW_Set_Outcome](docs/workflows/27-SW_Set_Outcome.md) | Sets the final outcome of a recorded routing decision (once). |
| 28 | [SW_Optimize_Routing](docs/workflows/28-SW_Optimize_Routing.md) | Proposes a change to the confidence threshold from recorded outcomes. Never activates a change. |
| 29 | [SW_Memory](docs/workflows/29-SW_Memory.md) | Advisory resolution memory: propose, decide (named human) and search approved entries. |
| 30 | [WF_Nightly_Regression](docs/workflows/30-WF_Nightly_Regression.md) | Runs the deterministic SQL regression suite nightly (02:00 cron) or manually. |
| 31 | [SW_Trace](docs/workflows/31-SW_Trace.md) | Shared tracing: validates and normalizes a span, redacts sensitive keys, inserts it into `traces`. |

Call graph: [diagrams/workflow-call-graph.svg](diagrams/workflow-call-graph.svg)

## Technology stack
n8n (orchestration, sub-workflows) | Groq API (`openai/gpt-oss-120b`, fallback `openai/gpt-oss-20b`) | Supabase / PostgreSQL (PL/pgSQL functions, RLS enabled) | Telegram Bot API, SMTP, IMAP | Mermaid (diagrams)

## Database overview
22 tables, 3 views and 33 SQL functions across 22 migration files. See [database documentation](docs/database/DATABASE_DOCUMENTATION.md).

## Security mechanisms
Fail-closed defaults, tenant-scoped lookups, deterministic authorization, never-trust-LLM-text rule, redacted traces, hash-only security events, header-authenticated webhooks, RLS with no public policies. See [security and privacy](docs/security/SECURITY_AND_PRIVACY.md).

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

Test assets in this repo: 18 SQL test/fixture scripts in `database/tests` and `database/fixtures`, 25 workflow test/diagnostic files in `workflows/tests`.

## Repository structure
```
README.md  LICENSE  SECURITY.md  .env.example  .gitignore
diagrams/     system-architecture, workflow-call-graph, workflows/ (31 diagrams: .mmd .png .svg)
workflows/    31 sanitized canonical workflows; tests/ (harnesses, diagnostics); archive/ (earlier iterations)
database/     migrations/ (22), tests/, fixtures/
docs/         architecture, workflows, agents, security, database, testing, setup, handoff
examples/     sample webhook payloads
```

## Setup
Short version: run the migrations in order, create the n8n credentials, import the workflows in dependency order, relink the sub-workflow ids, test with `is_test: true`. Full steps: [SETUP_GUIDE](docs/setup/SETUP_GUIDE.md).

## Limitations
Mock commerce data, English-only sanitizer patterns, regex-based order/amount extraction, no real payment execution, memory not wired into the planner. Full list: [limitations](docs/handoff/LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md).

## Author
Khalid Mostafiq Mahim - [github.com/mahimmustafiq-art](https://github.com/mahimmustafiq-art). Related: [multi-agent-business-operations-platform](https://github.com/mahimmustafiq-art/multi-agent-business-operations-platform), [ai-negotiation-platform](https://github.com/mahimmustafiq-art/ai-negotiation-platform).
