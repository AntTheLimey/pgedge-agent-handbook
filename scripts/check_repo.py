#!/usr/bin/env python3
"""Check the plugin manifests and skills before a merge or a release.

Usage: check_repo.py [--root DIR] [--tag vX.Y.Z]

With --tag, also fail unless the tag names the manifests' version.
Exits non-zero and prints one line per problem.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Literal, TypedDict, cast

PLUGIN = "pgedge-postgres"

PLUGIN_MANIFESTS = [
    f"plugins/{PLUGIN}/.claude-plugin/plugin.json",
    f"plugins/{PLUGIN}/.codex-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
]
MARKETPLACES = [
    ".claude-plugin/marketplace.json",
    ".agents/plugins/marketplace.json",
]
SharedField = Literal["name", "version", "description"]
SHARED_FIELDS: list[SharedField] = ["name", "version", "description"]

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)\s*([A-Za-z0-9_+-]*)")

# Skills.sh audits flag a skill that runs or installs software, or that
# follows instructions fetched at run time (Snyk E004).
FENCE_LANGUAGES = {
    "sql",
    "text",
    "ini",
    "yaml",
    "json",
    "python",
    "typescript",
    "go",
}
# Measured without the generated rule index, which grows with the rule
# count and saves the agent a second file read.
SKILL_MD_MAX = 6 * 1024
RULE_INDEX_RE = re.compile(r"<!-- rule-index:.*?<!-- /rule-index -->", re.S)
REFERENCE_MAX = 25 * 1024
LINK_RE = re.compile(r"\]\(([^)#\s]+)(#[^)]*)?\)")
# Only install commands pin a version; a URL anchor is not a pin.
README_PIN = re.compile(
    r"skills add '?[^\s'#]+#(v\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)'?"
)
PROJECT_TABLE = re.compile(r"^\[project\]\s*$(.*?)(?=^\[|\Z)", re.M | re.S)
PYPROJECT_VERSION = re.compile(
    r"""^version\s*=\s*["']([^"']*)["']\s*(?:#.*)?$""", re.M
)
SHELL_FENCES = {
    "bash",
    "sh",
    "shell",
    "zsh",
    "fish",
    "console",
    "terminal",
    "powershell",
    "pwsh",
    "ps1",
    "cmd",
    "bat",
}
BANNED_WORDS = re.compile(
    r"\b(leverag(e|es|ed|ing)|utili[sz](e|es|ed|ing)|ensur(e|es|ed|ing)"
    r"|synergy|best-in-class|paradigm shift|load-bearing)\b",
    re.IGNORECASE,
)
FORBIDDEN = [
    "curl ",
    "wget ",
    "| sh",
    "| bash",
    "npx ",
    "pip install",
    "brew install",
    "go install",
    "apt-get",
    "apt install",
    "yum install",
    "dnf install",
    "install.sh",
    "INSTALL.md",
    "raw.githubusercontent.com",
    "/Users/",
    "/home/",
]


class Manifest(TypedDict, total=False):
    """The plugin.json fields this script reads."""

    name: str
    version: str
    description: str


class Source(TypedDict, total=False):
    """Where a marketplace entry fetches the plugin from."""

    ref: str
    path: str


class MarketplaceEntry(TypedDict, total=False):
    """One plugin listed in a marketplace.json."""

    name: str
    source: Source


class Marketplace(TypedDict, total=False):
    """The marketplace.json fields this script reads."""

    plugins: list[MarketplaceEntry]


def load_json(root: Path, rel: str, problems: list[str]) -> object:
    """Parse root/rel as JSON, or record why not and return None."""
    path = root / rel
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        problems.append(f"{rel}: missing")
    except json.JSONDecodeError as err:
        problems.append(f"{rel}: invalid JSON: {err}")
    return None


