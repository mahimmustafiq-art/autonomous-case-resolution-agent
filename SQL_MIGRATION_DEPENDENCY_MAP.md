# SQL Migration Dependency Map

> **Historical record:** This map was assembled from SQL and workflow source files that are not present in this repository. No migration was executed during this release. Dependencies, object counts, function definitions, and test markers below are retained as source-bundle notes and have not been verified against the current checkout.

Derived from file headers (`Depends on:`), `create` statements and workflow SQL. Nothing was executed.

## Recommended apply order (from file numbering and declared dependencies)
001 -> 001a -> 001b (fixtures) -> 001c -> 001d -> 002 -> 003 -> 004 -> 005 -> 006 -> 007 -> 008 -> 009 -> 010 -> 011 -> 012 -> 013 -> 014 -> 015 -> 016 -> 017 -> 018 -> 019

## Supersession / re-definition (same function defined in more than one file)
| Function | Defined in |
|---|---|
| fn_ingest_message | 001d_ingest_core.sql, 013_thread_reopen.sql |
| fn_create_plan | 005_plan.sql, 017_plan_confidence.sql |

- `013_thread_reopen.sql` replaces `fn_ingest_message` from `001d` (adds active-case-only attach and a new partial unique index).
- `017_plan_confidence.sql` replaces `fn_create_plan` from `005` (adds optional per-task confidence).
- `018_followup.sql` header warns: do not re-run `001d_ingest_core.sql` or `005_plan.sql` afterwards (would overwrite the newer definitions).

