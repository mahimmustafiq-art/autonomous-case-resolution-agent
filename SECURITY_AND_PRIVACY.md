# Security and Privacy

## Scope of these notes

This repository publishes design documentation and diagrams, not workflow exports, SQL migrations, credentials, or deployment configuration. Security controls below are claims preserved from the project design notes; they have not been verified against implementation files or a live service in this checkout.

## Controls described by the design

- Message content and identity values are intended to be excluded from traces; security events are described as storing a rule identifier and content hash.
- Tenant-scoped order access, refund ownership constraints, restricted database roles, row-level security, and restricted function grants are described in the notes.
- The design describes authenticated webhooks, n8n-managed credentials, deterministic authorization, guarded delivery, and PII checks for resolution memory.

These statements do not establish the configuration of any deployed system. Review the actual workflow exports, SQL grants/policies, n8n credential settings, reverse proxy, and provider accounts before relying on them.

## Secrets

No credential files are part of the tracked source set inspected for this release. This statement is limited to the current repository contents; it is not a claim about all prior revisions, external source bundles, or deployed services. Credentials and endpoint settings cannot be audited here because the implementation exports are absent. Never commit credentials, `.env` files, or credential exports. If publishing the implementation, review the full Git history and rotate any credentials confirmed to have been exposed.

## Privacy limitations described

The project notes identify message and customer-identity storage, with retention, deletion, and consent handling not implemented in the described design. Do not treat this documentation repository as evidence that personal data processing is ready for production.

## Before publishing an implementation bundle

Inspect the complete source and history for secrets, scrub credentials and instance-specific identifiers, rotate any exposed credentials, and record exactly which artifacts were reviewed. Changing webhook paths is not a substitute for authentication, rate limiting, and operational monitoring.
