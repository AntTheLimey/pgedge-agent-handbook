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
SHARED_FIELDS = ["name", "version", "description"]

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)\s*([A-Za-z0-9_+-]*)")

# Skills.sh audits flag a skill that runs or installs software, or that
# follows instructions fetched at run time (Snyk E004).
FENCE_LANGUAGES = {
    "sql", "text", "ini", "yaml", "json", "python", "typescript", "go",
}
SKILL_MD_MAX = 6 * 1024
REFERENCE_MAX = 25 * 1024
LINK_RE = re.compile(r"\]\(([^)#\s]+)(#[^)]*)?\)")
SHELL_FENCES = {
    "bash", "sh", "shell", "zsh", "fish", "console", "terminal",
    "powershell", "pwsh", "ps1", "cmd", "bat",
}
BANNED_WORDS = re.compile(
    r"\b(leverag(e|es|ed|ing)|utili[sz](e|es|ed|ing)|ensur(e|es|ed|ing)"
    r"|synergy|best-in-class|paradigm shift|load-bearing)\b",
    re.IGNORECASE,
)
FORBIDDEN = [
    "curl ", "wget ", "| sh", "| bash", "npx ", "pip install",
    "brew install", "go install", "apt-get", "apt install", "yum install",
    "dnf install", "install.sh", "INSTALL.md", "raw.githubusercontent.com",
    "/Users/", "/home/",
]


def load_json(root, rel, problems):
    path = root / rel
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        problems.append(f"{rel}: missing")
    except json.JSONDecodeError as err:
        problems.append(f"{rel}: invalid JSON: {err}")
    return None


def check_manifests(root, tag, problems):
    manifests = {}
    for rel in PLUGIN_MANIFESTS:
        data = load_json(root, rel, problems)
        if data is not None:
            manifests[rel] = data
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
        data = load_json(root, rel, problems)
        if data is None:
            continue
        entries = [p for p in data.get("plugins", [])
                   if p.get("name") == PLUGIN]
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
    if tag is not None:
        if tag != want_ref:
            problems.append(
                f"tag {tag!r} does not match version {want_ref!r}"
            )
        check_changelog(root, version, problems)


def check_changelog(root, version, problems):
    path = root / "CHANGELOG.md"
    if not path.is_file():
        problems.append("CHANGELOG.md: missing")
        return
    heading = re.compile(rf"^## \[{re.escape(version)}\]( |$)", re.M)
    if not heading.search(path.read_text()):
        problems.append(f"CHANGELOG.md: no '## [{version}]' heading")


def frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip("'\"")
    return None


def check_skill_md(rel, text, dir_name, problems):
    fields = frontmatter(text)
    if fields is None:
        problems.append(f"{rel}: no YAML frontmatter")
        return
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


def check_knowledge_only(rel, text, problems):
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


def check_size_and_links(path, rel, text, problems):
    limit = SKILL_MD_MAX if path.name == "SKILL.md" else REFERENCE_MAX
    size = len(text.encode())
    if size > limit:
        problems.append(f"{rel}: {size} bytes, over the {limit} limit")
    for match in LINK_RE.finditer(text):
        target = match.group(1)
        if "://" in target or target.startswith("mailto:"):
            continue
        if not (path.parent / target).exists():
            problems.append(f"{rel}: link target {target!r} not found")


RULE_FIELDS = {
    "title": None,
    "consequence": {"breaks", "degrades", "hygiene"},
    "topology": {"any", "single-node-only", "distributed-caution"},
}


def check_rule_shape(rel, text, problems):
    fields = frontmatter(text)
    if fields is None:
        problems.append(f"{rel}: no YAML frontmatter")
        return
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


def check_rule_reference(rel, text, problems):
    block = re.search(r"\nReference:(.*)\Z", text, re.S)
    count = len(LINK_RE.findall(block.group(1))) if block else 0
    if count != 1:
        problems.append(
            f"{rel}: Reference needs exactly one link, found {count}. "
            "Put the rest in the skill's SOURCES.md"
        )


def check_skills(root, problems):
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
            str(skill_md.relative_to(root)), skill_md.read_text(),
            entry.name, problems,
        )
    for md in sorted(skills_dir.rglob("*.md")):
        rel = str(md.relative_to(root))
        text = md.read_text()
        check_knowledge_only(rel, text, problems)
        check_size_and_links(md, rel, text, problems)
        if md.parent.name == "references" and not md.name.startswith("_"):
            check_rule_reference(rel, text, problems)
            check_rule_shape(rel, text, problems)


def run(root, tag=None):
    problems = []
    check_manifests(root, tag, problems)
    check_skills(root, problems)
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check the plugin manifests and skills."
    )
    parser.add_argument("--root", default=Path(__file__).parent.parent,
                        type=Path)
    parser.add_argument("--tag")
    args = parser.parse_args(argv)
    problems = run(args.root, args.tag)
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
