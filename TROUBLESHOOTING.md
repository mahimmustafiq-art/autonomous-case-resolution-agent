# Troubleshooting

The cases below are historical troubleshooting notes for the original implementation. Since its workflows, SQL, and example payloads are not included here, treat these as diagnostic pointers rather than validated instructions for this checkout.

| Symptom | Cause | Fix |
|---|---|---|
| Execute Workflow node fails / "workflow not found" | `REPLACE_WITH_*_WORKFLOW_ID` not relinked | Relink per the SETUP_GUIDE table |
| Webhook returns 401/403 | Header auth missing or wrong | Send the configured header name/value |
| `invalid_input` (400) | Missing/invalid channel, identity or message id | Check the request against `examples/` |
| Ingest status `skipped_reason: duplicate` | Same `channel:direction:external_message_id` already stored | Use a new `message_id` |
| `needs_identity_review` | Identity unresolved, or thread owned by another customer | Resolve manually; the message is kept |
| `not_sanitized` / `message_unchecked` | Sanitizer failed or rules missing in `system_config` | Check `sanitizer.rules`; re-run `fn_sanitize_message(id, true)` |
| Case `escalated` with no plan | Message flagged by the sanitizer (LLM skipped on purpose) | Review `security_events`; human handles |
| `plan_exists` / `case_not_ready` | One plan per case; case not open/planning | Expected on repeats |
| `budget_exhausted` | Customer or global monthly cap reached, or budget config missing | Raise limits in `system_config` / `customers.budget_limit_usd` |
| `pricing_missing` | Model id has no price entry | Add the model to `llm.prices` after verifying the official price |
| `llm_bad_json` / `llm_truncated` | Model output not valid or cut off | Retry; increase tokens in the plan call |
| Task `needs_human`: `low_routing_confidence` | Confidence below the active threshold | Expected; human reviews |
| Task `needs_human`: `order_number_missing_or_ambiguous` | Not exactly one `ORD-...` in the messages | Ask the customer for one order number |
| Delivery `blocked` | Output guard rule or case/customer state | Read `r_reason` / `security_events` (`EVAL_*`) |
| Delivery `in_progress` forever | A previous attempt claimed `sending` and the run stopped before finishing | Inspect `outbound_deliveries`; reset the row manually after confirming nothing was sent |
| Delivery `skipped` | Webhook channel has no push; no valid e-mail/chat id | Expected / fix the identity |
| `ingest_race_unexpected` | Unique-key conflict that the lock should prevent | Retry; report if repeated |
