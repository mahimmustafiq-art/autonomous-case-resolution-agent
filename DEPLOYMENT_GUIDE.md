# Deployment Notes

This repository is not deployable. It contains diagrams and documentation, but not the n8n workflow exports, SQL migrations, application code, or original test assets required to run the described system.

The following operational considerations are preserved from the design notes, not verified deployment instructions:

1. Separate development, test, and live environments.
2. Keep ingress disabled until workflow references, credentials, and database access have been reviewed.
3. Use HTTPS, webhook authentication, rate limiting, and monitoring at the service boundary.
4. Use least-privilege database roles and never expose privileged credentials to clients.
5. Treat model cost configuration as estimates and verify provider pricing before use.
6. Exercise delivery and human-review flows with test accounts before any live traffic.
7. Define retention, deletion, and consent controls before processing personal data.

Before deployment, obtain and audit the implementation bundle, reproduce its tests in isolated services, and confirm its versions and configuration. This document does not assert that these controls currently exist in any running deployment.
