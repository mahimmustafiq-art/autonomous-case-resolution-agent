# Repository Inventory

## Current checkout

This inventory describes the files in this repository, not the separate implementation bundle discussed in some historical project notes.

| Category | Contents |
|---|---|
| Documentation | Root-level Markdown guides, design notes, historical records, and this README. |
| Architecture diagrams | `system-architecture.mmd`, `.png`, and `.svg`. |
| Workflow diagrams | `workflow-01` through `workflow-31`, each with `.mmd`, `.png`, and `.svg`. |
| Workflow call graph | `workflow-call-graph.mmd`, `.png`, and `.svg`. |
| Repository validation | `scripts/validate_repository.py`, standard-library unit tests in `tests/`, and GitHub Actions workflow in `.github/workflows/`. |

The validator checks workflow numbering and expected diagram formats so changes to the diagram inventory do not silently drift. Run it with `python3 scripts/validate_repository.py`.

## Not included

There are no n8n workflow JSON exports, SQL migration files, original SQL/workflow tests, example request payloads, Python/JavaScript application, credentials, or deployment manifests in this checkout. The historical source-file tables in older project notes refer to source assets that are not published here and are not a current inventory.
