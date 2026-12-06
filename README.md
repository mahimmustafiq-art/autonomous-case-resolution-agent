Autonomous Case Resolution Agent

Planning, Authorization, Adversarial Defense & Self-Improving Routing

A modular, multi-workflow AI system built with n8n, Groq, and Supabase/PostgreSQL that receives customer cases, plans tasks, validates permissions, executes supported actions, and escalates decisions requiring human approval.

<p align="center">
  <a href="https://youtu.be/m-Ad-fbN0P0">
    <img src="https://img.youtube.com/vi/m-Ad-fbN0P0/0.jpg" alt="Watch Autonomous Case Resolution Agent Demo" width="720">
  </a>
</p>
<p align="center">
  <b>▶ Watch Project Demo</b>
</p>

⸻

Overview

Autonomous Case Resolution Agent is a multi-workflow automation system designed for small e-commerce and service businesses.

It processes customer messages from multiple channels, identifies customers, creates or updates cases, generates validated task plans, executes authorized operations, and delivers guarded responses.

Rather than allowing an LLM to independently control business operations, the system uses deterministic SQL functions, authorization checks, validation gates, and human approval for consequential decisions.

Key Features

* Multi-Channel Intake: Receives customer messages through Webhook, Email (IMAP), and Telegram.
* Customer Identity Resolution: Identifies customers and prevents duplicate message ingestion.
* AI Task Planning: Uses Groq-powered LLM planning with database validation.
* Task Execution Engine: Executes supported tasks in dependency order.
* Order Status Handling: Automatically handles supported order-status requests.
* Refund & Quote Requests: Creates pending requests rather than independently approving financial actions.
* Authorization Controls: Validates permissions before consequential operations.
* Adversarial Input Defense: Detects suspicious or potentially malicious instructions.
* Response Guard: Evaluates generated responses before delivery.
* Human-in-the-Loop: Supports named reviewer approval or rejection.
* Audit & Observability: Records traces, usage information, security events, and approval decisions.
* Self-Improving Routing: Records outcomes and proposes routing-threshold changes without automatically applying them.
* Nightly Regression: Supports scheduled regression checks.

System Architecture

The architecture separates message intake, identity resolution, input defense, planning, execution, response validation, and human approval.

Additional architecture resources:

* System Architecture Source
* System Architecture SVG
* Workflow Call Graph
* Architecture Documentation
* System Design

How It Works

1. Message Intake: Receives customer messages from supported channels.
2. Identity Resolution: Identifies the customer and associates the message with the correct case.
3. Input Sanitization: Checks incoming content for potentially malicious instructions.
4. AI Planning: Generates a task plan when the input passes the required checks.
5. Plan Validation: Validates proposed tasks against database rules and permissions.
6. Task Execution: Executes supported operations in dependency order.
7. Response Composition: Creates a response using validated database results.
8. Output Evaluation: Applies response validation and delivery safeguards.
9. Human Review: Sends pending decisions to a named reviewer.
10. Outcome Recording: Records results and generates routing improvement proposals.

Unsupported, suspicious, unauthorized, or uncertain operations are escalated rather than blindly executed.

Technology Stack

Technology	Purpose
n8n	Workflow orchestration and automation
Groq	LLM inference and task planning
Supabase	Managed PostgreSQL infrastructure
PostgreSQL	Database, validation, authorization and execution logic
SQL Functions	Deterministic business rules and task validation
Telegram	Customer messaging channel
IMAP / SMTP	Email intake and delivery
Mermaid	Architecture and workflow diagrams

Workflow Architecture

The project uses modular workflows with separate responsibilities.

Workflow Group	Responsibility
Ingress Workflows	Webhook, IMAP and Telegram intake
Core Processing	Identity, ingestion and sanitization
Planning	Supervisor planning and LLM gateway
Execution	Task management and specialist handlers
Authorization	Permission and business-rule validation
Response	Composition, evaluation and delivery
Human Review	Approval decisions and notifications
Routing Feedback	Outcome recording and optimization proposals
Operations	Tracing, memory and regression checks

Individual workflow diagrams are available in the repository root. Files are named using the workflow-XX-... convention.

Webhook Examples

The project exposes two webhook entry points:

* WF_Ingress_Webhook
* WF_Review_Webhook

Both require Header Authentication credentials configured in n8n.

Example: Inbound Webhook Request

Replace the placeholder values with your configured environment values.

curl -X POST "$N8N_BASE_URL/webhook/ingest-webhook" \
  -H "$WEBHOOK_AUTH_HEADER_NAME: $WEBHOOK_AUTH_HEADER_VALUE" \
  -H "Content-Type: application/json" \
  -d @examples/webhook-ingest-request.json

The request body should follow the input structure defined by the Normalize node in WF_Ingress_Webhook.

Test Mode

Setting is_test: true makes the pipeline use test budgets and records a dry-run delivery instead of sending a real message.

Use test data only.

Installation & Setup

Prerequisites

* n8n with compatible workflow node versions
* Supabase project with PostgreSQL
* Groq API key
* Optional Telegram bot
* Optional SMTP account
* Optional IMAP mailbox

Setup Instructions

The complete installation process is documented separately.

1. Create a Supabase project.
2. Apply database migrations in the documented order.
3. Configure the required n8n credentials.
4. Import workflows in dependency order.
5. Relink Execute Workflow nodes.
6. Configure system budgets, authorization policies, and LLM settings.
7. Configure sender addresses and messaging credentials.
8. Run the smoke tests using test mode.

Detailed instructions:

* Setup Guide
* Deployment Guide
* Database Documentation
* Troubleshooting

All exported workflows are inactive by default. Configure credentials and workflow references before activation.

Security & Privacy

Security is a core design consideration.

* LLM-generated plans do not independently grant permissions.
* Database functions enforce authorization and business rules.
* Incoming messages pass through sanitization checks.
* Unknown or unauthorized actions fail closed or escalate.
* Cross-customer order access is restricted.
* Sensitive message content is excluded from trace records.
* Workflow credentials and secret values are not included in the public repository.
* Human approval is required for designated pending decisions.

Important: The system stores customer message text and identity information. A complete production retention, deletion, and consent-management process is not implemented. Do not use real customer personal data without implementing the necessary privacy controls.

Read Security & Privacy before deploying or adapting the project.

Testing & Quality Assurance

The project includes database test scripts, workflow test harnesses, connectivity diagnostics, and regression checks.

The repository’s QA report records the following developer-confirmed historical results:

Validation Area	Historical Status
Project Completion	PASS
Database Validation	PASS
SQL Validation	PASS
Workflow Validation	PASS
Agent Planning	PASS
Adversarial Defense	PASS
Self-Improving Routing	PASS
Integration Validation	PASS
Error Handling	PASS
Final Project Acceptance	PASS

These are historical developer-confirmed results. They were not independently re-executed while preparing this public repository.

See Testing & QA Report for the testing assets and coverage details.

Project Limitations

* Commerce orders and product information use mock data.
* The system does not move money or execute actual payments.
* Refund approval changes a request status; it does not issue a payment.
* Quotes and refunds requiring review remain pending until a human decision.
* Self-improving routing produces proposals rather than automatically changing production thresholds.
* Production-grade customer data retention and deletion processes are not implemented.

See Limitations & Future Improvements.

Documentation

Document	Description
Project Overview	Project scope and functionality
Architecture	System architecture and data flow
System Design	Technical design
Agent Planning	AI planning and execution
Adversarial Defense	Input security and defense
Security & Privacy	Security controls and privacy considerations
Database Documentation	Database structure and functions
Self-Improving Routing	Routing feedback and proposals
Testing & QA Report	Historical validation and test coverage
Setup Guide	Installation and configuration
Deployment Guide	Deployment instructions
Troubleshooting	Common setup and operational issues
Developer Maintenance Guide	Maintenance information
Source Inventory	Repository source inventory
SQL Migration Dependency Map	Migration dependencies
Version Classification	Workflow and version classification
Project Handoff	Project handoff information

Project Status

This is an independent portfolio project demonstrating multi-workflow orchestration, AI-assisted planning, deterministic authorization, adversarial defense, human-in-the-loop decision-making, and auditable automation.

It is not presented as a client deployment or production-certified commercial system.

⸻

Built with n8n, Groq, Supabase and PostgreSQL.