def check_manifests(root: Path, tag: str | None, problems: list[str]) -> None:
    """Check the manifests agree and the marketplaces pin their version."""
    manifests: dict[str, Manifest] = {}
    for rel in PLUGIN_MANIFESTS:
        data = load_json(root, rel, problems)
        if data is not None:
            # Shape is trusted, as before: a malformed manifest raises.
            manifests[rel] = cast(Manifest, data)
    if not manifests:
        return
    first_rel, first = next(iter(manifests.items()))
    for rel, data in manifests.items():
        for field in SHARED_FIELDS:
            if data.get(field) != first.get(field):
                problems.append(
                    f"{rel}: {field} {data.get(field)!r} differs from "
                    f"{first_rel} {first.get(field)!r}"
                )
    if first.get("name") != PLUGIN:
        problems.append(f"{first_rel}: name must be {PLUGIN!r}")
    version = first.get("version", "")
    want_ref = f"v{version}"
    for rel in MARKETPLACES:
        loaded = load_json(root, rel, problems)
        if loaded is None:
            continue
        data = cast(Marketplace, loaded)
        entries = [
            p for p in data.get("plugins", []) if p.get("name") == PLUGIN
        ]
        if len(entries) != 1:
            problems.append(f"{rel}: needs exactly one {PLUGIN!r} entry")
            continue
        source = entries[0].get("source", {})
        if source.get("ref") != want_ref:
            problems.append(
                f"{rel}: pins {source.get('ref')!r}, manifests need "
                f"{want_ref!r}"
            )
        if source.get("path", "").lstrip("./") != f"plugins/{PLUGIN}":
            problems.append(f"{rel}: path must be plugins/{PLUGIN}")
    check_version_copies(root, version, problems)
    if tag is not None:
        if tag != want_ref:
            problems.append(f"tag {tag!r} does not match version {want_ref!r}")
        check_changelog(root, version, problems)


def check_version_copies(
    root: Path, version: str, problems: list[str]
) -> None:
    """Check the README install pins and pyproject name the version."""
    readme = root / "README.md"
    if readme.exists():
        for pin in sorted(set(README_PIN.findall(readme.read_text()))):
            want = f"v{version}"
            if pin != want:
                problems.append(
                    f"README.md: pins {pin!r}, manifests need {want!r}"
                )
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        table = PROJECT_TABLE.search(pyproject.read_text())
        found = table and PYPROJECT_VERSION.search(table.group(1))
        if found is None or found.group(1) != version:
            problems.append(f"pyproject.toml: version must be {version!r}")


def check_changelog(root: Path, version: str, problems: list[str]) -> None:
    """Require a CHANGELOG.md heading for the release version."""
    path = root / "CHANGELOG.md"
    if not path.is_file():
        problems.append("CHANGELOG.md: missing")
        return
    heading = re.compile(rf"^## \[{re.escape(version)}\]( .*)?$", re.M)
    found = heading.search(path.read_text())
    if not found:
        problems.append(f"CHANGELOG.md: no '## [{version}]' heading")
    elif "unreleased" in found.group(0).lower():
        problems.append(
            f"CHANGELOG.md: '## [{version}]' is still marked Unreleased"
        )


def frontmatter(text: str) -> dict[str, str] | None:
    """Return the flat key: value frontmatter, or None if absent."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip("'\"")
    return None


# Lenient loaders accept these in an unquoted value; the skills
# installer's strict YAML parser skips the whole skill.
PLAIN_UNSAFE_RE = re.compile(r": |:$| #|^[-?:,\[\]{}#&*!|>%@`]")


def check_plain_values(rel: str, text: str, problems: list[str]) -> None:
    """Flag unquoted frontmatter values that strict YAML rejects."""
    for line in text.splitlines()[1:]:
        if line.strip() == "---":
            return
        match = re.match(r"^([A-Za-z_][\w-]*):[ \t]*(.*)$", line)
        if match:
            value = match.group(2).rstrip()
            if value[:1] not in ("'", '"') and PLAIN_UNSAFE_RE.search(value):
                problems.append(
                    f"{rel}: {match.group(1)} is not valid YAML unquoted, "
                    'wrap it in "double quotes"'
                )


def check_skill_md(
    rel: str, text: str, dir_name: str, problems: list[str]
) -> None:
    """Check a SKILL.md's name and description frontmatter."""
    fields = frontmatter(text)
    if fields is None:
        problems.append(f"{rel}: no YAML frontmatter")
        return
    check_plain_values(rel, text, problems)
    name = fields.get("name", "")
    if name != dir_name:
        problems.append(f"{rel}: name {name!r} must match folder {dir_name!r}")
    if not NAME_RE.match(name) or len(name) > 64:
        problems.append(f"{rel}: name must be lowercase-hyphenated, <= 64")
    description = fields.get("description", "")
    if not description:
        problems.append(f"{rel}: description must be one non-empty line")
    elif len(description) > 1024:
        problems.append(f"{rel}: description over 1024 characters")
    if "version" in fields:
        problems.append(
            f"{rel}: no version in a skill, the plugin manifests carry it"
        )