## Migrations
| File | Class | Declared dependencies | Tables created | Tables altered (add column) | Functions | Test end-marker |
|---|---|---|---|---|---|---|
| 001_core_schema.sql | SQL migration | - | case_tasks, cases, customer_identities, customers, messages, regression_results, regression_runs, regression_tests, resolution_memory, routing_config, routing_outcomes, security_events, system_config, traces, usage_ledger | - | fn_budget_status, set_updated_at | - |
| 001a_usage_pricing_patch.sql | SQL migration | 001_core_schema.sql (already applied) | - | traces, usage_ledger | fn_estimate_cost | - |
| 001b_test_fixtures.sql | SQL test fixtures | 001_core_schema.sql | - | - | - | - |
| 001c_identity_resolution.sql | SQL migration | 001_core_schema.sql (customers, customer_identities) | - | - | fn_resolve_identity | - |
| 001d_ingest_core.sql | SQL migration | 001_core_schema.sql (messages, cases, system_config) | - | - | fn_ingest_message | - |
| 001d_test.sql | SQL test | - | - | - | - | M3.2_DB_TEST_PASSED |
| 002_orders_authz.sql | SQL migration | 001_core_schema.sql (customers, system_config, cases, set_updated_at) | order_items, orders, refund_requests | - | fn_authz_check | - |
| 002_test.sql | SQL test | - | - | - | - | M4.1_DB_TEST_PASSED |
| 003_sanitizer.sql | SQL migration | 001_core_schema.sql (messages, security_events, system_config) | - | - | fn_sanitize_message | - |
| 003_test.sql | SQL test | - | - | - | - | M4.3a_DB_TEST_PASSED |
| 004_test.sql | SQL test | - | - | - | - | M5.1_DB_TEST_PASSED |
| 004_tools.sql | SQL migration | 002_orders_authz.sql (orders, order_items, refund_requests, fn_authz_check) | - | - | fn_tool_create_refund, fn_tool_get_order | - |
| 005_plan.sql | SQL migration | 001_core_schema.sql (cases, case_tasks) | - | - | fn_create_plan | - |
| 005_test.sql | SQL test | - | - | - | - | M5.2a_DB_TEST_PASSED |
| 006_task_engine.sql | SQL migration | 001_core_schema.sql (cases, case_tasks), 005_plan.sql | - | - | fn_claim_next_task, fn_complete_task, fn_fail_task, fn_mark_task_needs_human, fn_task_skip_dependents | - |
| 006_test.sql | SQL test | - | - | - | - | M5.3a_DB_TEST_PASSED |
| 007_support_lookup.sql | SQL migration | 002_orders_authz.sql (customers, orders) | - | - | fn_support_find_order | - |
| 007_test.sql | SQL test | - | - | - | - | M5.3c_DB_TEST_PASSED |
| 008_products_quote.sql | SQL migration | 001_core_schema.sql (customers, cases, set_updated_at) | products, quote_requests | - | fn_sales_create_quote, fn_sales_find_products | - |
| 008_test.sql | SQL test | - | - | - | - | M5.3e_DB_TEST_PASSED |
| 009_response_composer.sql | SQL migration | 001_core_schema.sql (cases, case_tasks, messages), 005_plan.sql, 006_task_engine.sql | - | - | fn_compose_response | - |
| 009_test.sql | SQL test | - | - | - | - | M5.3f_DB_TEST_PASSED |
| 010_response_eval.sql | SQL migration | 001_core_schema.sql, 002_orders_authz.sql, 009_response_composer.sql | - | - | fn_evaluate_response | - |
| 011_human_approval.sql | SQL migration | 001_core_schema.sql, 002_orders_authz.sql (refund_requests, orders), 008_products_quote.sql (quote_requests), 009/010 (compose/eval) | approval_decisions | - | fn_review_decision | - |
| 011_test.sql | SQL test | - | - | - | - | M5.8a_DB_TEST_PASSED |
| 012_outbound_delivery.sql | SQL migration | 001_core_schema.sql, 009_response_composer.sql, 010_response_eval.sql | outbound_deliveries | - | fn_finish_delivery, fn_prepare_delivery | - |
| 012_test.sql | SQL test | - | - | - | - | M5.9b1_DB_TEST_PASSED |
| 013_thread_reopen.sql | SQL migration | 001_core_schema.sql, 001d_ingest_core.sql | - | - | fn_ingest_message | - |
| 014_routing.sql | SQL migration | 001_core_schema.sql (routing_config, routing_outcomes, case_tasks) | - | - | fn_decide_routing_proposal, fn_optimize_routing, fn_record_routing_outcome, fn_rollback_routing, fn_set_routing_outcome | - |
| 014_test.sql | SQL test | - | - | - | - | M6.1_DB_TEST_PASSED |
| 015_memory.sql | SQL migration | 001_core_schema.sql (resolution_memory, customers, cases) | - | - | fn_decide_memory, fn_propose_memory, fn_search_memory | - |
| 015_test.sql | SQL test | - | - | - | - | M7.1_DB_TEST_PASSED |
| 016_regression.sql | SQL migration | 001 (regression_*), 002 (fn_authz_check), 003 (fn_sanitize_message), 005 (fn_create_plan) | - | - | fn_run_regression | - |
| 017_plan_confidence.sql | SQL migration | 005_plan.sql (fn_create_plan), 001_core_schema.sql (case_tasks.input) | - | - | fn_create_plan | - |
| 017_test.sql | SQL test | - | - | - | - | M6.2a_DB_TEST_PASSED |
| 018_followup.sql | SQL migration | 001_core_schema.sql (cases, messages), 013_thread_reopen.sql | - | cases | fn_flag_followup | - |
| 018_manual_test.sql | SQL test | - | - | - | - | - |
| 018_test.sql | SQL test | - | - | - | - | G5_DB_TEST_PASSED |
| 019_decision_notice.sql | SQL migration | 002, 008, 011 (approval_decisions), 012 (outbound_deliveries, fn_finish_delivery) | - | - | fn_compose_decision_notice, fn_prepare_decision_delivery | - |
| 019_test.sql | SQL test | - | - | - | - | G4_DB_TEST_PASSED |
| run_task_test_setup.sql | SQL manual test helper | - | - | - | - | - |

