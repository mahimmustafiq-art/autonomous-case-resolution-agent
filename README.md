Autonomous Case Resolution Agent

AI-Powered Case Management | Multi-Agent Orchestration | Deterministic Authorization | Human-in-the-Loop

An autonomous, multi-workflow AI system built with n8n, Groq, and Supabase/PostgreSQL. It receives customer cases, identifies intent, generates structured task plans, validates permissions, executes supported operations, and escalates sensitive decisions for human approval.

⸻

Overview

Autonomous Case Resolution Agent is a modular AI-powered case management and resolution system designed for e-commerce and service-oriented businesses.

The platform transforms incoming customer messages from multiple channels into structured, traceable case-resolution workflows.

Instead of giving an LLM unrestricted access to business operations, the system separates AI planning from deterministic execution and authorization.

The AI proposes what should happen. Database functions validate what is allowed. Authorized workflows execute supported actions, while sensitive or uncertain decisions are escalated to a human reviewer.

The system focuses on reliability, security, controlled autonomy, cost awareness, and operational transparency.

Project Demo

Explore the complete project walkthrough, including the system architecture, workflow orchestration, AI-powered planning, authorization controls, and case-resolution process.

▶ Watch Autonomous Case Resolution Agent – Project Demo

⸻

Key Features

Feature	Description
Multi-Channel Intake	Webhook, IMAP Email, and Telegram message ingestion
Customer Identity Resolution	Deterministic customer identification and duplicate prevention
AI-Powered Planning	Structured task planning through Groq LLM
Task Execution Engine	Dependency-aware task execution and workflow orchestration
Order Status Handling	Tenant-scoped order status lookup
Refund Management	Controlled refund request creation with approval safeguards
Quote Management	Product-based quote generation and human review
Adversarial Defense	Multi-layer input sanitization and suspicious instruction detection
Deterministic Authorization	Database-enforced permission validation
Response Guard	Output validation and delivery safeguards
Human-in-the-Loop	Named reviewer approval and rejection
Cost Management	Per-customer and global LLM usage budgets
Audit & Observability	Redacted execution traces and security event recording
Self-Improving Routing	Outcome-based routing analysis and bounded threshold proposals
Resolution Memory	Human-approved advisory resolution memory
Nightly Regression	Scheduled deterministic regression checks

System Architecture

The platform separates message ingestion, identity resolution, sanitization, AI planning, authorization, execution, response evaluation, and human review.

Architecture Resources

* System Architecture – PNG
* System Architecture – SVG
* System Architecture – Mermaid Source
* Workflow Call Graph – PNG
* Workflow Call Graph – SVG
* Workflow Call Graph – Mermaid Source

How the System Works

1. Message Ingestion: Receives incoming customer messages through supported communication channels.
2. Identity Resolution: Identifies the customer and resolves the associated case.
3. Input Sanitization: Evaluates incoming messages for suspicious or potentially malicious instructions.
4. AI Task Planning: The Supervisor generates a structured task plan using the configured LLM.
5. Deterministic Validation: Database functions validate task intents, permissions, dependencies, and risk.
6. Task Execution: The execution engine dispatches validated tasks to specialized handlers.
7. Response Composition: Builds a response using validated operational results.
8. Response Evaluation: Applies deterministic output checks and delivery safeguards.
9. Human Review: Escalates designated refund and quote decisions for named human approval.
10. Outcome Recording: Records routing outcomes and generates bounded improvement proposals.

The LLM does not independently authorize or execute unrestricted business operations.

Technology Stack

Technology	Role
n8n	Workflow orchestration and automation
Groq API	LLM inference and structured task planning
Supabase	Managed PostgreSQL infrastructure
PostgreSQL	Database, business logic, authorization and execution
PL/pgSQL	Deterministic validation and operational functions
Telegram Bot API	Telegram messaging integration
IMAP / SMTP	Email ingestion and delivery
Mermaid	Architecture and workflow visualization

Workflow Architecture

The system is organized into specialized workflows with clearly separated responsibilities.

Workflow	Responsibility
Ingress Workflows	Receive webhook, email and Telegram messages
Identity Workflow	Resolve customer identity
Sanitization Workflow	Evaluate incoming messages
Supervisor Workflow	Generate structured task plans
LLM Gateway	Manage model calls, budgets and usage
Execution Workflows	Execute supported tasks
Authorization Workflow	Validate operational permissions
Specialist Handlers	Handle orders, refunds, quotes and escalation
Response Workflows	Compose, evaluate and deliver responses
Review Workflows	Process human approval decisions
Routing Workflows	Record outcomes and propose improvements
Memory Workflow	Manage approved advisory resolution memory
Regression Workflow	Run scheduled validation
Trace Workflow	Record redacted execution traces

Workflow Diagrams

The repository includes individual workflow diagrams in PNG, SVG, and Mermaid formats.

Ingress & Processing

* 01 – WF Ingress Webhook
* 02 – WF Ingress IMAP
* 03 – WF Ingress Telegram
* 04 – SW Process Inbound
* 05 – SW Handle Message
* 06 – SW Ingest Core
* 07 – SW Identity
* 08 – SW Sanitize
* 09 – SW Process Case

Planning & Execution

* 10 – SW Supervisor Plan
* 11 – SW Groq Call
* 12 – SW Execute Case
* 13 – SW Run Task
* 14 – SW Handle Order Status
* 15 – SW Handle Refund
* 16 – SW Handle Quote
* 17 – SW Handle Escalate
* 18 – SW Tool Orders
* 19 – SW Authorization

