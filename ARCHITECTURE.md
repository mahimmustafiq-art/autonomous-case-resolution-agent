# Architecture

![System architecture](../../diagrams/system-architecture.png)

Source: [system-architecture.mmd](../../diagrams/system-architecture.mmd) | [SVG](../../diagrams/system-architecture.svg) | [call graph](../../diagrams/workflow-call-graph.svg)

The diagram contains only components present in the exported workflows and SQL.

## Layers
| Layer | Components | Notes |
|---|---|---|
| Ingress | `WF_Ingress_Webhook`, `WF_Ingress_IMAP`, `WF_Ingress_Telegram` | Normalize to one message shape; call `SW_Process_Inbound` |
| Pipeline | `SW_Process_Inbound`, `SW_Handle_Message` | Gate: only a new, open, identified, sanitized case is processed |
| Identity and input defense | `SW_Ingest_Core`, `SW_Identity`, `SW_Sanitize` | `fn_resolve_identity`, `fn_ingest_message`, `fn_sanitize_message` |
| Planning | `SW_Process_Case`, `SW_Supervisor_Plan`, `SW_Groq_Call` | LLM plan, `fn_create_plan` validation; flagged input escalates without LLM |
| Execution | `SW_Execute_Case`, `SW_Run_Task`, 4 handlers, `SW_Tool_Orders` | `fn_claim_next_task`, routing-confidence gate, `fn_authz_check` inside tool functions |
| Response | `SW_Compose_Response`, `SW_Evaluate_Response`, `SW_Send_Reply` | Template reply, output guard, delivery gate |
| Human approval | `WF_Review_Webhook`, `SW_Review_Decision`, `SW_Send_Decision_Notice` | Named reviewer, audit row, decision notice |
| Routing feedback | `SW_Record_Outcome`, `SW_Set_Outcome`, `SW_Optimize_Routing` | Proposals only; decide/rollback are SQL functions |
| Operations | `WF_Nightly_Regression`, `SW_Memory`, `SW_AuthZ`, `SW_Trace` | Regression, advisory memory, standalone authz wrapper, tracing |

## Main data flow
1. Ingress normalizes the message, `SW_Process_Inbound` -> `SW_Handle_Message` -> `SW_Ingest_Core`.
2. Identity resolved; `fn_ingest_message` stores the message (key `channel:direction:external_id`) and creates/attaches the case by `(channel, thread_key)`; a thread owned by another customer opens a separate `needs_identity_review` case.
3. Sanitizer scans the text and stores `sanitized_body` and `injection_flag`.
4. If the case is new and open: plan -> execute loop -> compose -> output guard -> delivery gate -> send.
5. If the case is active but not open (waiting for a human), the message only sets `followup_pending` (`fn_flag_followup`).
6. A human decision arrives via `WF_Review_Webhook`; the decision notice is composed and delivered through its own guard.

## Escalation paths
Flagged input, low routing confidence, unsupported intent, refund above the auto limit, denied/failed task, output-guard violation, unresolved identity, and budget exhaustion all end in a human-visible state (`escalated`, `awaiting_human`, `needs_identity_review`) rather than an automatic action.

## What is not wired together
`SW_Memory` and `SW_AuthZ` are not called by other workflows (authorization runs inside the SQL tool functions). Routing proposals are decided with SQL functions, not a workflow. See [limitations](../handoff/LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md).
