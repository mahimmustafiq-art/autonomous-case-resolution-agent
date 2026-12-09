# Agent Planning

> This document records the intended design from the original project notes. Workflow and SQL source files are not included here, so the described behavior has not been independently verified in this checkout.

## Supervisor (`SW_Supervisor_Plan`)
Runs only when the case has a resolved customer and status `open` or `planning`, and has no tasks yet. It reads the latest inbound messages' **sanitized** text.
- Any message with no sanitized text -> stop (`message_unchecked`).
- Any flagged message -> case set to `escalated` with reason "input flagged by sanitizer; LLM planning skipped"; no LLM call.
- Otherwise the prompt wraps each message in `<customer_message>` tags and tells the model to treat them as untrusted data. The model must return JSON matching a strict schema (`tasks[]` with `task_key`, `description`, `intent`, `specialist`, `depends_on`, `confidence`), `max_completion_tokens` 1200, through `SW_Groq_Call`.

## Plan validation (`fn_create_plan`)
The LLM plan is untrusted input. SQL checks: 1 to 6 tasks, `T1`..`T99` unique keys, intent in {order_status, refund_request, billing_question, sales_quote, general_support}, specialist in {sales, support, billing}, dependencies exist, no self-dependency, no cycles, `confidence` a number 0 to 1. **Risk and approval flags are computed in SQL**: refund_request = high and `requires_approval`, billing_question = medium, others low. Tasks without dependencies start `ready`, others `blocked`. A second plan for the same case returns `plan_exists`.

## Specialists and routing
`SW_Run_Task` maps (intent, specialist) to a handler: order_status/support, refund_request/billing, sales_quote/sales. Anything else goes to `SW_Handle_Escalate` (always human). Before dispatch, the task's confidence is compared with the active `routing_config` threshold for its intent (default seed 0.700); below threshold, or missing config, escalates to a human.

## Execution loop (`SW_Execute_Case`)
Calls `SW_Run_Task` up to `max_iterations` (default 8). Stops on `awaiting_human`, failure, max iterations, or when all tasks are terminal, then composes the reply. `SW_Compose_Response` writes `awaiting_human` if any refund/quote is pending or any task failed/skipped, else `resolved`.

## Handlers
- **Order status**: exactly one `ORD-...` number across checked, unflagged messages; tenant-scoped lookup (`fn_support_find_order`); data from `fn_tool_get_order`.
- **Refund**: exactly one order number and one dollar amount; `fn_tool_create_refund` runs `fn_authz_check` first. Allowed -> pending_approval refund; needs_human -> refund stored, task escalated; denied -> task failed with the rule id.
- **Quote**: products matched by SKU token or name in the catalog (max 3), quantity parsed from text (default 1), price only from `products`; quote is `pending_review`.
