Autonomous Case Resolution Agent

Planning, Authorization, Adversarial Defense & Self-Improving Routing

A modular, multi-workflow AI system built with n8n, Groq, and Supabase/PostgreSQL that receives customer cases, plans tasks, validates permissions, executes supported actions, and escalates decisions requiring human approval.

⸻

Overview

Autonomous Case Resolution Agent is an AI-powered multi-workflow automation platform designed to streamline customer case management for e-commerce and service-oriented businesses.

The system processes incoming customer messages, identifies customers, creates or updates cases, generates structured task plans, validates authorization, executes supported operations, and delivers guarded responses.

Instead of giving an LLM unrestricted control over business operations, the platform combines AI-powered planning with deterministic database functions, authorization checks, validation gates, and human-in-the-loop approval.

The primary objective is to make customer case resolution more structured, secure, auditable, and efficient while maintaining control over consequential business decisions.

Project Demo

Watch the project walkthrough to explore the system architecture, multi-workflow orchestration, AI-powered planning, authorization controls, and case resolution process.

▶ Watch Autonomous Case Resolution Agent Demo on YouTube

⸻

Key Features

* Multi-Channel Intake: Receives customer messages through Webhook, Email (IMAP), and Telegram.
* Customer Identity Resolution: Identifies customers and prevents duplicate message ingestion.
* AI-Powered Task Planning: Uses Groq-powered LLM inference to generate structured task plans.
* Task Execution Engine: Executes supported tasks in dependency order.
* Order Status Handling: Processes supported order-status requests.
* Refund & Quote Management: Creates pending requests for decisions requiring approval.
* Authorization Controls: Validates permissions before consequential operations.
* Adversarial Input Defense: Detects suspicious or potentially malicious instructions.
* Response Guard: Evaluates generated responses before delivery.
* Human-in-the-Loop: Supports reviewer approval and rejection.
* Audit & Observability: Records execution traces, usage information, security events, and approval decisions.
* Self-Improving Routing: Analyzes recorded outcomes and proposes routing-threshold improvements.
* Regression Monitoring: Supports scheduled regression checks.

System Architecture

The architecture separates message intake, customer identity resolution, input defense, planning, execution, response validation, and human approval.

Additional architecture resources:

* Architecture Diagram (Mermaid)
* Architecture Diagram (SVG)
* Workflow Call Graph
* Architecture Documentation

How It Works

1. Message Intake: Receives incoming customer messages through supported channels.
2. Identity Resolution: Identifies the customer and associates the message with the appropriate case.
3. Input Sanitization: Checks incoming content for suspicious or potentially malicious instructions.
4. AI Planning: Generates a structured task plan using the configured LLM.
5. Plan Validation: Validates proposed tasks against database rules and authorization policies.
6. Task Execution: Executes supported operations in dependency order.
7. Response Composition: Generates a response using validated operational results.
8. Response Evaluation: Applies response validation and delivery safeguards.
9. Human Review: Escalates designated decisions for reviewer approval.
10. Outcome Recording: Records execution outcomes and generates routing improvement proposals.

Unsupported, unauthorized, suspicious, or uncertain operations are escalated rather than blindly executed.

Technology Stack

Technology	Purpose
n8n	Workflow orchestration and automation
Groq	LLM inference and AI-powered planning
Supabase	Managed PostgreSQL infrastructure
PostgreSQL	Database, authorization and business logic
SQL Functions	Deterministic validation and execution
Telegram	Messaging integration
IMAP / SMTP	Email intake and delivery
Mermaid	Architecture and workflow diagrams

Workflow Architecture

The platform uses modular workflows with separate responsibilities.

Workflow Group	Responsibility
Ingress	Webhook, Email and Telegram intake
Core Processing	Identity resolution, ingestion and sanitization
Planning	AI planning and LLM gateway
Execution	Task management and specialist handlers
Authorization	Permission and business-rule validation
Response	Composition, evaluation and delivery
Human Review	Approval decisions and notifications
Routing Feedback	Outcome recording and improvement proposals
Operations	Tracing, monitoring and regression checks

Individual workflow diagrams are maintained separately in the repository.

