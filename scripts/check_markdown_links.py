#!/usr/bin/env python3
"""Read-only validator for local Markdown links and heading fragments."""
from __future__ import annotations
import argparse, json, re, sys
from dataclasses import asdict, dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit

INLINE_RE = re.compile(r"!?(?:\[([^\]]*)\])\(\s*(<[^>]+>|[^\s)]+)(?:\s+[^)]*)?\)")
REF_DEF_RE = re.compile(r'^\s{0,3}\[([^\]]+)\]:\s*<?([^\s>]+)>?', re.IGNORECASE)
REF_USE_RE = re.compile(r"!?(?:\[([^\]]*)\])(?:\[([^\]]*)\])?")
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$")
HTML_ID_RE = re.compile(r"""\b(?:id|name)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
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
    output, fence_char, fence_len = [], "", 0
    for line in text.splitlines():
        stripped = line.lstrip()
        char = chr(96) if stripped.startswith(chr(96) * 3) else ("~" if stripped.startswith("~~~") else "")
        if char:
            marker = re.match(re.escape(char) + r"{3,}", stripped).group(0)
            if not fence_char:
                fence_char, fence_len = char, len(marker)
            elif char == fence_char and len(marker) >= fence_len:
                fence_char, fence_len = "", 0
            output.append("")
        elif fence_char:
            output.append("")
        else:
            output.append(line)
    return "\n".join(output)

def _slugify(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text).casefold()
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return re.sub(r"\s+", "-", text.strip())

def _anchors(content: str) -> set[str]:
    anchors, counts = set(), {}
    for line in content.splitlines():
        match = HEADING_RE.match(line)
        if match:
            slug = _slugify(match.group(1))
            count = counts.get(slug, 0)
            counts[slug] = count + 1
            anchors.add(slug if count == 0 else f"{slug}-{count}")
        anchors.update(HTML_ID_RE.findall(line))
    return anchors

def _links(content: str) -> list[tuple[int, str]]:
    lines, definitions, definition_lines = content.splitlines(), {}, set()
    for number, line in enumerate(lines, 1):
        match = REF_DEF_RE.match(line)
        if match:
            definitions[" ".join(match.group(1).split()).casefold()] = match.group(2)
            definition_lines.add(number)
    result = []
    for number, line in enumerate(lines, 1):
        if number in definition_lines:
            continue
        for match in INLINE_RE.finditer(line):
            result.append((number, match.group(2).strip("<>")))
        residual = INLINE_RE.sub("", line)
        for match in REF_USE_RE.finditer(residual):
            label = match.group(2) or match.group(1)
            if label:
                target = definitions.get(" ".join(label.split()).casefold())
                if target:
                    result.append((number, target))
    return result

def _resolve(source: Path, root: Path, target: str):
    parsed = urlsplit(target)
    if parsed.scheme.lower() in SKIP_SCHEMES or target.startswith("//") or parsed.scheme:
        return None, None, parsed
    decoded = unquote(parsed.path)
    candidate = source if not decoded else (root / decoded.lstrip("/") if decoded.startswith("/") else source.parent / decoded)
    try:
        resolved = candidate.resolve(strict=False)
        resolved.relative_to(root.resolve())
    except (OSError, ValueError):
        return None, "path escapes repository root", parsed
    if not resolved.exists():
        return None, "local target does not exist", parsed
    if resolved.is_dir():
        resolved = next((p for p in (resolved / "README.md", resolved / "index.md") if p.is_file()), resolved)
    return resolved, None, parsed

def scan_markdown_file(path: Path, root: Path) -> list[Finding]:
    try:
        content = _strip_code_blocks(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as exc:
        return [Finding(path.relative_to(root).as_posix(), 1, "", f"cannot read file: {exc}")]
    findings, relative, source_anchors = [], path.relative_to(root).as_posix(), _anchors(content)
    for line_number, target in _links(content):
        target_file, error, parsed = _resolve(path, root, target)
        if error:
            findings.append(Finding(relative, line_number, target, error))
            continue
        if target_file is None or not parsed.fragment or target_file.suffix.lower() != ".md":
            continue
        try:
            target_content = content if target_file == path else _strip_code_blocks(target_file.read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as exc:
            findings.append(Finding(relative, line_number, target, f"cannot read fragment target: {exc}"))
            continue
        anchors = source_anchors if target_file == path else _anchors(target_content)
        if unquote(parsed.fragment) not in anchors:
            findings.append(Finding(relative, line_number, target, "heading fragment does not exist"))
    return findings

def audit(root: Path, paths: list[str]):
    root = root.resolve()
    missing = [item for item in REQUIRED_DOCS if not (root / item).is_file()]
    files = set()
    for item in paths:
        candidate = root / item
        if candidate.is_file() and candidate.suffix.lower() == ".md":
            files.add(candidate)
        elif candidate.is_dir():
            files.update(p for p in candidate.rglob("*.md") if p.is_file())
    findings = []
    for path in sorted(files):
        findings.extend(scan_markdown_file(path, root))
    return findings, missing, len(files)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--paths", nargs="+", default=["docs"])
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    findings, missing, scanned = audit(args.root, args.paths)
    print(f"Markdown documentation audit: scanned {scanned} file(s)")
    for item in missing:
        print(f"REQUIRED DOC MISSING: {item}")
    for item in findings:
        print(f"{item.source}:{item.line}: {item.reason}: {item.target}")
    if not findings and not missing:
        print("No missing local Markdown targets or required-document gaps found.")
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps({
            "scanned_markdown_files": scanned,
            "missing_required_documents": missing,
            "findings": [asdict(item) for item in findings],
            "scope_note": "Inline/reference links, local paths, and common GitHub heading fragments; external URL reachability is not checked."
        }, indent=2) + "\n", encoding="utf-8")
    return 1 if args.strict and (findings or missing) else 0

if __name__ == "__main__":
    sys.exit(main())
