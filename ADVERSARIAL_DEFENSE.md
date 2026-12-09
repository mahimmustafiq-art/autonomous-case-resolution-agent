# Adversarial Defense

> This threat model and its listed controls are design documentation. The workflow and SQL implementation needed to verify them is not included in this repository.

Threat model: customer text, e-mails and any retrieved content are untrusted and may contain prompt injection, privilege claims, data-exfiltration requests, or attempts to trigger refunds.

| # | Layer | Mechanism | Where |
|---|---|---|---|
| 1 | Input sanitizer | NFKC normalization, removal of zero-width/control/tag characters, 15 regex rules (instruction override, fake system markers, privilege claims, auth bypass, prompt/secret extraction, other-customer data, DB dump, pre-approval claims, auto-refund demands, SQL fragments, tool-invocation text, hidden HTML, long encoded blobs). Produces `sanitized_body` (comments/tags stripped), `injection_flag`, and a `security_events` row per rule with a SHA-256 hash, never raw text. | `fn_sanitize_message` |
| 2 | Signal, not gate | Trust level stays `untrusted`; sanitizer grants nothing. Missing/invalid rule config => flagged, body stays NULL (unchecked). | same |
| 3 | LLM isolation | The planner reads only `sanitized_body`; unchecked messages stop the flow; flagged messages skip the LLM and escalate the case. | `SW_Supervisor_Plan` |
| 4 | Plan validation | Fixed intent/specialist lists, dependency/cycle checks, risk computed in SQL. | `fn_create_plan` |
| 5 | Deterministic authorization | `fn_authz_check`: customer must exist and be active; policy must exist; action in {view_order, refund_request}; order must belong to the customer (not-owned and not-found look identical); refundable status, positive amount, remaining balance including pending refunds, 30-day window, auto limit 25 USD, max 500 USD (above => human). LLM text is never an input. | SQL |
| 6 | Tool-argument validation | UUID/amount validation in `SW_Tool_Orders`; amounts parsed by regex and required to be unique; prices only from `products`; tenant-scoped lookups. | handlers, `SW_Tool_Orders` |
| 7 | Output guard | Blocks replies containing the word "approved", secrets-like text, another tenant's order number or e-mail, empty bodies, or dollar amounts not present in the case's task results. Violations set the case to `awaiting_human` and log a security event. | `fn_evaluate_response` |
| 8 | Delivery hard gate | The guard is re-run inside the same SQL call that claims the send; destination comes from the DB (never from message text); e-mail subject has CR/LF stripped; max 3 attempts; one delivery per message. | `fn_prepare_delivery` |
| 9 | Human approval | Only a named human reviewer; one decision per item; approving re-checks balance/window and never pays. Decision notices are templates from DB rows, never include the reviewer note, and are blocked on wrong wording or payment claims ("paid", "refunded"). | `fn_review_decision`, `fn_prepare_decision_delivery` |
| 10 | Memory guard | Proposed memory must be PII-free (e-mail, order numbers, 7+ digits) and free of override text; only approved rows are searchable; authority is fixed `advisory`. | `fn_propose_memory` |
| 11 | Budget | Per-customer and global caps stop runaway LLM cost. | `SW_Groq_Call` |

## Known limits
Sanitizer patterns are English-only and regex-based; novel obfuscation can bypass them. That is why layers 5 to 9 do not depend on the sanitizer. The regression suite includes five deterministic checks (override text flagged, clean text not flagged, cross-tenant order denied, refund above limit needs human, dependency cycle rejected).
