# Project Overview

**Autonomous Case Resolution Agent: Planning, Adversarial Defense and Self-Improving Routing** is a modular multi-workflow system built on n8n, Groq and Supabase/PostgreSQL for small e-commerce and service businesses.

## What it does
1. Receives a customer message from webhook, e-mail or Telegram.
2. Resolves who the customer is, stores the message once (idempotent), attaches it to a case, and runs a rule-based injection check.
3. Asks an LLM for a short task plan (only if the input is clean), validates the plan in SQL, and executes tasks in dependency order.
4. Handles order-status lookups automatically; creates refund requests and quotes as *pending* items; escalates everything else.
5. Composes a template reply from database results, checks it with an output guard, and delivers it through a hard gate.
6. Lets a named human approve or reject pending refunds/quotes and sends a decision notice.
7. Records routing outcomes and proposes (never applies) confidence-threshold changes.

## Principles
- The LLM is a planner. Permissions, amounts, prices and wording come from deterministic code and the database.
- Fail closed: missing config, DB errors, unchecked messages and unknown actions all stop or escalate.
- Every consequential step leaves an audit trail (traces, usage ledger, security events, approval decisions).

## Scope and honesty
- Commerce data (orders, products) is mock data; the system never moves money. Approval sets a status, it does not pay.
- Historical testing was confirmed PASS by the developer. See [TESTING_AND_QA_REPORT](testing/TESTING_AND_QA_REPORT.md).
- Portfolio project; not described as client work.

Next: [Architecture](architecture/ARCHITECTURE.md), [Workflow documentation](workflows/WORKFLOW_DOCUMENTATION.md).
