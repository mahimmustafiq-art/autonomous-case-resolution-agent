# Deployment Guide

This guide lists deployment considerations that follow from the implementation. It does not prescribe a hosting product.

1. **Separate environments.** Use a test Supabase project and n8n instance first; keep `is_test` traffic and live traffic apart (budgets are tracked separately: `budget.global_test` vs `budget.global`).
2. **Activation order.** Activate sub-workflows first, then ingress workflows last. Keep ingress inactive until credentials and relinks are verified.
3. **Webhooks.** Serve n8n over HTTPS, use long random header-auth secrets, and change the default paths if desired. No rate limiting exists in the workflows; add it at the proxy.
4. **Database access.** n8n needs a privileged role; the migrations enable RLS and revoke public privileges. Do not expose the service key to browsers.
5. **Budgets and prices.** Set realistic monthly limits. Prices in `llm.prices` are estimates verified on the date stored in the config; re-verify before relying on them.
6. **Real delivery.** Live mode sends via Telegram or SMTP only when `is_test` is false and the output guard passes. Start with test accounts.
7. **Nightly regression.** Activate `WF_Nightly_Regression` (02:00) and watch for FAIL.
8. **Monitoring.** Query `v_case_trace_timeline`, `v_customer_month_spend`, `v_global_month_spend`, `security_events`, and cases in `awaiting_human`, `escalated`, `needs_identity_review`.
9. **Human queue.** Someone must review pending refunds/quotes via `WF_Review_Webhook`; otherwise cases wait.
10. **Data protection.** Add retention and deletion policies before processing real personal data.
