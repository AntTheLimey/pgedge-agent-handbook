#!/usr/bin/env python3
"""Generate each skill's references/_sections.md from its rules.

Usage: gen_sections.py [--root DIR] [--check]

Categories and their order come from the SKILL.md table that has a
Prefix column. Each rule's line comes from its frontmatter. With
--check, write nothing and exit 1 if any file differs.
"""

import argparse
import re
import sys
from pathlib import Path

SKILLS = Path("plugins") / "pgedge-postgres" / "skills"
ROW_RE = re.compile(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|.*`([a-z]+-)`\s*\|\s*$")


def categories(skill_md: Path) -> list[tuple[str, str]]:
    """Return (name, prefix) rows from the SKILL.md Prefix table."""
    rows: list[tuple[str, str]] = []
    for line in skill_md.read_text().splitlines():
        match = ROW_RE.match(line)
        if match:
            rows.append((match.group(2), match.group(3)))
    return rows


def field(text: str, name: str) -> str:
    """Return a top-level frontmatter value, or "" if absent."""
    match = re.search(rf"^{name}:\s*(.*)$", text, re.M)
    return match.group(1).strip() if match else ""


def render(skill_dir: Path) -> str:
    """Build the _sections.md text for one skill."""
    lines = [
        "# Rule Index",
        "",
        "Each rule: file, consequence if ignored, topology, title.",
        "",
        "- `breaks`: errors, wrong or lost data, a security gap, or a",
        "  stalled cluster.",
        "- `degrades`: works, but slower, larger or holding locks longer.",
        "- `hygiene`: harder to maintain, diagnose or audit.",
    ]
    rules = sorted((skill_dir / "references").glob("[a-z]*.md"))
    placed: set[str] = set()
    for name, prefix in categories(skill_dir / "SKILL.md"):
        lines += ["", f"## {name} (`{prefix}`)", ""]
        for rule in rules:
            if rule.name.startswith(prefix):
                text = rule.read_text()
                lines.append(
                    f"- [{rule.stem}]({rule.name}): "
                    f"{field(text, 'consequence')}, "
                    f"{field(text, 'topology')}. {field(text, 'title')}"
                )
                placed.add(rule.name)
    unplaced = [r.name for r in rules if r.name not in placed]
    if unplaced:
        raise SystemExit(f"{skill_dir.name}: no category for {unplaced}")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Write stale indexes, or with --check report them and return 1."""
    parser = argparse.ArgumentParser(description="Generate _sections.md.")
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parent.parent
    )
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    stale: list[str] = []
    for skill_dir in sorted((args.root / SKILLS).iterdir()):
        if not (skill_dir / "SKILL.md").is_file():
            continue
        target = skill_dir / "references" / "_sections.md"
        content = render(skill_dir)
        current = target.read_text() if target.is_file() else ""
        if current != content:
            stale.append(str(target.relative_to(args.root)))
            if not args.check:
                target.write_text(content)
    if args.check and stale:
        for path in stale:
            print(f"{path}: stale, run scripts/gen_sections.py")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
