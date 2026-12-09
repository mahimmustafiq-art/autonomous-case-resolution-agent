# Setup and Reproduction Guide

## Scope

This repository contains project documentation and diagrams plus a small documentation validator. It does not contain the original n8n workflow exports, SQL migrations, SQL/workflow test assets, example requests, or application code. **The described customer-support system cannot be deployed or reproduced from this checkout.**

The instructions in earlier project notes referred to files from a separate source bundle. They are not actionable setup steps here and should not be used to configure a production service.

## Validate this repository

Requirements: Python 3.10 or newer. The validator uses only the Python standard library.

From the repository root:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/validate_repository.py
```

The validator checks local Markdown file/heading links, expected diagram files, workflow diagram numbering, and basic Mermaid flowchart declarations. The CI workflow additionally parses Mermaid sources with a pinned Mermaid CLI. These checks do not validate the described n8n, SQL, Supabase, or provider integrations.

## If the original implementation sources become available

Treat them as a separate release input. Verify provenance and sanitization; review credential references and SQL permissions; apply migrations only to a disposable database first; import workflows into a test n8n instance; relink sub-workflows and credentials; then run the source project's tests. No source files or credentials are provided by this repository.
