# Developer Maintenance Guide

This guide describes maintenance tasks for the original implementation bundle. That bundle is not included in this repository; the commands and database objects below cannot be applied to this checkout. For checks of the published documentation and diagrams, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Where things live
Policy and tunables: `system_config` (authz, budgets, prices, sanitizer rules, models). Routing thresholds: `routing_config`. Behavior: SQL functions. Orchestration and result shaping: n8n Code nodes (each workflow has `Prepare`, `Build_Result`, `Return` with consistent shapes).

## Common changes
- **Change refund limits:** update `authz.policy` (`refund_auto_limit_usd`, `refund_max_usd`, `refund_window_days`).
- **Add a sanitizer rule:** append to `sanitizer.rules.rules` (id, category, severity, POSIX ARE pattern); re-scan with `fn_sanitize_message(id, true)`. Invalid patterns are reported as `SAN_RULE_INVALID` and flag the message.
- **Change a model or price:** update `llm.models`/`llm.prices` with the verified official price and date; unknown models are rejected (`pricing_missing`).
- **Change budgets:** `budget.*` or `customers.budget_limit_usd`.
- **Add an intent:** update the intent lists in `fn_create_plan` and `fn_propose_memory`, seed `routing_config`, extend the planner schema enum in `SW_Supervisor_Plan`, add a handler and route in `SW_Run_Task`, add reply templates in `fn_compose_response`, extend output-guard amount checks if new amounts appear, add regression tests.
- **Add a tool:** put authorization in SQL first (`fn_authz_check` actions), then a tool function, then the workflow wrapper.

## Rules to keep
Never let LLM text grant permission; keep the output guard and the delivery gate in the same transaction; do not log message bodies; keep redefinitions idempotent (`create or replace`) and note supersession in the file header.

## Debugging
Follow `trace_id` through `traces`/`v_case_trace_timeline`; check `usage_ledger` for cost; `security_events` for blocked content; `approval_decisions` for human actions.

## Before publishing changes
Run the SQL tests in a test project, run the relevant `WF_Test_*` harness, then `WF_Nightly_Regression`.
