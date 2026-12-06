# Source File Inventory

Total files: **102** (41 SQL, 61 workflow JSON).

| File | Type | Classification | Bytes | Notes |
|---|---|---|---|---|
| 001_core_schema.sql | SQL | SQL migration | 38410 |  |
| 001a_usage_pricing_patch.sql | SQL | SQL migration | 3727 |  |
| 001b_test_fixtures.sql | SQL | SQL test fixtures | 1064 |  |
| 001c_identity_resolution.sql | SQL | SQL migration | 3243 |  |
| 001d_ingest_core.sql | SQL | SQL migration | 6409 |  |
| 001d_test.sql | SQL | SQL test | 2425 |  |
| 002_orders_authz.sql | SQL | SQL migration | 10705 |  |
| 002_test.sql | SQL | SQL test | 4256 |  |
| 003_sanitizer.sql | SQL | SQL migration | 13925 |  |
| 003_test.sql | SQL | SQL test | 8049 |  |
| 004_test.sql | SQL | SQL test | 2758 |  |
| 004_tools.sql | SQL | SQL migration | 3271 |  |
| 005_plan.sql | SQL | SQL migration | 6690 |  |
| 005_test.sql | SQL | SQL test | 5308 |  |
| 006_task_engine.sql | SQL | SQL migration | 11059 |  |
| 006_test.sql | SQL | SQL test | 6628 |  |
| 007_support_lookup.sql | SQL | SQL migration | 1709 |  |
| 007_test.sql | SQL | SQL test | 2275 |  |
| 008_products_quote.sql | SQL | SQL migration | 9895 |  |
| 008_test.sql | SQL | SQL test | 7077 |  |
| 009_response_composer.sql | SQL | SQL migration | 6339 |  |
| 009_test.sql | SQL | SQL test | 7693 |  |
| 010_response_eval.sql | SQL | SQL migration | 5720 |  |
| 011_human_approval.sql | SQL | SQL migration | 9064 |  |
| 011_test.sql | SQL | SQL test | 11392 |  |
| 012_outbound_delivery.sql | SQL | SQL migration | 11809 |  |
| 012_test.sql | SQL | SQL test | 9142 |  |
| 013_thread_reopen.sql | SQL | SQL migration | 6334 |  |
| 014_routing.sql | SQL | SQL migration | 16208 |  |
| 014_test.sql | SQL | SQL test | 7540 |  |
| 015_memory.sql | SQL | SQL migration | 11353 |  |
| 015_test.sql | SQL | SQL test | 7245 |  |
| 016_regression.sql | SQL | SQL migration | 7753 |  |
| 017_plan_confidence.sql | SQL | SQL migration | 7034 |  |
| 017_test.sql | SQL | SQL test | 2288 |  |
| 018_followup.sql | SQL | SQL migration | 2882 |  |
| 018_manual_test.sql | SQL | SQL test | 1482 |  |
| 018_test.sql | SQL | SQL test | 3922 |  |
| 019_decision_notice.sql | SQL | SQL migration | 14682 |  |
| 019_test.sql | SQL | SQL test | 7303 |  |
| SW_AuthZ.json | workflow JSON | Canonical workflow | 8979 | 7 nodes, active=False |
| SW_Compose_Response.json | workflow JSON | Canonical workflow | 8596 | 7 nodes, active=False |
| SW_Evaluate_Response.json | workflow JSON | Canonical workflow | 9107 | 7 nodes, active=True |
| SW_Execute_Case.json | workflow JSON | Canonical workflow | 14374 | 13 nodes, active=False |
| SW_Groq_Call.json | workflow JSON | Canonical workflow | 36846 | 15 nodes, active=None |
| SW_Handle_Escalate.json | workflow JSON | Canonical workflow | 8295 | 7 nodes, active=False |
| SW_Handle_Message.json | workflow JSON | Canonical workflow | 20989 | 19 nodes, active=True |
| SW_Handle_OrderStatus.json | workflow JSON | Canonical workflow | 16507 | 15 nodes, active=False |
| SW_Handle_Quote.json | workflow JSON | Canonical workflow | 16807 | 14 nodes, active=False |
| SW_Handle_Refund.json | workflow JSON | Canonical workflow | 17571 | 15 nodes, active=False |
| SW_Identity.json | workflow JSON | Canonical workflow | 9051 | 7 nodes, active=False |
| SW_Ingest_Core.json | workflow JSON | Canonical workflow | 16870 | 12 nodes, active=True |
| SW_Memory.json | workflow JSON | Canonical workflow | 15540 | 11 nodes, active=True |
| SW_Optimize_Routing.json | workflow JSON | Canonical workflow | 9270 | 7 nodes, active=True |
| SW_Process_Case.json | workflow JSON | Canonical workflow | 12778 | 12 nodes, active=False |
| SW_Process_Inbound.json | workflow JSON | Canonical workflow | 12516 | 12 nodes, active=False |
| SW_Record_Outcome.json | workflow JSON | Canonical workflow | 9254 | 7 nodes, active=True |
| SW_Review_Decision.json | workflow JSON | Canonical workflow | 13125 | 10 nodes, active=True |
| SW_Run_Task.json | workflow JSON | Canonical workflow | 34213 | 31 nodes, active=True |
| SW_Run_Task_v2.json | workflow JSON | Superseded variant (SW_Run_Task iteration) | 18996 | 21 nodes, active=False |
| SW_Run_Task_v3.json | workflow JSON | Superseded variant (SW_Run_Task iteration) | 31377 | 33 nodes, active=False |
| SW_Run_Task_v4.json | workflow JSON | Superseded variant (SW_Run_Task iteration) | 50493 | 43 nodes, active=False |
| SW_Run_Task_v5.json | workflow JSON | Superseded variant (SW_Run_Task iteration) | 25965 | 23 nodes, active=False |
| SW_Sanitize.json | workflow JSON | Canonical workflow | 8517 | 7 nodes, active=True |
| SW_Send_Decision_Notice.json | workflow JSON | Canonical workflow | 23964 | 19 nodes, active=True |
| SW_Send_Reply.json | workflow JSON | Canonical workflow | 20047 | 16 nodes, active=True |
| SW_Set_Outcome.json | workflow JSON | Canonical workflow | 8638 | 7 nodes, active=True |
| SW_Supervisor_Plan.json | workflow JSON | Canonical workflow | 24110 | 18 nodes, active=True |
| SW_Tool_Orders.json | workflow JSON | Canonical workflow | 12183 | 9 nodes, active=False |
| SW_Trace.json | workflow JSON | Canonical workflow | 8154 | 5 nodes, active=None |
| TEST_Run_Task_Trigger_v2.json | workflow JSON | Test harness (manual trigger) | 1258 | 2 nodes, active=False |
| WF00_Groq_Connectivity_Test.json | workflow JSON | Diagnostic / connectivity workflow | 5919 | 4 nodes, active=None |
| WF01_Postgres_Connectivity_Test.json | workflow JSON | Diagnostic / connectivity workflow | 2221 | 3 nodes, active=False |
| WF01_Postgres_Connectivity_Test__1_.json | workflow JSON | Superseded variant (earlier draft) | 1958 | 3 nodes, active=None |
| WF02_Groq_Usage_Verify.json | workflow JSON | Diagnostic / connectivity workflow | 3820 | 4 nodes, active=False |
| WF_Ingress_IMAP.json | workflow JSON | Canonical workflow | 4282 | 4 nodes, active=True |
| WF_Ingress_Telegram.json | workflow JSON | Canonical workflow | 4352 | 4 nodes, active=True |
| WF_Ingress_Webhook.json | workflow JSON | Canonical workflow | 4945 | 5 nodes, active=True |
| WF_Nightly_Regression.json | workflow JSON | Canonical workflow | 3157 | 4 nodes, active=True |
| WF_Review_Webhook.json | workflow JSON | Canonical workflow | 4649 | 5 nodes, active=True |
| WF_Test_SW_AuthZ.json | workflow JSON | Test harness workflow | 8290 | 7 nodes, active=False |
| WF_Test_SW_Compose_Response.json | workflow JSON | Test harness workflow | 10554 | 7 nodes, active=False |
| WF_Test_SW_Evaluate_Response.json | workflow JSON | Test harness workflow | 14326 | 7 nodes, active=False |
| WF_Test_SW_Execute_Case.json | workflow JSON | Test harness workflow | 14896 | 7 nodes, active=False |
| WF_Test_SW_Groq_Call.json | workflow JSON | Test harness workflow | 4221 | 4 nodes, active=None |
| WF_Test_SW_Groq_Call_2.json | workflow JSON | Test harness workflow | 4727 | 5 nodes, active=None |
| WF_Test_SW_Handle_Escalate.json | workflow JSON | Test harness workflow | 7521 | 7 nodes, active=False |
| WF_Test_SW_Handle_Message.json | workflow JSON | Test harness workflow | 12551 | 7 nodes, active=False |
| WF_Test_SW_Identity.json | workflow JSON | Test harness workflow | 6804 | 6 nodes, active=False |
| WF_Test_SW_Ingest_Core.json | workflow JSON | Test harness workflow | 10851 | 7 nodes, active=False |
| WF_Test_SW_Process_Case.json | workflow JSON | Test harness workflow | 10468 | 7 nodes, active=False |
| WF_Test_SW_Process_Inbound.json | workflow JSON | Test harness workflow | 10061 | 7 nodes, active=False |
| WF_Test_SW_Review_Decision.json | workflow JSON | Test harness workflow | 12427 | 7 nodes, active=False |
| WF_Test_SW_Run_Task_Billing.json | workflow JSON | Test harness workflow | 13730 | 7 nodes, active=False |
| WF_Test_SW_Run_Task_Sales.json | workflow JSON | Test harness workflow | 12813 | 7 nodes, active=False |
| WF_Test_SW_Sanitize.json | workflow JSON | Test harness workflow | 8188 | 7 nodes, active=False |
| WF_Test_SW_Send_Reply.json | workflow JSON | Test harness workflow | 12109 | 7 nodes, active=False |
| WF_Test_SW_Set_Outcome.json | workflow JSON | Test harness workflow | 8273 | 7 nodes, active=False |
| WF_Test_SW_Supervisor_Plan.json | workflow JSON | Test harness workflow | 11196 | 7 nodes, active=False |
| WF_Test_SW_Tool_Orders.json | workflow JSON | Test harness workflow | 9159 | 7 nodes, active=False |
| WF_Test_SW_Trace.json | workflow JSON | Test harness workflow | 3114 | 4 nodes, active=None |
| run_task_test_setup.sql | SQL | SQL manual test helper | 1458 |  |
