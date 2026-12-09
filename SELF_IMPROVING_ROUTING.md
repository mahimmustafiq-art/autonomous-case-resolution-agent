# Self-Improving Routing

> This is a design description retained from the original project notes. Database and workflow sources are not present here, so the described behavior and thresholds are not verified by this repository.

## Data collection
`SW_Run_Task` calls `SW_Record_Outcome` for each handled task: intent, specialist, confidence, `threshold_used`, `config_version`, decision (`auto_handled` or `escalated`), outcome `pending`. One row per task (idempotent). `SW_Set_Outcome` later sets the final outcome once, from a source (`human_review`, `customer_feedback`, `automatic_check`, `regression_test`); decision/outcome pairs must match (escalated -> escalated_confirmed / escalated_unnecessary / failed; auto_handled -> resolved_correct / resolved_incorrect / failed).

## Optimizer (`fn_optimize_routing`, via `SW_Optimize_Routing`)
Per intent, using outcomes recorded under the active config version:
- needs at least `min_samples` decided outcomes (default 30), else `insufficient_data`;
- **raise** the threshold if the auto-handled error rate is above 10% (at least 10 auto-handled);
- **lower** it if more than 50% of escalations were unnecessary (at least 10 escalations) and the auto error rate is at most 2%;
- step 0.01 to 0.10 (default 0.05), clamped to the row's bounds (seed 0.500 to 0.950).
Result is a `proposed` row only. One open proposal per intent.

## Human control
`fn_decide_routing_proposal` (approve/reject) and `fn_rollback_routing` accept only a named human (names like agent, system, llm, ai, bot, n8n, optimizer are rejected). Approval re-checks the step size (<= 0.10) and that `human_approval_required` is unchanged, supersedes the old row and activates the new one. Rollback restores the latest superseded threshold as a new active row. Confidence is for routing only, never for authorization; the policy flag (refund_request requires approval) is never changed by the optimizer.

## What is automated and what is not
Automated: recording, proposing. Manual: setting outcomes (via `SW_Set_Outcome`), approving/rejecting proposals and rollback (SQL). The exports contain no workflow that sets outcomes automatically.