Webhook Examples

The project provides two webhook entry points:

* WF_Ingress_Webhook
* WF_Review_Webhook

Both webhooks require Header Authentication credentials configured in n8n.

Inbound Webhook Request

The following example demonstrates how to submit an inbound request.

Replace the placeholder values with your configured environment values.

curl -X POST "$N8N_BASE_URL/webhook/ingest-webhook" \
  -H "$WEBHOOK_AUTH_HEADER_NAME: $WEBHOOK_AUTH_HEADER_VALUE" \
  -H "Content-Type: application/json" \
  -d @examples/webhook-ingest-request.json

The request body should follow the structure defined by the Normalize node in WF_Ingress_Webhook.

Test Mode

Setting is_test: true makes the pipeline use test budgets and records a dry-run delivery instead of sending a real message.

Use test data only.

Installation & Setup

Prerequisites

* n8n with compatible workflow node versions
* Supabase project with PostgreSQL
* Groq API key
* Telegram bot credentials (if using Telegram integration)
* SMTP credentials (if using email delivery)
* IMAP credentials (if using email intake)

Setup Process

1. Create and configure a Supabase project.
2. Apply the database migrations in the documented order.
3. Configure the required credentials in n8n.
4. Import the workflows in dependency order.
5. Configure Execute Workflow references.
6. Set up authorization policies and system budgets.
7. Configure LLM and messaging integrations.
8. Run the available validation and smoke tests using test mode.

Refer to the repository documentation for detailed configuration instructions:

* Setup Guide
* Deployment Guide
* Project Overview
* Project Handoff

Important: Exported workflows should be reviewed and configured before activation. Do not assume that imported workflows are production-ready without verifying credentials, references, and environment settings.

Security & Privacy

Security is a central design consideration.

* LLM-generated plans do not independently grant operational permissions.
* Database functions enforce authorization and business rules.
* Incoming messages pass through sanitization checks.
* Unauthorized or unsupported operations are blocked or escalated.
* Cross-customer data access is restricted through database-level controls.
* Sensitive message content is excluded from trace records.
* Credentials and secret values should be maintained outside exported public workflow files.
* Designated consequential decisions require human approval.

Privacy Consideration: The system handles customer messages and identity information. A complete production-grade data retention, deletion, and consent-management process is not implemented. Do not use real customer personal data without implementing the required privacy controls.

See Security & Privacy for additional information.

Testing & Quality Assurance

The project includes database validation scripts, workflow test harnesses, connectivity diagnostics, and regression checks.

The repository’s QA report records historical developer-confirmed validation results across areas including:

* Database validation
* SQL validation
* Workflow validation
* Agent planning
* Adversarial defense
* Self-improving routing
* Integration validation
* Error handling
* Project acceptance

These results represent previously recorded project testing. They have not been independently re-executed as part of this README update.

For detailed test coverage and recorded results, see:

Testing & QA Report

Project Limitations

* Commerce orders and product information use mock data.
* The system does not independently execute actual payments.
* Refund requests remain subject to the configured approval process.
* Approval of a refund request does not itself issue a payment.
* Self-improving routing generates proposals rather than automatically changing production thresholds.
* Production-grade customer data retention and deletion processes require additional implementation.
* External integrations require valid credentials and environment-specific configuration.

Documentation

The following documents provide additional technical information:

Document	Description
Project Overview	Project scope and functionality
Architecture	System architecture and data flow
Security & Privacy	Security controls and privacy considerations
Testing & QA Report	Historical validation and test coverage
Setup Guide	Installation and configuration
Deployment Guide	Deployment instructions
Project Handoff	Project handoff information

Project Status

Autonomous Case Resolution Agent is an independent portfolio project demonstrating:

* Multi-workflow automation
* AI-assisted planning and orchestration
* Deterministic authorization
* Adversarial input defense
* Human-in-the-loop decision-making
* Database-driven execution
* Auditable automation
* Outcome-based routing improvement proposals

This project is presented as an independent engineering and portfolio project, not as a client deployment or production-certified commercial system.

⸻

Built with n8n, Groq, Supabase and PostgreSQL.