def check_knowledge_only(rel: str, text: str, problems: list[str]) -> None:
    """Flag shell blocks, unlisted fence languages and forbidden text."""
    in_fence = False
    for number, line in enumerate(text.splitlines(), start=1):
        fence = FENCE_RE.match(line)
        if fence:
            language = fence.group(2).lower()
            if not in_fence and language in SHELL_FENCES:
                problems.append(f"{rel}:{number}: shell code block")
            elif not in_fence and language not in FENCE_LANGUAGES:
                problems.append(
                    f"{rel}:{number}: code block language {language!r} "
                    f"is not one of {sorted(FENCE_LANGUAGES)}"
                )
            in_fence = not in_fence
        elif not in_fence:
            banned = BANNED_WORDS.search(line)
            if banned:
                problems.append(
                    f"{rel}:{number}: banned word {banned.group(0)!r}"
                )
        for needle in FORBIDDEN:
            if needle in line:
                problems.append(f"{rel}:{number}: forbidden {needle!r}")


def check_size_and_links(
    path: Path, rel: str, text: str, problems: list[str]
) -> None:
    """Check a file's size limit and that its relative links resolve."""
    if path.name == "SKILL.md":
        limit, measured = SKILL_MD_MAX, RULE_INDEX_RE.sub("", text)
    else:
        limit, measured = REFERENCE_MAX, text
    size = len(measured.encode())
    if size > limit:
        problems.append(f"{rel}: {size} bytes, over the {limit} limit")
    for match in LINK_RE.finditer(text):
        target = match.group(1)
        if "://" in target or target.startswith("mailto:"):
            continue
        if not (path.parent / target).exists():
            problems.append(f"{rel}: link target {target!r} not found")


RULE_FIELDS: dict[str, set[str] | None] = {
    "title": None,
    "consequence": {"breaks", "degrades", "hygiene"},
    "topology": {"any", "single-node-only", "distributed-caution"},
}


def check_rule_shape(rel: str, text: str, problems: list[str]) -> None:
    """Check a rule's frontmatter values and Avoid/Use examples."""
    fields = frontmatter(text)
    if fields is None:
        problems.append(f"{rel}: no YAML frontmatter")
        return
    check_plain_values(rel, text, problems)
    if set(fields) != set(RULE_FIELDS):
        problems.append(
            f"{rel}: frontmatter must hold exactly {sorted(RULE_FIELDS)}, "
            f"found {sorted(fields)}"
        )
    for name, allowed in RULE_FIELDS.items():
        value = fields.get(name, "")
        if not value or (allowed and value not in allowed):
            problems.append(f"{rel}: {name} {value!r} is not allowed")
    for label in ("**Avoid:**", "**Use:**"):
        if not re.search(rf"^{re.escape(label)} ", text, re.M):
            problems.append(f"{rel}: no {label} example")


def check_rule_reference(rel: str, text: str, problems: list[str]) -> None:
    """Require exactly one link in a rule's trailing Reference block."""
    block = re.search(r"\nReference:(.*)\Z", text, re.S)
    count = len(LINK_RE.findall(block.group(1))) if block else 0
    if count != 1:
        problems.append(
            f"{rel}: Reference needs exactly one link, found {count}. "
            "Put the rest in the skill's SOURCES.md"
        )


def check_skills(root: Path, problems: list[str]) -> None:
    """Check every skill folder and every Markdown file under it."""
    skills_dir = root / "plugins" / PLUGIN / "skills"
    if not skills_dir.is_dir():
        problems.append(f"{skills_dir.relative_to(root)}: missing")
        return
    for entry in sorted(skills_dir.iterdir()):
        if not entry.is_dir():
            continue
        skill_md = entry / "SKILL.md"
        if not skill_md.is_file():
            problems.append(f"{entry.relative_to(root)}: no SKILL.md")
            continue
        check_skill_md(
            str(skill_md.relative_to(root)),
            skill_md.read_text(),
            entry.name,
            problems,
        )
    for md in sorted(skills_dir.rglob("*.md")):
        rel = str(md.relative_to(root))
        text = md.read_text()
        check_knowledge_only(rel, text, problems)
        check_size_and_links(md, rel, text, problems)
        if md.parent.name == "references" and not md.name.startswith("_"):
            check_rule_reference(rel, text, problems)
            check_rule_shape(rel, text, problems)


def run(root: Path, tag: str | None = None) -> list[str]:
    """Return every problem found under root."""
    problems: list[str] = []
    check_manifests(root, tag, problems)
    check_skills(root, problems)
    return problems


def main(argv: list[str] | None = None) -> int:
    """Print each problem and return 1 if there were any."""
    parser = argparse.ArgumentParser(
        description="Check the plugin manifests and skills."
    )
    parser.add_argument(
        "--root", default=Path(__file__).parent.parent, type=Path
    )
    parser.add_argument("--tag")
    args = parser.parse_args(argv)
    problems = run(args.root, args.tag)
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
