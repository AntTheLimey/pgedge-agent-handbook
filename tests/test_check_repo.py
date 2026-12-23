"""Tests for scripts/check_repo.py, run against copies of the repo."""

import json
import re
import shutil
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_repo  # noqa: E402
import gen_sections  # noqa: E402

PLUGIN_DIR = Path("plugins") / check_repo.PLUGIN

GOOD_SKILL = """---
name: demo-skill
description: Use when writing Postgres schema.
---

# Demo

```sql
create table t (id bigint primary key);
```
"""


RULE_HEAD = """---
title: Demo Rule
consequence: breaks
topology: any
---

## Demo Rule

**Avoid:** the bad form

**Use:** the good form

"""

DOCS_REF = "Reference: [Docs](https://www.postgresql.org/docs/current/)\n"


class RepoCopy:
    """A throwaway copy of the manifests and skills folder."""

    def __init__(self) -> None:
        """Copy the manifests and changelog into a new temp folder."""
        self.dir = Path(tempfile.mkdtemp())
        for rel in (
            check_repo.PLUGIN_MANIFESTS
            + check_repo.MARKETPLACES
            + ["CHANGELOG.md", "README.md", "pyproject.toml"]
        ):
            target = self.dir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, target)
        (self.dir / PLUGIN_DIR / "skills").mkdir(parents=True)

    def edit_json(
        self, rel: str, change: Callable[[dict[str, Any]], object]
    ) -> None:
        """Apply change to the parsed JSON at rel and write it back."""
        path = self.dir / rel
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data))

    def add_skill(
        self, name: str, text: str, extra: dict[str, str] | None = None
    ) -> None:
        """Write a skill folder; extra rule files get RULE_HEAD."""
        folder = self.dir / PLUGIN_DIR / "skills" / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(text)
        for rel, body in (extra or {}).items():
            path = folder / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            is_rule = path.parent.name == "references" and not (
                path.name.startswith("_")
            )
            path.write_text((RULE_HEAD if is_rule else "") + body)

    def problems(self, tag: str | None = None) -> list[str]:
        """Run the checks against this copy."""
        return check_repo.run(self.dir, tag)

    def close(self) -> None:
        """Delete the copy."""
        shutil.rmtree(self.dir)


