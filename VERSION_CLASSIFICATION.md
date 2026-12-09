# Workflow Version Classification

> **Historical record:** This classification was derived from workflow JSON exports in an earlier source bundle. No workflow JSON is included in this repository, so filenames, node counts, active flags, IDs, and canonical/superseded status cannot be rechecked against the current checkout. Treat the tables below as historical notes, not an inventory of published files or live workflows.

Rules used (evidence from the JSON files only):
- **Canonical**: the production-path workflow, ingress/entry workflow, or shared sub-workflow that other canonical workflows call (31).
- **Superseded variant**: an earlier iteration of a canonical workflow.
- **Test harness**: `WF_Test_*` / `TEST_*` manual-trigger workflows that build fixtures, call one workflow, evaluate and clean up.
- **Diagnostic**: `WF00`-`WF02` connectivity / usage-verification workflows.

## SW_Run_Task iterations
| File | Nodes | Active flag | Handlers | Routing gate (DB_Routing_Check) | Outcome recording | Placeholders |
|---|---|---|---|---|---|---|
| SW_Run_Task.json | 31 | True | sub-workflows | yes | yes | 0 |
| SW_Run_Task_v2.json | 21 | False | inline | no | no | 0 |
| SW_Run_Task_v3.json | 33 | False | inline | no | no | 0 |
| SW_Run_Task_v4.json | 43 | False | inline | no | no | 0 |
| SW_Run_Task_v5.json | 23 | False | sub-workflows | no | no | 4 |

Reading: v2 handles order_status only; v3 adds refund; v4 adds quote (all inline); v5 moves handlers into sub-workflows but still has `REPLACE_WITH_*` IDs; `SW_Run_Task.json` additionally has the confidence/routing gate and outcome recording and carries real sub-workflow IDs. **`SW_Run_Task.json` is canonical.** v2-v5 are kept as iteration history (documented, not diagrammed).

## Other superseded / non-canonical files
| File | Class | Note |
|---|---|---|
| WF01_Postgres_Connectivity_Test__1_.json | Superseded (earlier draft) | Same name as WF01_Postgres_Connectivity_Test.json; a placeholder credential id, expects config_rows == 8. The non-suffixed file expects >= 10 and has a real credential id. |
| WF00_Groq_Connectivity_Test.json, WF01_Postgres_Connectivity_Test.json, WF02_Groq_Usage_Verify.json | Diagnostic | Stage-2 connectivity/usage checks. |
| TEST_Run_Task_Trigger_v2.json | Test harness | Hard-coded test case_id. |
| WF_Test_SW_Groq_Call.json / WF_Test_SW_Groq_Call_2.json | Test harness | Reference two different SW_Groq_Call IDs (a placeholder vs a real id); the Supervisor_Plan export references a third value. Indicates re-imports of SW_Groq_Call; to be confirmed by the author. |

## Canonical workflows (diagram order)
| # | Workflow | Layer | Nodes | Active flag in export | Diagram |
|---|---|---|---|---|---|
| 1 | WF_Ingress_Webhook | Ingress | 5 | True | workflow-01-WF_Ingress_Webhook.mmd |
| 2 | WF_Ingress_IMAP | Ingress | 4 | True | workflow-02-WF_Ingress_IMAP.mmd |
| 3 | WF_Ingress_Telegram | Ingress | 4 | True | workflow-03-WF_Ingress_Telegram.mmd |
| 4 | SW_Process_Inbound | Shared/Core | 12 | False | workflow-04-SW_Process_Inbound.mmd |
| 5 | SW_Handle_Message | Shared/Core | 19 | True | workflow-05-SW_Handle_Message.mmd |
| 6 | SW_Ingest_Core | Shared/Core | 12 | True | workflow-06-SW_Ingest_Core.mmd |
| 7 | SW_Identity | Shared/Core | 7 | False | workflow-07-SW_Identity.mmd |
| 8 | SW_Sanitize | Shared/Core | 7 | True | workflow-08-SW_Sanitize.mmd |
| 9 | SW_Process_Case | Shared/Core | 12 | False | workflow-09-SW_Process_Case.mmd |
| 10 | SW_Supervisor_Plan | Shared/Core | 18 | True | workflow-10-SW_Supervisor_Plan.mmd |
| 11 | SW_Groq_Call | Shared/Core | 15 | None | workflow-11-SW_Groq_Call.mmd |
| 12 | SW_Execute_Case | Shared/Core | 13 | False | workflow-12-SW_Execute_Case.mmd |
| 13 | SW_Run_Task | Shared/Core | 31 | True | workflow-13-SW_Run_Task.mmd |
| 14 | SW_Handle_OrderStatus | Shared/Core | 15 | False | workflow-14-SW_Handle_OrderStatus.mmd |
| 15 | SW_Handle_Refund | Shared/Core | 15 | False | workflow-15-SW_Handle_Refund.mmd |
| 16 | SW_Handle_Quote | Shared/Core | 14 | False | workflow-16-SW_Handle_Quote.mmd |
| 17 | SW_Handle_Escalate | Shared/Core | 7 | False | workflow-17-SW_Handle_Escalate.mmd |
| 18 | SW_Tool_Orders | Shared/Core | 9 | False | workflow-18-SW_Tool_Orders.mmd |
| 19 | SW_AuthZ | Shared/Core | 7 | False | workflow-19-SW_AuthZ.mmd |
| 20 | SW_Compose_Response | Shared/Core | 7 | False | workflow-20-SW_Compose_Response.mmd |
| 21 | SW_Evaluate_Response | Shared/Core | 7 | True | workflow-21-SW_Evaluate_Response.mmd |
| 22 | SW_Send_Reply | Shared/Core | 16 | True | workflow-22-SW_Send_Reply.mmd |
| 23 | SW_Review_Decision | Shared/Core | 10 | True | workflow-23-SW_Review_Decision.mmd |
| 24 | SW_Send_Decision_Notice | Shared/Core | 19 | True | workflow-24-SW_Send_Decision_Notice.mmd |
| 25 | WF_Review_Webhook | Review/Ops | 5 | True | workflow-25-WF_Review_Webhook.mmd |
| 26 | SW_Record_Outcome | Shared/Core | 7 | True | workflow-26-SW_Record_Outcome.mmd |
| 27 | SW_Set_Outcome | Shared/Core | 7 | True | workflow-27-SW_Set_Outcome.mmd |
| 28 | SW_Optimize_Routing | Shared/Core | 7 | True | workflow-28-SW_Optimize_Routing.mmd |
| 29 | SW_Memory | Shared/Core | 11 | True | workflow-29-SW_Memory.mmd |
| 30 | WF_Nightly_Regression | Review/Ops | 4 | True | workflow-30-WF_Nightly_Regression.mmd |
| 31 | SW_Trace | Shared/Core | 5 | None | workflow-31-SW_Trace.mmd |

`active` is the value stored in the export, not a verified live state.
