# Project Handoff

## What you receive
31 canonical workflows, 25 test/diagnostic workflows, 5 archived iterations, 22 migrations, 18 SQL tests/fixtures, diagrams, documentation.

## Orientation
1. Read [ARCHITECTURE](../architecture/ARCHITECTURE.md), then follow a message through `SW_Process_Inbound`.
2. All behavior rules are in SQL functions; workflows orchestrate and shape results.
3. Open workflow pages in `docs/workflows/` for inputs/outputs.

## Migration order and supersession
001, 001a, 001c, 001d, 002 to 012, 013 (replaces fn_ingest_message from 001d), 014 to 016, 017 (replaces fn_create_plan from 005), 018, 019. `001b` and test files are optional. Do not re-run 001d or 005 after 013/017.

## Workflow versions
Canonical `SW_Run_Task` is the file without a suffix (routing gate and outcome recording). `v2` to `v5` document earlier iterations. Two ids for `SW_Groq_Call` appeared in the source exports (likely a re-import); confirm the current one in your n8n.

## Known open items
See [limitations](LIMITATIONS_AND_FUTURE_IMPROVEMENTS.md).

## Historical test status
Developer-confirmed PASS across all areas; see [TESTING_AND_QA_REPORT](../testing/TESTING_AND_QA_REPORT.md).
