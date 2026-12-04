#!/usr/bin/env python3
"""Static test inventory; does not import or execute project tests."""
import ast
import json
from pathlib import Path

ROOTS = ("src", "tests")
files = sorted(
    p for root in ROOTS if Path(root).exists()
    for p in Path(root).rglob("*.py")
    if p.name.startswith("test_") or p.name.endswith("_test.py")
)
rows = []
for path in files:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        imports = sorted({
            (node.module or "").split(".")[0]
            for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
        } | {
            alias.name.split(".")[0]
            for node in ast.walk(tree) if isinstance(node, ast.Import)
            for alias in node.names
        })
        error = None
    except Exception as exc:
        imports, error = [], f"{type(exc).__name__}: {exc}"
    rows.append({"path": str(path), "imports": imports, "parse_error": error})

workflow_refs = {}
for path in sorted(Path(".github/workflows").glob("*.yml")) + sorted(Path(".github/workflows").glob("*.yaml")):
    text = path.read_text(encoding="utf-8")
    matched = [row["path"] for row in rows if Path(row["path"]).name in text or row["path"] in text]
    if matched:
        workflow_refs[str(path)] = matched

metadata = [str(p) for p in (Path("pyproject.toml"), Path("requirements.txt"), Path("requirements-dev.txt"), Path("setup.cfg"), Path("tox.ini")) if p.exists()]
report = {
    "roots_scanned": list(ROOTS),
    "test_file_count": len(rows),
    "parse_errors": [r for r in rows if r["parse_error"]],
    "test_files": rows,
    "workflow_literal_references": workflow_refs,
    "dependency_metadata_files": metadata,
    "limitations": [
        "Static AST scan only: no test modules imported or executed.",
        "Workflow matching is literal filename/path matching and may miss indirect discovery.",
        "Import names are not a complete dependency lock or compatibility assessment."
    ]
}
Path("test-inventory-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
lines = ["# Test inventory audit", "", f"- Test-like Python files: **{len(rows)}**", f"- AST parse errors: **{len(report['parse_errors'])}**", f"- Dependency metadata files found: **{', '.join(metadata) if metadata else 'none of the checked conventional files'}**", "", "## Test files and top-level imports", ""]
for row in rows:
    lines.append(f"- `{row['path']}`: {', '.join(row['imports']) or '(no imports detected)'}")
lines += ["", "## Workflow literal references", ""]
for workflow, matched in workflow_refs.items():
    lines.append(f"- `{workflow}`: {len(matched)} matching test file(s)")
lines += ["", "## Limitations", ""] + [f"- {x}" for x in report["limitations"]]
Path("test-inventory-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"INVENTORY_COMPLETE files={len(rows)} parse_errors={len(report['parse_errors'])}")
