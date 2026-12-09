# Architecture

This page describes the system architecture recorded in the project documentation. Workflow JSON and SQL implementation sources are not included in this repository, so the diagrams and behavior descriptions are not an implementation verification.

![Documented system architecture](system-architecture.png)

Sources: [Mermaid diagram](system-architecture.mmd) · [SVG](system-architecture.svg) · [workflow call graph](workflow-call-graph.svg) · [call graph source](workflow-call-graph.mmd).

## Documented layers

| Layer | Components described | Role in the design |
|---|---|---|
| Ingress | `WF_Ingress_Webhook`, `WF_Ingress_IMAP`, `WF_Ingress_Telegram` | Normalize inbound messages and hand them to shared processing. |
| Pipeline | `SW_Process_Inbound`, `SW_Handle_Message` | Coordinate ingestion, case handling, evaluation, and reply flow. |
| Identity and input defense | `SW_Ingest_Core`, `SW_Identity`, `SW_Sanitize` | Resolve channel identity, record messages, and screen input. |
| Planning | `SW_Process_Case`, `SW_Supervisor_Plan`, `SW_Groq_Call` | Request a plan from an LLM and validate it through database rules. |
| Execution | `SW_Execute_Case`, `SW_Run_Task`, handlers, `SW_Tool_Orders` | Execute supported tasks and route unsupported or risky work for review. |
| Response | `SW_Compose_Response`, `SW_Evaluate_Response`, `SW_Send_Reply` | Compose and check a response before delivery. |
| Human review | `WF_Review_Webhook`, `SW_Review_Decision`, `SW_Send_Decision_Notice` | Record a review decision and issue a notice. |
| Operations | Routing, regression, memory, tracing workflows | Record outcomes, suggest routing changes, and support operations. |

## Described message flow

1. An ingress channel normalizes a message and passes it to shared processing.
2. Identity resolution and ingestion associate the message with a customer and case.
3. A sanitizer screens the message; the design says flagged or unchecked input does not reach planning.
4. A planner proposes tasks; database functions are described as validating the plan and authorization.
5. Handlers execute supported tasks, with review or escalation paths for other outcomes.
6. A response is composed and checked before the channel delivery step.

## Integration boundaries

The design identifies n8n as the orchestrator, PostgreSQL/Supabase as the application store and deterministic policy layer, Groq as the planning model endpoint, and Telegram/SMTP/IMAP as channel integrations. These are documented boundaries; credentials, endpoint configuration, database policies, and the deployed workflow graph are not available in this repository for verification.

## Documented gaps

The companion notes say that memory is not connected to the planner, authorization is enforced inside SQL tool functions rather than through a standalone wrapper, routing proposals require manual decisions, and a delivery interrupted while sending has no automatic recovery. See [limitations](LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md).
