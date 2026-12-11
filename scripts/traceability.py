#!/usr/bin/env python3
"""Requirement → test traceability report (docs/03-testing-strategy.md, section 2).

For every clause referenced by a slice spec in .specify/specs/, find the automated tests that
reference its ID:

- Python: a test function named ``test_<id>_...`` (``RF-09.3`` → ``test_rf_09_3_``).
- TypeScript (Vitest, Playwright): a test file whose content has ``rf_09_3`` or ``RF-09.3``.
- CI check scripts (scripts/check_*.py) that state the clause ID.

Specs with ``Status: Implemented`` are gates: a clause without a test fails the run. Other
specs are reported only. Every clause ID must exist in the catalog (docs/02-requirements.md).
Writes a Markdown report to stdout and, in GitHub Actions, to the job summary.

Usage: python scripts/traceability.py
"""

from __future__ import annotations

import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "docs" / "02-requirements.md"
SPECS = ROOT / ".specify" / "specs"

# Clause IDs as they appear in the first column of a Markdown table: RF-01.1, RB-03, RNF-03.
ROW_ID = re.compile(r"^\|\s*((?:RF-\d{2}\.\d+)|(?:RB-\d{2})|(?:RNF-\d{2}))\s*\|", re.MULTILINE)
STATUS = re.compile(r"^- \*\*Status:\*\*\s*(.+)$", re.MULTILINE)
SKIP_DIRS = {".git", ".venv", "node_modules", "dist", "build", "__pycache__"}


@dataclass
class Spec:
    path: Path
    status: str
    clauses: list[str]

    @property
    def gated(self) -> bool:
        return self.status.lower().startswith("implemented")


@dataclass
class Evidence:
    tests: dict[str, list[str]] = field(default_factory=dict)

    def add(self, clause: str, where: str) -> None:
        self.tests.setdefault(clause, []).append(where)


def snake(clause: str) -> str:
    """RF-09.3 → rf_09_3."""
    return re.sub(r"[-.]", "_", clause).lower()


def catalog_ids() -> set[str]:
    return set(ROW_ID.findall(CATALOG.read_text(encoding="utf-8")))


def read_specs() -> list[Spec]:
    specs = []
    for path in sorted(SPECS.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        # Only the requirement tables count; the acceptance-test table repeats the IDs.
        requirements = text.split("## Acceptance tests")[0]
        status = STATUS.search(text)
        clauses = list(dict.fromkeys(ROW_ID.findall(requirements)))
        specs.append(Spec(path, status.group(1).strip() if status else "Draft", clauses))
    return specs


def test_files() -> list[Path]:
    found = []
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts) or not path.is_file():
            continue
        name = path.name
        is_check_script = path.parent.name == "scripts" and name.startswith("check_")
        if (
            (name.startswith("test_") and name.endswith(".py"))
            or re.search(r"\.(test|spec)\.tsx?$", name)
            or (is_check_script and name.endswith(".py"))
        ):
            found.append(path)
    return found


def collect(clauses: set[str]) -> Evidence:
    evidence = Evidence()
    for path in test_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        rel = path.relative_to(ROOT).as_posix()
        for clause in clauses:
            key = snake(clause)
            if path.suffix == ".py" and path.name.startswith("test_"):
                for name in re.findall(rf"def (test_{key}_\w+)", text):
                    evidence.add(clause, f"{rel}::{name}")
            elif re.search(rf"\b{key}\b|{re.escape(clause)}(?![\d.])", text):
                evidence.add(clause, rel)
    return evidence


def main() -> int:
    known = catalog_ids()
    specs = read_specs()
    wanted = {c for s in specs for c in s.clauses}
    evidence = collect(wanted)
    errors: list[str] = []
    lines = ["# Traceability report", ""]

    for spec in specs:
        rel = spec.path.relative_to(ROOT).as_posix()
        mode = "gate" if spec.gated else "report only"
        lines += [f"## `{rel}` — {spec.status} ({mode})", "", "| Clause | Tests |", "|---|---|"]
        for clause in spec.clauses:
            if clause not in known:
                errors.append(f"{rel}: {clause} is not in the catalog")
            tests = evidence.tests.get(clause, [])
            shown = "<br>".join(f"`{t}`" for t in tests[:5]) + (" …" if len(tests) > 5 else "")
            lines.append(f"| {clause} | {shown or '**missing**'} |")
            if not tests and spec.gated:
                errors.append(f"{rel}: {clause} has no test")
        covered = sum(1 for c in spec.clauses if evidence.tests.get(c))
        lines += ["", f"Covered: {covered}/{len(spec.clauses)}", ""]

    if errors:
        lines += ["## Failures", "", *(f"- {e}" for e in errors), ""]
    report = "\n".join(lines)
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write(report + "\n")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
