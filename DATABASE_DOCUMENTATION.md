# Database Documentation

PostgreSQL (Supabase). 22 migration files, 22 tables, 3 views, 33 functions. Apply in the order listed in [SETUP_GUIDE](../setup/SETUP_GUIDE.md). Migration files are idempotent where possible (`if not exists`, `create or replace`).

## Tables
| Table | Purpose |
|---|---|
| customers | Tenant; status active/suspended/deleted; optional per-customer budget |
| customer_identities | Channel identity (email, telegram id, external ref) to one customer; unique per value |
| cases | Case with status, thread key (unique per active case), follow-up flags |
| messages | Inbound/outbound messages; idempotency key; `sanitized_body`, `injection_flag`, trust level |
| case_tasks | Plan tasks, dependencies, status, risk, attempts, result/error |
| orders / order_items | Mock orders (tenant = customer) |
| refund_requests | Refunds; composite FK to the owning customer; authz decision and rule id |
| products / quote_requests | Catalog and pending quotes (one open quote per case) |
| approval_decisions | Audit: one human decision per refund/quote |
| outbound_deliveries | Send state, retries, destination, provider ref |
| routing_config / routing_outcomes | Versioned thresholds and recorded outcomes |
| resolution_memory | Human-approved advisory memory with full-text index |
| security_events | Sanitizer/authz/output-guard events (hash only) |
| usage_ledger / traces | LLM usage and estimated cost; trace spans |
| regression_tests / runs / results | Deterministic regression suite and history |
| system_config | Versioned JSON configuration |

Views: `v_customer_month_spend`, `v_global_month_spend`, `v_case_trace_timeline` (security invoker).

## Functions by area
| Area | Functions |
|---|---|
| Budget and cost | fn_budget_status, fn_estimate_cost |
| Identity and ingest | fn_resolve_identity, fn_ingest_message, fn_flag_followup |
| Security | fn_sanitize_message, fn_authz_check, fn_evaluate_response |
| Planning and tasks | fn_create_plan, fn_claim_next_task, fn_complete_task, fn_fail_task, fn_mark_task_needs_human, fn_task_skip_dependents |
| Tools and specialists | fn_tool_get_order, fn_tool_create_refund, fn_support_find_order, fn_sales_find_products, fn_sales_create_quote |
| Response and delivery | fn_compose_response, fn_prepare_delivery, fn_finish_delivery, fn_compose_decision_notice, fn_prepare_decision_delivery |
| Human review | fn_review_decision |
| Routing | fn_record_routing_outcome, fn_set_routing_outcome, fn_optimize_routing, fn_decide_routing_proposal, fn_rollback_routing |
| Memory | fn_propose_memory, fn_decide_memory, fn_search_memory |
| QA | fn_run_regression |
| Helper | set_updated_at |

## Configuration keys (`system_config`)
`schema.version`, `system.version`, `llm.models` (primary `openai/gpt-oss-120b`, fallback `openai/gpt-oss-20b`), `llm.prices` (estimates; source URL and verification date stored with the values), `llm.limits`, `budget.customer_default`, `budget.global`, `budget.global_test`, `authz.policy` (refund_auto_limit_usd 25, refund_max_usd 500, refund_window_days 30), `sanitizer.rules`.

## Migration notes
- `001a` patches the usage ledger/traces with token detail and the price config.
- `013` redefines `fn_ingest_message` (replaces `001d`); `017` redefines `fn_create_plan` (replaces `005`). Do not re-run `001d` or `005` afterwards.
- `001b` creates two test customers used by Groq test workflows. `*_test.sql` scripts roll back and end with a `..._DB_TEST_PASSED` marker exception when all assertions pass.
- Full dependency map: see [SQL_MIGRATION_DEPENDENCY_MAP](SQL_MIGRATION_DEPENDENCY_MAP.md).
