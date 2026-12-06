# Security and Privacy

## Data handling
- Message bodies, identity values, reply text and reviewer names are not written to traces. Security events store rule id plus content hash.
- Tenant isolation: orders are queried by `(order_id, customer_id)`; refunds use a composite foreign key to the owning customer; cross-tenant lookups return the same answer as "not found".
- Row Level Security is enabled on all application tables with no policies, and privileges are revoked from `anon` and `authenticated`; n8n connects with a privileged database role through its credential.
- Functions are revoked from `public`, `anon`, `authenticated`.
- Memory entries must be PII-free before they can be proposed.

## Secrets
No secrets are stored in this repository. Credentials live in n8n. The two webhooks require header authentication. [`.env.example`](../../.env.example) lists placeholders.

## Public repository sanitization
Workflow exports in `workflows/` were produced from the originals with these changes: credential ids, workflow ids, webhook ids, instance id, version id removed or replaced with `REPLACE_*`; pinned test data emptied; workflows set inactive; sender e-mail replaced by `sender@example.com`; a hard-coded test case id replaced. Node logic, SQL and code are unchanged. A re-scan for the removed values found none.

Kept deliberately: webhook paths (`ingest-webhook`, `review-decision`), the public Groq API URL, credential *names* (not ids), `example.com` test addresses.

## Before you publish a fork
1. Never commit n8n credential exports or `.env`.
2. Rotate any key that was ever pasted into a chat or workflow.
3. Change webhook paths and header secrets.
4. Review `SECURITY.md`.

## Privacy considerations for real use
The system stores message text and customer identities. A retention policy, deletion process and consent handling are not implemented. Do not process real personal data without them.
