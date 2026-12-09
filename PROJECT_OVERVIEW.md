# Project Overview

**Autonomous Case Resolution Agent** is a portfolio project documenting a design for multi-channel customer-support case handling using n8n, Groq, and Supabase/PostgreSQL.

## Design summary

The documentation describes a flow that receives a message, resolves an identity, screens input, asks an LLM to propose tasks, validates and routes the work through deterministic database rules, and escalates selected actions to human review. Its stated scope uses mock commerce data and does not execute payments.

## Principles recorded in the design

- The LLM proposes work; deterministic rules are intended to control permissions and customer-facing facts.
- Missing configuration, unchecked input, database errors, and unknown actions are intended to fail closed or escalate.
- Audit and cost records are part of the proposed architecture.

## What this repository contains

This checkout contains documentation and diagram assets, plus repository checks for those artifacts. It does not contain the n8n exports, SQL migrations, or original application tests. Accordingly, implementation behavior and security controls described in the docs are not independently verified here.

See [Architecture](ARCHITECTURE.md), [Testing and QA](TESTING_AND_QA_REPORT.md), and [Limitations](LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md).
