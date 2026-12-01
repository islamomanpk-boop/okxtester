#!/usr/bin/env python3
"""Read-only validator for local Markdown links in the project documentation.

This first version deliberately reports findings without rewriting files. It checks
inline Markdown links and images; reference-style links and fragment targets are
left for a later, separately tested extension.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\(\s*(<[^>]+>|[^\s)]+)")
SKIP_SCHEMES = {"http", "https", "mailto", "tel", "data", "ftp"}
REQUIRED_DOCS = (
    "docs/PROJECT_CONTROL_CENTER_V1.md",
    "docs/PROJECT_RESEARCH_REGISTER_V1.md",
    "docs/RESEARCH_GOVERNANCE_RULES_V1.md",
)


@dataclass(frozen=True)
class Finding:
    source: str
    line: int
    target: str
    reason: str


def _strip_code_blocks(text: str) -> str:
    """Blank fenced code blocks while preserving line numbers."""
    lines = text.splitlines()
    in_fence = False
    fence_char = ""
    fence_len = 0
    output: list[str] = []
    for line in lines:
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            marker = match.group(1)
            if not in_fence:
                in_fence, fence_char, fence_len = True, marker[0], len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            output.append("")
        elif in_fence:
            output.append("")
        else:
            output.append(line)
    return "\n".join(output)


def scan_markdown_file(path: Path, root: Path) -> list[Finding]:
    """Return missing/unsafe local-link findings for one Markdown file."""
    findings: list[Finding] = []
    try:
        content = _strip_code_blocks(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as exc:
        return [Finding(path.relative_to(root).as_posix(), 1, "", f"cannot read file: {exc}")]

    relative_source = path.relative_to(root).as_posix()
    for line_number, line in enumerate(content.splitlines(), start=1):
        for match in LINK_RE.finditer(line):
            raw_target = match.group(1)
            target = raw_target[1:-1] if raw_target.startswith("<") and raw_target.endswith(">") else raw_target
            target = target.strip()
            if not target or target.startswith("#"):
                continue
            parsed = urlsplit(target)
            if parsed.scheme.lower() in SKIP_SCHEMES or target.startswith("//"):
                continue
            if parsed.scheme:
                continue

            decoded_path = unquote(parsed.path)
            if not decoded_path:
                continue
            candidate = (root / decoded_path.lstrip("/")) if decoded_path.startswith("/") else (path.parent / decoded_path)
            try:
                resolved = candidate.resolve(strict=False)
                resolved.relative_to(root.resolve())
            except (OSError, ValueError):
                findings.append(Finding(relative_source, line_number, target, "path escapes repository root"))
                continue
            if not resolved.exists():
                findings.append(Finding(relative_source, line_number, target, "local target does not exist"))
    return findings


def audit(root: Path, paths: list[str]) -> tuple[list[Finding], list[str], int]:
    """Audit required control documents and Markdown links under selected paths."""
    root = root.resolve()
    missing_required = [p for p in REQUIRED_DOCS if not (root / p).is_file()]
    markdown_files: set[Path] = set()
    for item in paths:
        candidate = root / item
        if candidate.is_file() and candidate.suffix.lower() == ".md":
            markdown_files.add(candidate)
        elif candidate.is_dir():
            markdown_files.update(p for p in candidate.rglob("*.md") if p.is_file())

    findings: list[Finding] = []
    for path in sorted(markdown_files):
        findings.extend(scan_markdown_file(path, root))
    return findings, missing_required, len(markdown_files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository root")
    parser.add_argument("--paths", nargs="+", default=["docs"], help="files/directories to scan")
    parser.add_argument("--strict", action="store_true", help="return non-zero when findings exist")
    parser.add_argument("--json", type=Path, help="optional JSON report output path")
    args = parser.parse_args(argv)

    findings, missing_required, scanned = audit(args.root, args.paths)
    print(f"Markdown documentation audit: scanned {scanned} file(s)")
    for path in missing_required:
        print(f"REQUIRED DOC MISSING: {path}")
    for finding in findings:
        print(f"{finding.source}:{finding.line}: {finding.reason}: {finding.target}")
    if not findings and not missing_required:
        print("No missing local Markdown targets or required-document gaps found.")

    if args.json:
        import json
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps({
            "scanned_markdown_files": scanned,
            "missing_required_documents": missing_required,
            "findings": [asdict(item) for item in findings],
            "scope_note": "Inline links only; reference-style links and fragment anchors are not checked.",
        }, indent=2) + "\n", encoding="utf-8")

    return 1 if args.strict and (findings or missing_required) else 0


if __name__ == "__main__":
    sys.exit(main())
