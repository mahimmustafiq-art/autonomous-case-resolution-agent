# Database Documentation

This is a summary of the database design described by the original project notes. No SQL migrations or database schema are published in this repository; object counts, names, grants, and behavior below are not independently verifiable from this checkout.

The historical notes describe PostgreSQL on Supabase with 22 migration files, 22 tables, 3 views, and 33 functions.

## Tables described in the design notes

The notes name the following areas: customers and channel identities; cases, messages, and tasks; mock orders, products, refunds, and quotes; approval decisions and outbound deliveries; routing configuration and outcomes; resolution memory; security events; usage and traces; regression tests, runs, and results; and system configuration.

## Function areas described

The notes group functions under budget/cost, identity/ingestion, security, planning/tasks, commerce tools, response/delivery, human review, routing, memory, regression, and timestamp helpers. Function names and migration dependencies are retained in [SQL_MIGRATION_DEPENDENCY_MAP.md](SQL_MIGRATION_DEPENDENCY_MAP.md) as historical source notes.

## Configuration described

The design notes refer to a `system_config` store for model, price, budget, authorization, sanitizer, and system-version settings, with routing thresholds in `routing_config`. These names and defaults should be checked against the actual migration sources before reuse.

## Security and operational caveat

This document does not establish that RLS, grants, function privileges, or tenant isolation are configured in a live database. Review the actual SQL and deployment role configuration before treating any control as present. The original test assets and migration files are not included here.
