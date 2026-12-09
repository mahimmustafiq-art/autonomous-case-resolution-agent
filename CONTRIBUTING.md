# Contributing and Local Checks

This repository publishes documentation and diagram assets. Contributions should keep those artifacts aligned and should not present unbundled implementation behavior as verified.

## Requirements

- Python 3.10 or newer for local repository checks; no Python packages are required.
- Node.js/npm only if you want to run the Mermaid CLI check locally. CI uses a pinned Mermaid CLI version.

## Before opening a change

From the repository root, run:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/validate_repository.py
```

The Python validator checks relative Markdown links (including Markdown heading anchors), diagram file inventory, workflow diagram numbering, and a basic flowchart declaration in each Mermaid source. It is not a complete Mermaid parser; GitHub Actions runs Mermaid CLI against every `.mmd` file.

To parse Mermaid sources locally after installing Node.js/npm, run:

```sh
npx --yes --package @mermaid-js/mermaid-cli@11.4.2 mmdc --version
for file in *.mmd; do npx --yes --package @mermaid-js/mermaid-cli@11.4.2 mmdc -i "$file" -o /tmp/"${file%.mmd}".svg; done
```

The output is written under `/tmp`, not into the repository. Do not update rendered PNG/SVG assets as part of a documentation-only change unless the source diagram intentionally changed and the updated render is reviewed.

## Scope and evidence

Do not add credentials, live customer data, or fabricated workflow/SQL artifacts. Keep historical test results labeled as historical unless they are rerun against the corresponding source bundle, and report repository-documentation checks separately from application tests.
