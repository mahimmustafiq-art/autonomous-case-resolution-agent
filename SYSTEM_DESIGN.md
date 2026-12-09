# System Design

> This document summarizes the original system design. Its SQL and workflow sources are not published in this repository; states, constraints, defaults, and controls below should be checked against source before implementation or operational use.

## State machines
**Case** (`cases.status`): `open`, `needs_identity_review`, `planning`, `executing`, `awaiting_customer`, `awaiting_human`, `escalated`, `resolved`, `failed`, `closed`. A message on a thread whose case is `resolved/closed/failed` starts a new case (migration 013).

**Task** (`case_tasks.status`): `pending`, `blocked`, `ready`, `running`, `succeeded`, `failed`, `skipped`, `needs_clarification`, `needs_human`, `cancelled`. Rules in `006_task_engine.sql`: one running task per case; a task is claimable only when all dependencies are `succeeded`; retryable failure returns to `ready` until `max_attempts`; non-retryable failure skips all transitive dependents; `needs_human` pauses the case (`awaiting_human`).

**Refund / quote**: refund `pending_approval -> approved | rejected` (`processed` exists in the schema but no workflow sets it); quote `pending_review -> approved | rejected` (`sent` unused by workflows).

**Delivery** (`outbound_deliveries.status`): `pending`, `sending`, `sent`, `failed`, `skipped`; max 3 attempts; `sent` is final.

## Idempotency and concurrency
- Inbound messages: unique `idempotency_key`; duplicates return the existing case.
- Transaction-scoped advisory locks per thread/message, plan, task, quote, refund, compose, delivery, review, routing config and memory group.
- One plan per case, one composed reply per case, one decision per refund/quote, one delivery per message.

## LLM gateway and budget
`SW_Groq_Call`: validate input -> read `llm.models`, `llm.limits` and `llm.prices` -> estimate cost (`fn_estimate_cost`) -> `fn_budget_status` for customer and global month -> reject or call primary -> fallback only for network/404/408/429/5xx/empty responses -> write `usage_ledger` and `traces`. Rejection codes: `budget_exhausted`, `pricing_missing`, `config_unavailable`. Costs are **estimates** from provider-reported tokens and configured prices (not provider-reported charges). Defaults in `system_config`: customer 0.50 USD/month, global 5.00, test global 1.00, warn ratio 0.8. Cached tokens are priced separately; reasoning tokens are metadata and are not added again.

## Tracing
`SW_Trace` and the inline span builders write one row per span into `traces` (trace id, parent, workflow, type, status, latency, tokens, cost, attributes). Keys such as api_key/authorization/password/secret are redacted; message bodies, identities and reply text are intentionally not logged.

## Configuration
All tunables live in `system_config` (versioned rows): `llm.*`, `budget.*`, `authz.policy`, `sanitizer.rules`, `system.version`. Routing thresholds live in `routing_config`.

## Fail-closed summary
Unchecked or flagged message -> no LLM / no handler. Missing authz policy -> denied. Missing sanitizer rules -> flagged and body stays unchecked. DB error in a tool -> not authorized. Output guard error -> not passed.