## Functions and the workflows that call them
| Function | Defined in | Called from workflows |
|---|---|---|
| fn_authz_check | 002_orders_authz.sql | SW_AuthZ |
| fn_budget_status | 001_core_schema.sql | SW_Groq_Call, WF01_Postgres_Connectivity_Test, WF01_Postgres_Connectivity_Test__1_ |
| fn_claim_next_task | 006_task_engine.sql | SW_Run_Task, SW_Run_Task_v2, SW_Run_Task_v3, SW_Run_Task_v4, SW_Run_Task_v5 |
| fn_complete_task | 006_task_engine.sql | SW_Run_Task, SW_Run_Task_v2, SW_Run_Task_v3, SW_Run_Task_v4, SW_Run_Task_v5 |
| fn_compose_decision_notice | 019_decision_notice.sql | SW_Send_Decision_Notice |
| fn_compose_response | 009_response_composer.sql | SW_Compose_Response |
| fn_create_plan | 005_plan.sql, 017_plan_confidence.sql | SW_Supervisor_Plan |
| fn_decide_memory | 015_memory.sql | SW_Memory |
| fn_decide_routing_proposal | 014_routing.sql | - (SQL-only / test-only) |
| fn_estimate_cost | 001a_usage_pricing_patch.sql | SW_Groq_Call |
| fn_evaluate_response | 010_response_eval.sql | SW_Evaluate_Response |
| fn_fail_task | 006_task_engine.sql | SW_Run_Task, SW_Run_Task_v3, SW_Run_Task_v4, SW_Run_Task_v5 |
| fn_finish_delivery | 012_outbound_delivery.sql | SW_Send_Decision_Notice, SW_Send_Reply |
| fn_flag_followup | 018_followup.sql | SW_Handle_Message |
| fn_ingest_message | 001d_ingest_core.sql, 013_thread_reopen.sql | SW_Ingest_Core |
| fn_mark_task_needs_human | 006_task_engine.sql | SW_Run_Task, SW_Run_Task_v2, SW_Run_Task_v3, SW_Run_Task_v4, SW_Run_Task_v5 |
| fn_optimize_routing | 014_routing.sql | SW_Optimize_Routing |
| fn_prepare_decision_delivery | 019_decision_notice.sql | SW_Send_Decision_Notice |
| fn_prepare_delivery | 012_outbound_delivery.sql | SW_Send_Reply |
| fn_propose_memory | 015_memory.sql | SW_Memory |
| fn_record_routing_outcome | 014_routing.sql | SW_Record_Outcome |
| fn_resolve_identity | 001c_identity_resolution.sql | SW_Identity |
| fn_review_decision | 011_human_approval.sql | SW_Review_Decision |
| fn_rollback_routing | 014_routing.sql | - (SQL-only / test-only) |
| fn_run_regression | 016_regression.sql | WF_Nightly_Regression |
| fn_sales_create_quote | 008_products_quote.sql | SW_Handle_Quote, SW_Run_Task_v4 |
| fn_sales_find_products | 008_products_quote.sql | SW_Handle_Quote, SW_Run_Task_v4 |
| fn_sanitize_message | 003_sanitizer.sql | SW_Sanitize |
| fn_search_memory | 015_memory.sql | SW_Memory |
| fn_set_routing_outcome | 014_routing.sql | SW_Set_Outcome |
| fn_support_find_order | 007_support_lookup.sql | SW_Handle_OrderStatus, SW_Handle_Refund, SW_Run_Task_v2, SW_Run_Task_v3, SW_Run_Task_v4 |
| fn_task_skip_dependents | 006_task_engine.sql | - (SQL-only / test-only) |
| fn_tool_create_refund | 004_tools.sql | SW_Tool_Orders |
| fn_tool_get_order | 004_tools.sql | SW_Tool_Orders |
| set_updated_at | 001_core_schema.sql | - (SQL-only / test-only) |

## Observations
- Migrations without a matching `*_test.sql` in the archive: 001_core_schema.sql, 001a_usage_pricing_patch.sql, 001c_identity_resolution.sql, 001d_ingest_core.sql, 002_orders_authz.sql, 003_sanitizer.sql, 004_tools.sql, 005_plan.sql, 006_task_engine.sql, 007_support_lookup.sql, 008_products_quote.sql, 009_response_composer.sql, 010_response_eval.sql, 011_human_approval.sql, 012_outbound_delivery.sql, 013_thread_reopen.sql, 014_routing.sql, 015_memory.sql, 016_regression.sql, 017_plan_confidence.sql, 018_followup.sql, 019_decision_notice.sql. Per the developer's confirmation this is an archive gap, not a failed test.
- `fn_budget_status` (001) and `fn_estimate_cost` (001a) are called from SW_Groq_Call SQL.
- `routing_config` seed (5 intents, threshold 0.700) is inserted in `014_routing.sql`.