Response & Human Review

* 20 – SW Compose Response
* 21 – SW Evaluate Response
* 22 – SW Send Reply
* 23 – SW Review Decision
* 24 – SW Send Decision Notice
* 25 – WF Review Webhook

View Complete Workflow Call Graph

Webhook Integration

The project provides two primary webhook entry points:

* WF_Ingress_Webhook
* WF_Review_Webhook

Both require Header Authentication credentials configured in n8n.

Inbound Webhook Example

The following example demonstrates how to submit a customer message to the inbound webhook.

Replace the environment placeholders with your actual configuration.

curl -X POST "$N8N_BASE_URL/webhook/ingest-webhook" \
  -H "$WEBHOOK_AUTH_HEADER_NAME: $WEBHOOK_AUTH_HEADER_VALUE" \
  -H "Content-Type: application/json" \
  -d @examples/webhook-ingest-request.json

The request body must follow the structure defined by the Normalize node in WF_Ingress_Webhook.

Test Mode

Setting is_test: true makes the pipeline use test budgets and records a dry-run delivery instead of sending a real message.

Use test data only.

Note: The command expects examples/webhook-ingest-request.json to exist in the repository. Add that sample payload file before using the command.

Database Architecture

The system uses Supabase/PostgreSQL as its central operational data layer.

Database responsibilities include:

* Customer and identity management
* Message and case storage
* Task planning and execution state
* Authorization and business-rule enforcement
* Order and refund request handling
* Quote management
* Routing outcome recording
* Audit and trace storage
* Human approval decisions
* Resolution memory

Database Documentation: DATABASE_DOCUMENTATION.md

Security & Privacy

Security is implemented as a layered control system.

* Deterministic authorization instead of trusting LLM-generated decisions.
* Tenant-scoped data access.
* Rule-based input sanitization.
* Flagged messages bypass the normal LLM planning path.
* SQL-enforced business rules.
* Tool argument validation.
* Deterministic response evaluation.
* Delivery hard gates.
* Header-authenticated webhook endpoints.
* Redacted execution traces.
* Hash-based security event recording.
* Human approval for designated consequential actions.

Privacy Consideration: The system handles customer identity and message information. A complete production-grade data retention, deletion, and consent-management process requires additional implementation.

See SECURITY_AND_PRIVACY.md.

Testing & Quality Assurance

The repository includes SQL validation scripts, workflow test harnesses, diagnostic assets, and regression checks.

The existing QA report records the following historical developer-confirmed results:

Validation Area	Recorded Status
Project Completion	PASS
Overall QA	PASS
Overall Testing	PASS
Database Validation	PASS
SQL Validation	PASS
Workflow Validation	PASS
Agent Planning	PASS
Adversarial Defense	PASS
Self-Improving Routing	PASS
Integration Validation	PASS
Error Handling	PASS
Final Project Acceptance	PASS

These are historical results recorded in the project QA documentation. They have not been independently re-executed for this README update.

View Testing & QA Report

Installation & Setup

Prerequisites

* n8n
* Supabase project
* PostgreSQL database
* Groq API key
* Telegram Bot credentials (optional)
* IMAP and SMTP credentials (optional)

Setup Overview

1. Create and configure a Supabase project.
2. Apply database migrations in the documented order.
3. Configure n8n credentials.
4. Import workflows in dependency order.
5. Relink Execute Workflow references.
6. Configure LLM and messaging integrations.
7. Configure authorization policies and system budgets.
8. Run available validation and smoke tests using test mode.

Setup Documentation

* Setup Guide
* Deployment Guide
* Troubleshooting
* Developer Maintenance Guide
* Project Handoff

Imported workflows and environment-specific settings must be reviewed before activation.

Project Limitations

* Commerce orders, products and customer information use mock/test data.
* The system does not execute real payments.
* Refund requests require the configured approval process.
* Human approval does not independently issue a payment.
* Routing optimization generates proposals rather than automatically changing production thresholds.
* English-oriented sanitizer patterns and regex-based extraction have limitations.
* Production data retention and deletion controls require additional implementation.
* External integrations require valid credentials and configuration.

See LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md.

Complete Documentation

All documentation below links directly to files in the repository root.

Documentation	Description
Project Overview	Scope and functionality
Architecture	System architecture
System Design	Technical system design
Agent Planning	AI planning and execution
Adversarial Defense	Input security and defense
Database Documentation	Database structure and functions
Security & Privacy	Security and privacy controls
Self-Improving Routing	Routing feedback and optimization
Setup Guide	Installation and configuration
Deployment Guide	Deployment instructions
Testing & QA Report	Historical test results
Troubleshooting	Common issues
Developer Maintenance Guide	Maintenance information
Limitations & Future Improvements	Known limitations and future work
Project Handoff	Project handoff details
Source Inventory	Source file inventory
SQL Migration Dependency Map	Database migration dependencies
Version Classification	Workflow and version classification

Project Status

Autonomous Case Resolution Agent is an independent engineering portfolio project demonstrating:

* AI-assisted multi-workflow orchestration
* Structured task planning
* Deterministic authorization
* Adversarial input defense
* Controlled task execution
* Human-in-the-loop decision-making
* Cost-aware LLM integration
* Auditable automation
* Outcome-based routing improvement

This is an independent portfolio project, not a claimed client deployment or production-certified commercial system.

⸻

Built with n8n, Groq, Supabase and PostgreSQL.

Author: Khalid Mostafiq Mahim

GitHub Profile
