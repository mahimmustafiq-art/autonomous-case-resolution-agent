# Limitations and Future Improvements

## Limitations (from the implementation)
- Commerce data is mock; no payment is executed. `processed` refunds and `sent` quotes are never set by a workflow.
- Sanitizer rules are English-only regexes; they are a signal, with SQL layers as the real defense.
- Order number and refund amount are extracted by regex and must each appear exactly once; otherwise the task escalates.
- Only three specialist handlers exist; billing_question, general_support and unknown intents always escalate.
- One plan per case; no re-planning (`plan_version` is always 1, `replaces_plan_id` unused).
- `SW_Memory` is not connected to the planner; `SW_AuthZ` is not called by other workflows (authorization runs inside SQL tool functions).
- Routing proposals are approved/rolled back with SQL functions only; no workflow sets routing outcomes automatically.
- Confidence handling: the comment in `017` says a missing confidence is treated as 0 (fail closed), but `SW_Run_Task` lets tasks without confidence proceed (legacy path) and recording then reports invalid input. To be confirmed and aligned.
- A delivery claimed as `sending` is not auto-recovered if a run stops mid-send.
- Cost figures are estimates from configured prices; trace system version is hard-coded `0.1.0` in workflows.
- No rate limiting, retention or consent handling.
- Exported IMAP trigger filters on a test subject marker.

## Future improvements
Add a review UI and workflows for routing proposals; auto-set outcomes from human review; connect memory hints to the planner with advisory-only prompts; multilingual sanitizer rules; more specialist handlers; re-planning; delivery recovery job; real payment-provider integration behind the approval gate; retention and privacy controls.