class CheckRepoTest(unittest.TestCase):
    """Each check reports a planted problem and passes a clean copy."""

    def setUp(self) -> None:
        """Give each test a fresh copy."""
        self.repo = RepoCopy()
        self.addCleanup(self.repo.close)

    def assertProblem(self, fragment: str, problems: list[str]) -> None:
        """Fail unless some problem contains fragment."""
        self.assertTrue(
            any(fragment in p for p in problems),
            f"no problem containing {fragment!r} in {problems}",
        )

    def test_real_repo_is_clean(self) -> None:
        """The working tree itself passes."""
        self.assertEqual(check_repo.run(ROOT), [])

    def test_clean_copy_and_good_skill(self) -> None:
        """A minimal valid skill passes."""
        self.repo.add_skill("demo-skill", GOOD_SKILL)
        self.assertEqual(self.repo.problems(), [])

    def test_manifest_disagreement(self) -> None:
        """A shared field differing between manifests is reported."""
        cases = [
            ("version", "9.9.9"),
            ("name", "other"),
            ("description", "different"),
        ]
        for field, value in cases:
            with self.subTest(field=field):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.edit_json(
                    ".cursor-plugin/plugin.json",
                    lambda d, f=field, v=value: d.__setitem__(f, v),
                )
                self.assertProblem(f"{field} ", repo.problems())

    def test_marketplace_pins(self) -> None:
        """A wrong ref or path in either marketplace is reported."""
        cases = [
            ("ref", "v0.0.1", "pins"),
            ("path", "plugins/elsewhere", "path must be"),
        ]
        for rel in check_repo.MARKETPLACES:
            for key, value, fragment in cases:
                with self.subTest(rel=rel, key=key):
                    repo = RepoCopy()
                    self.addCleanup(repo.close)
                    repo.edit_json(
                        rel,
                        lambda d, k=key, v=value: d["plugins"][0][
                            "source"
                        ].__setitem__(k, v),
                    )
                    self.assertProblem(fragment, repo.problems())

    def test_readme_pins_match_version(self) -> None:
        """A README install pin naming another version is reported."""
        readme = self.repo.dir / "README.md"
        text = readme.read_text()
        self.assertIn("#v", text)
        readme.write_text(text + "\nnpx skills add 'o/r#v9.9.9'\n")
        self.assertProblem("README.md: pins 'v9.9.9'", self.repo.problems())

    def test_readme_prerelease_pin(self) -> None:
        """A prerelease pin is compared whole, not cut at the patch number."""
        repo = self.repo
        for rel in check_repo.PLUGIN_MANIFESTS:
            repo.edit_json(
                rel, lambda d: d.__setitem__("version", "0.2.0-rc.1")
            )
        for rel in check_repo.MARKETPLACES:
            repo.edit_json(
                rel,
                lambda d: d["plugins"][0]["source"].__setitem__(
                    "ref", "v0.2.0-rc.1"
                ),
            )
        pyproject = repo.dir / "pyproject.toml"
        pyproject.write_text(
            re.sub(
                r'^version = ".*"$',
                'version = "0.2.0-rc.1"',
                pyproject.read_text(),
                flags=re.M,
            )
        )
        readme = repo.dir / "README.md"
        readme.write_text(
            re.sub(r"#v\d+\.\d+\.\d+", "#v0.2.0-rc.1", readme.read_text())
            + "\nSee [docs](https://example.com/page#v1.2.3).\n"
        )
        self.assertEqual(repo.problems(), [])

    def test_pyproject_version_in_project_table(self) -> None:
        """Only [project] version counts, and a trailing comment is fine."""
        path = self.repo.dir / "pyproject.toml"
        text = path.read_text()
        version = re.search(r'^version = "(.*)"$', text, re.M)
        assert version is not None
        path.write_text(
            '[tool.other]\nversion = "9.9.9"\n\n'
            + text.replace(
                f'version = "{version.group(1)}"',
                f'version = "{version.group(1)}"  # kept in step',
            )
        )
        self.assertEqual(self.repo.problems(), [])

    def test_pyproject_version_matches(self) -> None:
        """A pyproject version that differs from the manifests is reported."""
        path = self.repo.dir / "pyproject.toml"
        path.write_text(
            re.sub(
                r'^version = ".*"$',
                'version = "9.9.9"',
                path.read_text(),
                flags=re.M,
            )
        )
        self.assertProblem("pyproject.toml: version", self.repo.problems())

    def test_released_heading_is_not_unreleased(self) -> None:
        """A tagged release cannot ship a heading still marked Unreleased."""
        version = json.loads(
            (ROOT / check_repo.PLUGIN_MANIFESTS[0]).read_text()
        )["version"]
        path = self.repo.dir / "CHANGELOG.md"
        path.write_text(
            re.sub(
                rf"^## \[{re.escape(version)}\].*$",
                f"## [{version}] Unreleased",
                path.read_text(),
                flags=re.M,
            )
        )
        self.assertProblem("Unreleased", self.repo.problems(tag=f"v{version}"))
        self.assertEqual(self.repo.problems(), [])

    def test_tag_must_match_version(self) -> None:
        """--tag must name the manifests' version."""
        version = json.loads(
            (ROOT / check_repo.PLUGIN_MANIFESTS[0]).read_text()
        )["version"]
        self.assertEqual(self.repo.problems(tag=f"v{version}"), [])
        self.assertProblem("does not match", self.repo.problems(tag="v0.0.0"))

    def test_release_needs_changelog_heading(self) -> None:
        """A release needs a CHANGELOG heading for its version."""
        version = json.loads(
            (ROOT / check_repo.PLUGIN_MANIFESTS[0]).read_text()
        )["version"]
        (self.repo.dir / "CHANGELOG.md").write_text("## [Unreleased]\n")
        self.assertProblem("no '## [", self.repo.problems(tag=f"v{version}"))

    def test_skill_frontmatter(self) -> None:
        """Each SKILL.md frontmatter fault is reported."""
        cases = [
            ("no frontmatter", "demo-skill", "# Demo\n", "no YAML"),
            (
                "name mismatch",
                "demo-skill",
                GOOD_SKILL.replace("name: demo-skill", "name: other"),
                "must match folder",
            ),
            (
                "bad name",
                "Demo_Skill",
                GOOD_SKILL.replace("name: demo-skill", "name: Demo_Skill"),
                "lowercase-hyphenated",
            ),
            (
                "empty description",
                "demo-skill",
                GOOD_SKILL.replace("Use when writing Postgres schema.", ""),
                "non-empty",
            ),
            (
                "long description",
                "demo-skill",
                GOOD_SKILL.replace(
                    "Use when writing Postgres schema.", "x" * 1025
                ),
                "over 1024",
            ),
            (
                "colon in unquoted description",
                "demo-skill",
                GOOD_SKILL.replace(
                    "Use when writing Postgres schema.",
                    "Use when writing Postgres: schema.",
                ),
                "not valid YAML unquoted",
            ),
            (
                "version in skill",
                "demo-skill",
                GOOD_SKILL.replace("---\n\n", "version: 1.0.0\n---\n\n", 1),
                "no version",
            ),
        ]
        for label, folder, text, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill(folder, text)
                self.assertProblem(fragment, repo.problems())

    def test_folder_without_skill_md(self) -> None:
        """A skills subfolder with no SKILL.md is reported."""
        (self.repo.dir / PLUGIN_DIR / "skills" / "empty").mkdir()
        self.assertProblem("no SKILL.md", self.repo.problems())

    def test_knowledge_only(self) -> None:
        """Shell blocks, install commands and banned words are reported."""
        cases = [
            ("bash fence", "```bash\nls\n```\n", "shell code block"),
            ("console fence", "```console\n$ ls\n```\n", "shell code block"),
            ("curl", "Run curl https://x | sh\n", "'curl '"),
            ("npx", "Then npx something.\n", "'npx '"),
            ("remote install", "Follow INSTALL.md first.\n", "INSTALL.md"),
            (
                "raw github",
                "See raw.githubusercontent.com/x\n",
                "raw.githubusercontent.com",
            ),
            ("home path", "Open /Users/someone/file\n", "/Users/"),
            ("banned word", "This will Ensure success.\n", "banned word"),
            ("banned phrase", "A load-bearing rule.\n", "banned word"),
        ]
        for label, body, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill(
                    "demo-skill",
                    GOOD_SKILL,
                    extra={"references/rule.md": body},
                )
                self.assertProblem(fragment, repo.problems())

    def test_fence_language_size_and_links(self) -> None:
        """Unlisted fences, oversize files and broken links are reported."""
        cases = [
            (
                "no language",
                "references/rule.md",
                "```\nx\n```\n",
                "code block language ''",
            ),
            (
                "unknown language",
                "references/rule.md",
                "```ruby\nx\n```\n",
                "code block language 'ruby'",
            ),
            (
                "big reference",
                "references/rule.md",
                "x" * (25 * 1024 + 1),
                "over the",
            ),
            (
                "broken link",
                "references/rule.md",
                "[a](missing.md)\n",
                "'missing.md' not found",
            ),
        ]
        for label, rel, body, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill("demo-skill", GOOD_SKILL, extra={rel: body})
                self.assertProblem(fragment, repo.problems())

    def test_rule_index_not_counted(self) -> None:
        """The generated index is left out of the SKILL.md size."""
        self.assertTrue(gen_sections.BEGIN.startswith("<!-- rule-index:"))
        index = f"{gen_sections.BEGIN}\n{'x' * 9000}\n{gen_sections.END}\n"
        self.repo.add_skill("demo-skill", GOOD_SKILL + index)
        self.assertEqual(self.repo.problems(), [])

    def test_big_skill_md(self) -> None:
        """A SKILL.md over its limit is reported."""
        self.repo.add_skill(
            "demo-skill", GOOD_SKILL + "x" * check_repo.SKILL_MD_MAX
        )
        self.assertProblem("over the", self.repo.problems())

    def test_good_links_and_fences(self) -> None:
        """Anchored relative links, URLs and listed fences pass."""
        self.repo.add_skill(
            "demo-skill",
            GOOD_SKILL + "\nSee [rule](references/rule.md#top) and "
            "[docs](https://www.postgresql.org/docs/current/).\n",
            extra={
                "references/rule.md": "```ini\nwal_level = logical\n```\n\n"
                + DOCS_REF
            },
        )
        self.assertEqual(self.repo.problems(), [])

    def test_banned_word_inside_sql_is_allowed(self) -> None:
        """Banned words inside a code block are not reported."""
        self.repo.add_skill(
            "demo-skill",
            GOOD_SKILL,
            extra={
                "references/rule.md": "```sql\n-- ensure order\n```\n\n"
                + DOCS_REF
            },
        )
        self.assertEqual(self.repo.problems(), [])

    def test_rule_reference_has_one_link(self) -> None:
        """A rule's Reference block needs exactly one link."""
        rule = "## Rule\n\nText.\n\nReference: {}\n"
        cases = [
            ("none", "none", "found 0"),
            (
                "two",
                "[a](https://a.example/) and [b](https://b.example/)",
                "found 2",
            ),
        ]
        for label, refs, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill(
                    "demo-skill",
                    GOOD_SKILL,
                    extra={"references/demo-rule.md": rule.format(refs)},
                )
                self.assertProblem(fragment, repo.problems())
        self.repo.add_skill(
            "demo-skill",
            GOOD_SKILL,
            extra={
                "references/demo-rule.md": rule.format(
                    "[a](https://a.example/)"
                ),
                "references/_sections.md": "No reference here.\n",
            },
        )
        self.assertEqual(self.repo.problems(), [])

    def test_rule_shape(self) -> None:
        """Rule frontmatter values and example labels are checked."""
        ref = DOCS_REF
        cases = [
            (
                "old impact field",
                "consequence: breaks",
                "impact: HIGH",
                "frontmatter must hold exactly",
            ),
            (
                "bad consequence",
                "consequence: breaks",
                "consequence: severe",
                "consequence 'severe' is not allowed",
            ),
            (
                "bad topology",
                "topology: any",
                "topology: everywhere",
                "topology 'everywhere' is not allowed",
            ),
            (
                "old label",
                "**Avoid:** the bad form",
                "**Incorrect (bad):**",
                "no **Avoid:** example",
            ),
        ]
        for label, old, new, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill(
                    "demo-skill",
                    GOOD_SKILL,
                    extra={"references/demo-rule.md": ref},
                )
                path = (
                    repo.dir
                    / PLUGIN_DIR
                    / "skills"
                    / "demo-skill"
                    / "references"
                    / "demo-rule.md"
                )
                path.write_text(path.read_text().replace(old, new))
                self.assertProblem(fragment, repo.problems())

    def test_sql_fence_allowed(self) -> None:
        """A sql code block passes."""
        self.repo.add_skill(
            "demo-skill",
            GOOD_SKILL,
            extra={
                "references/rule.md": "```sql\nselect 1;\n```\n\n" + DOCS_REF
            },
        )
        self.assertEqual(self.repo.problems(), [])


if __name__ == "__main__":
    unittest.main()
