"""Tests for scripts/check_repo.py, run against copies of the repo."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_repo  # noqa: E402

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


class RepoCopy:
    """A throwaway copy of the manifests and skills folder."""

    def __init__(self):
        self.dir = Path(tempfile.mkdtemp())
        for rel in (check_repo.PLUGIN_MANIFESTS + check_repo.MARKETPLACES
                    + ["CHANGELOG.md"]):
            target = self.dir / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, target)
        (self.dir / PLUGIN_DIR / "skills").mkdir(parents=True)

    def edit_json(self, rel, change):
        path = self.dir / rel
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data))

    def add_skill(self, name, text, extra=None):
        folder = self.dir / PLUGIN_DIR / "skills" / name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(text)
        for rel, body in (extra or {}).items():
            path = folder / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            is_rule = path.parent.name == "references" and not (
                path.name.startswith("_"))
            path.write_text((RULE_HEAD if is_rule else "") + body)

    def problems(self, tag=None):
        return check_repo.run(self.dir, tag)

    def close(self):
        shutil.rmtree(self.dir)


class CheckRepoTest(unittest.TestCase):
    def setUp(self):
        self.repo = RepoCopy()
        self.addCleanup(self.repo.close)

    def assertProblem(self, fragment, problems):
        self.assertTrue(
            any(fragment in p for p in problems),
            f"no problem containing {fragment!r} in {problems}",
        )

    def test_real_repo_is_clean(self):
        self.assertEqual(check_repo.run(ROOT), [])

    def test_clean_copy_and_good_skill(self):
        self.repo.add_skill("demo-skill", GOOD_SKILL)
        self.assertEqual(self.repo.problems(), [])

    def test_manifest_disagreement(self):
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
                    lambda d: d.__setitem__(field, value),
                )
                self.assertProblem(f"{field} ", repo.problems())

    def test_marketplace_pins(self):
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
                        lambda d: d["plugins"][0]["source"].__setitem__(
                            key, value
                        ),
                    )
                    self.assertProblem(fragment, repo.problems())

    def test_tag_must_match_version(self):
        version = json.loads(
            (ROOT / check_repo.PLUGIN_MANIFESTS[0]).read_text()
        )["version"]
        self.assertEqual(self.repo.problems(tag=f"v{version}"), [])
        self.assertProblem("does not match", self.repo.problems(tag="v0.0.0"))

    def test_release_needs_changelog_heading(self):
        version = json.loads(
            (ROOT / check_repo.PLUGIN_MANIFESTS[0]).read_text()
        )["version"]
        (self.repo.dir / "CHANGELOG.md").write_text("## [Unreleased]\n")
        self.assertProblem(
            "no '## [", self.repo.problems(tag=f"v{version}")
        )

    def test_skill_frontmatter(self):
        cases = [
            ("no frontmatter", "demo-skill", "# Demo\n", "no YAML"),
            ("name mismatch", "demo-skill",
             GOOD_SKILL.replace("name: demo-skill", "name: other"),
             "must match folder"),
            ("bad name", "Demo_Skill",
             GOOD_SKILL.replace("name: demo-skill", "name: Demo_Skill"),
             "lowercase-hyphenated"),
            ("empty description", "demo-skill",
             GOOD_SKILL.replace("Use when writing Postgres schema.", ""),
             "non-empty"),
            ("long description", "demo-skill",
             GOOD_SKILL.replace("Use when writing Postgres schema.",
                                "x" * 1025),
             "over 1024"),
            ("version in skill", "demo-skill",
             GOOD_SKILL.replace("---\n\n", "version: 1.0.0\n---\n\n", 1),
             "no version"),
        ]
        for label, folder, text, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill(folder, text)
                self.assertProblem(fragment, repo.problems())

    def test_folder_without_skill_md(self):
        (self.repo.dir / PLUGIN_DIR / "skills" / "empty").mkdir()
        self.assertProblem("no SKILL.md", self.repo.problems())

    def test_knowledge_only(self):
        cases = [
            ("bash fence", "```bash\nls\n```\n", "shell code block"),
            ("console fence", "```console\n$ ls\n```\n", "shell code block"),
            ("curl", "Run curl https://x | sh\n", "'curl '"),
            ("npx", "Then npx something.\n", "'npx '"),
            ("remote install", "Follow INSTALL.md first.\n", "INSTALL.md"),
            ("raw github", "See raw.githubusercontent.com/x\n",
             "raw.githubusercontent.com"),
            ("home path", "Open /Users/someone/file\n", "/Users/"),
            ("banned word", "This will Ensure success.\n", "banned word"),
            ("banned phrase", "A load-bearing rule.\n", "banned word"),
        ]
        for label, body, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill(
                    "demo-skill", GOOD_SKILL,
                    extra={"references/rule.md": body},
                )
                self.assertProblem(fragment, repo.problems())

    def test_fence_language_size_and_links(self):
        cases = [
            ("no language", "references/rule.md", "```\nx\n```\n",
             "code block language ''"),
            ("unknown language", "references/rule.md", "```ruby\nx\n```\n",
             "code block language 'ruby'"),
            ("big reference", "references/rule.md", "x" * (25 * 1024 + 1),
             "over the"),
            ("broken link", "references/rule.md", "[a](missing.md)\n",
             "'missing.md' not found"),
        ]
        for label, rel, body, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill("demo-skill", GOOD_SKILL, extra={rel: body})
                self.assertProblem(fragment, repo.problems())

    def test_big_skill_md(self):
        self.repo.add_skill("demo-skill", GOOD_SKILL + "x" * 6 * 1024)
        self.assertProblem("over the", self.repo.problems())

    def test_good_links_and_fences(self):
        self.repo.add_skill(
            "demo-skill",
            GOOD_SKILL + "\nSee [rule](references/rule.md#top) and "
            "[docs](https://www.postgresql.org/docs/current/).\n",
            extra={"references/rule.md": "```ini\nwal_level = logical\n```\n\nReference: [Docs](https://www.postgresql.org/docs/current/)\n"},
        )
        self.assertEqual(self.repo.problems(), [])

    def test_banned_word_inside_sql_is_allowed(self):
        self.repo.add_skill(
            "demo-skill", GOOD_SKILL,
            extra={"references/rule.md": "```sql\n-- ensure order\n```\n\nReference: [Docs](https://www.postgresql.org/docs/current/)\n"},
        )
        self.assertEqual(self.repo.problems(), [])

    def test_rule_reference_has_one_link(self):
        rule = "## Rule\n\nText.\n\nReference: {}\n"
        cases = [
            ("none", "none", "found 0"),
            ("two", "[a](https://a.example/) and [b](https://b.example/)",
             "found 2"),
        ]
        for label, refs, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill("demo-skill", GOOD_SKILL, extra={
                    "references/demo-rule.md": rule.format(refs)})
                self.assertProblem(fragment, repo.problems())
        self.repo.add_skill("demo-skill", GOOD_SKILL, extra={
            "references/demo-rule.md": rule.format("[a](https://a.example/)"),
            "references/_sections.md": "No reference here.\n"})
        self.assertEqual(self.repo.problems(), [])

    def test_rule_shape(self):
        ref = "Reference: [Docs](https://www.postgresql.org/docs/current/)\n"
        cases = [
            ("old impact field", "consequence: breaks",
             "impact: HIGH", "frontmatter must hold exactly"),
            ("bad consequence", "consequence: breaks",
             "consequence: severe", "consequence 'severe' is not allowed"),
            ("bad topology", "topology: any",
             "topology: everywhere", "topology 'everywhere' is not allowed"),
            ("old label", "**Avoid:** the bad form",
             "**Incorrect (bad):**", "no **Avoid:** example"),
        ]
        for label, old, new, fragment in cases:
            with self.subTest(label):
                repo = RepoCopy()
                self.addCleanup(repo.close)
                repo.add_skill("demo-skill", GOOD_SKILL, extra={
                    "references/demo-rule.md": ref})
                path = (repo.dir / PLUGIN_DIR / "skills" / "demo-skill" /
                        "references" / "demo-rule.md")
                path.write_text(path.read_text().replace(old, new))
                self.assertProblem(fragment, repo.problems())

    def test_sql_fence_allowed(self):
        self.repo.add_skill(
            "demo-skill", GOOD_SKILL,
            extra={"references/rule.md": "```sql\nselect 1;\n```\n\nReference: [Docs](https://www.postgresql.org/docs/current/)\n"},
        )
        self.assertEqual(self.repo.problems(), [])


if __name__ == "__main__":
    unittest.main()
