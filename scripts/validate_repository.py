#!/usr/bin/env python3
"""Validate documentation links and the published diagram inventory."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote


LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
INLINE_CODE_RE = re.compile(r"(`+).*?\1")
HTML_TAG_RE = re.compile(r"<[^>]+>")


def slugify_heading(value: str) -> str:
    value = INLINE_CODE_RE.sub(lambda match: match.group(0).strip("`"), value)
    value = HTML_TAG_RE.sub("", value).strip().lower()
    value = re.sub(r"[^\w\- ]", "", value)
    return re.sub(r"[ -]+", "-", value)


def heading_anchors(path: Path) -> set[str]:
    anchors: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        match = HEADING_RE.match(line)
        if match:
            anchors.add(slugify_heading(match.group(1)))
    return anchors


def markdown_targets(path: Path) -> list[str]:
    targets = []
    for match in LINK_RE.finditer(path.read_text(encoding="utf-8")):
        target = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
        targets.append(target)
    return targets


def validate_links(root: Path) -> list[str]:
    root = root.resolve()
    errors: list[str] = []
    for markdown in sorted(root.rglob("*.md")):
        if any(part.startswith(".") for part in markdown.relative_to(root).parts):
            continue
        for target in markdown_targets(markdown):
            if target.startswith(("https://", "http://", "mailto:", "tel:")):
                continue
            path_part, _, anchor = target.partition("#")
            local_path = (markdown.parent / unquote(path_part)).resolve() if path_part else markdown.resolve()
            if not local_path.exists():
                errors.append(f"{markdown.relative_to(root)}: missing link target {target}")
            elif anchor and local_path.is_file() and local_path.suffix.lower() == ".md":
                if unquote(anchor) not in heading_anchors(local_path):
                    errors.append(f"{markdown.relative_to(root)}: missing heading #{anchor} in {local_path.relative_to(root)}")
    return errors


def validate_diagrams(root: Path) -> list[str]:
    errors: list[str] = []
    expected: dict[str, set[str]] = {
        "system-architecture": {"mmd", "png", "svg"},
        "workflow-call-graph": {"mmd", "png", "svg"},
    }
    workflow_sources = sorted(path for path in root.glob("workflow-*.mmd") if path.name != "workflow-call-graph.mmd")
    workflow_ids: set[int] = set()
    for source in workflow_sources:
        match = re.match(r"workflow-(\d{2})-.+\.mmd$", source.name)
        if match:
            workflow_ids.add(int(match.group(1)))
            expected[source.stem] = {"mmd", "png", "svg"}
        else:
            errors.append(f"Unexpected workflow diagram source name: {source.name}")
    if workflow_ids != set(range(1, 32)):
        errors.append(f"Expected workflow diagram numbers 01-31; found {sorted(workflow_ids)}")

    for stem, extensions in sorted(expected.items()):
        for extension in extensions:
            if not (root / f"{stem}.{extension}").is_file():
                errors.append(f"Missing diagram asset: {stem}.{extension}")
    for source in sorted(root.glob("*.mmd")):
        content = source.read_text(encoding="utf-8").strip()
        if not content:
            errors.append(f"Empty Mermaid source: {source.name}")
            continue
        if not re.search(r"^(?:flowchart|graph)\s+(?:TD|TB|BT|RL|LR)\b", content, re.MULTILINE):
            errors.append(f"No supported flowchart declaration found in {source.name}")
    return errors


def validate_repository(root: Path) -> list[str]:
    return validate_links(root) + validate_diagrams(root)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="repository root")
    args = parser.parse_args()
    root = args.root.resolve()
    errors = validate_repository(root)
    if errors:
        print("Repository validation failed:")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print(f"Repository validation passed: Markdown links and diagram inventory in {root}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
