# Setup Guide

## Prerequisites
n8n (a version supporting Execute Workflow v1.2, Postgres v2.5, IF v2.2), a Supabase project (PostgreSQL), a Groq API key, optionally a Telegram bot, an SMTP account and an IMAP mailbox.

## 1. Database
Run the files in `database/migrations/` in this order using the Supabase SQL editor: `001`, `001a`, `001c`, `001d`, `002`, `003`, `004`, `005`, `006`, `007`, `008`, `009`, `010`, `011`, `012`, `013`, `014`, `015`, `016`, `017`, `018`, `019`. Each is one transaction. Optionally run `database/fixtures/001b_test_fixtures.sql`. After each migration you may run its `database/tests/*_test.sql`; success is the marker error described in the testing report.

## 2. n8n credentials
Create credentials (the exported workflows reference these names; ids are removed): `Postgres account` (type Postgres), `Groq account` (type groqApi), `Telegram account`, `SMTP account`, `IMAP account`, and two Header Auth credentials for the webhooks. Some Groq-related nodes use the placeholder name `Supabase Postgres`; re-select the Postgres credential there. Never paste keys into chat or workflow JSON.

## 3. Import and relink
Import in this order so sub-workflows exist before their callers: `SW_Trace`, `SW_Groq_Call`, `SW_Identity`, `SW_Sanitize`, `SW_Ingest_Core`, `SW_AuthZ`, `SW_Tool_Orders`, `SW_Handle_OrderStatus`, `SW_Handle_Refund`, `SW_Handle_Quote`, `SW_Handle_Escalate`, `SW_Compose_Response`, `SW_Evaluate_Response`, `SW_Record_Outcome`, `SW_Set_Outcome`, `SW_Run_Task`, `SW_Execute_Case`, `SW_Supervisor_Plan`, `SW_Process_Case`, `SW_Handle_Message`, `SW_Send_Reply`, `SW_Process_Inbound`, `SW_Send_Decision_Notice`, `SW_Review_Decision`, `SW_Optimize_Routing`, `SW_Memory`, `WF_Ingress_Webhook`, `WF_Ingress_IMAP`, `WF_Ingress_Telegram`, `WF_Review_Webhook`, `WF_Nightly_Regression`.
Each `Execute Workflow` node contains `REPLACE_WITH_<NAME>_WORKFLOW_ID`; after import, open each node and select the imported workflow. Nodes to relink:

| Workflow | Execute Workflow node → placeholder |
|---|---|
| `WF_Ingress_Webhook` | `Call_SW_Process_Inbound` → `REPLACE_WITH_SW_PROCESS_INBOUND_WORKFLOW_ID` |
| `WF_Ingress_IMAP` | `Call_SW_Process_Inbound` → `REPLACE_WITH_SW_PROCESS_INBOUND_WORKFLOW_ID` |
| `WF_Ingress_Telegram` | `Call_SW_Process_Inbound` → `REPLACE_WITH_SW_PROCESS_INBOUND_WORKFLOW_ID` |
| `SW_Process_Inbound` | `Call_SW_Handle_Message` → `REPLACE_WITH_SW_HANDLE_MESSAGE_WORKFLOW_ID`<br>`Call_SW_Send_Reply` → `REPLACE_WITH_SW_SEND_REPLY_WORKFLOW_ID`<br>`Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Handle_Message` | `Call_SW_Ingest_Core` → `REPLACE_WITH_SW_INGEST_CORE_WORKFLOW_ID`<br>`Call_SW_Process_Case` → `REPLACE_WITH_SW_PROCESS_CASE_WORKFLOW_ID`<br>`Call_SW_Evaluate_Response` → `REPLACE_WITH_SW_EVALUATE_RESPONSE_WORKFLOW_ID`<br>`Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Ingest_Core` | `Call_SW_Identity` → `REPLACE_WITH_SW_IDENTITY_WORKFLOW_ID`<br>`Call_SW_Sanitize` → `REPLACE_WITH_SW_SANITIZE_WORKFLOW_ID`<br>`Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Identity` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Sanitize` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Process_Case` | `Call_SW_Supervisor_Plan` → `REPLACE_WITH_SW_SUPERVISOR_PLAN_WORKFLOW_ID`<br>`Call_SW_Execute_Case` → `REPLACE_WITH_SW_EXECUTE_CASE_WORKFLOW_ID`<br>`Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Supervisor_Plan` | `Call_SW_Groq_Call` → `REPLACE_WITH_SW_GROQ_CALL_WORKFLOW_ID`<br>`Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Execute_Case` | `Call_SW_Run_Task` → `REPLACE_WITH_SW_RUN_TASK_WORKFLOW_ID`<br>`Call_SW_Compose_Response` → `REPLACE_WITH_SW_COMPOSE_RESPONSE_WORKFLOW_ID`<br>`Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Run_Task` | `Call_Handle_OrderStatus` → `REPLACE_WITH_SW_HANDLE_ORDERSTATUS_WORKFLOW_ID`<br>`Call_Handle_Refund` → `REPLACE_WITH_SW_HANDLE_REFUND_WORKFLOW_ID`<br>`Call_Handle_Quote` → `REPLACE_WITH_SW_HANDLE_QUOTE_WORKFLOW_ID`<br>`Call_Handle_Escalate` → `REPLACE_WITH_SW_HANDLE_ESCALATE_WORKFLOW_ID`<br>`Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID`<br>`Call_SW_Record_Outcome` → `REPLACE_WITH_SW_RECORD_OUTCOME_WORKFLOW_ID` |
| `SW_Handle_OrderStatus` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID`<br>`Call_SW_Tool_Orders` → `REPLACE_WITH_SW_TOOL_ORDERS_WORKFLOW_ID` |
| `SW_Handle_Refund` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID`<br>`Call_SW_Tool_Orders` → `REPLACE_WITH_SW_TOOL_ORDERS_WORKFLOW_ID` |
| `SW_Handle_Quote` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Handle_Escalate` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Tool_Orders` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_AuthZ` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Compose_Response` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Evaluate_Response` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Send_Reply` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Review_Decision` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID`<br>`Call 'SW_Send_Decision_Notice'` → `REPLACE_WITH_SW_SEND_DECISION_NOTICE_WORKFLOW_ID` |
| `SW_Send_Decision_Notice` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `WF_Review_Webhook` | `Call_SW_Review_Decision` → `REPLACE_WITH_SW_REVIEW_DECISION_WORKFLOW_ID` |
| `SW_Record_Outcome` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Set_Outcome` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Optimize_Routing` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |
| `SW_Memory` | `Call_SW_Trace` → `REPLACE_WITH_SW_TRACE_WORKFLOW_ID` |

Also set the sender address in `SW_Send_Reply` and `SW_Send_Decision_Notice` (`sender@example.com` placeholder) and select credentials on every Postgres/Telegram/SMTP/HTTP node. All workflows are exported inactive.

## 4. Configure
Review `system_config`: budgets, `llm.models`, `llm.prices` (estimates), `authz.policy`, `sanitizer.rules`. Seed catalog rows in `products` and mock rows in `orders` if you want to test quotes and order lookups.

## 5. Smoke test (test mode only)
Activate `SW_*` workflows needed by your entry point, then send `examples/webhook-ingest-request.json` with `is_test: true`. Expect an `ok: true` status JSON. In test mode delivery is a recorded dry run and no real message is sent. Check `cases`, `messages`, `traces` and `usage_ledger`.
