#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_link_skills.py — link_skills.py 离线单元测试（只用临时目录，不触碰真实技能目录）。"""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path

import link_skills


class LinkSkillsTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="link-skills-test-")
        self.base = Path(self._tmp.name)
        self.repo = self.base / "research-max"
        self.root = self.base / "my-base"
        self.root.mkdir(parents=True)
        for skill in link_skills.SKILLS:
            sdir = self.repo / skill
            (sdir / "references").mkdir(parents=True)
            (sdir / "SKILL.md").write_text(f"---\nname: {skill}\n---\n# {skill}\n", encoding="utf-8")
            (sdir / "references" / "note.md").write_text(f"ref {skill}\n", encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def test_default_link_all_seven_both_hosts(self):
        code = link_skills.main(["--repo", str(self.repo), "--root", str(self.root)])
        self.assertEqual(code, 0)
        for host in (".claude/skills", ".agents/skills"):
            for skill in link_skills.SKILLS:
                p = self.root / host / skill
                self.assertTrue(link_skills.is_link_like(p), f"{p} should be a link/junction")
                self.assertEqual(link_skills.norm_path(p), link_skills.norm_path(self.repo / skill))
                self.assertTrue((p / "references" / "note.md").is_file())
        manifest = json.loads((self.root / link_skills.MANIFEST_NAME).read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["links"]), 14)
        gi = (self.root / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("/.claude/skills/", gi)
        self.assertIn("/.agents/skills/", gi)

    def test_idempotent_and_gitignore_not_duplicated(self):
        self.assertEqual(link_skills.main(["--repo", str(self.repo), "--root", str(self.root)]), 0)
        self.assertEqual(link_skills.main(["--repo", str(self.repo), "--root", str(self.root)]), 0)
        gi = (self.root / ".gitignore").read_text(encoding="utf-8")
        self.assertEqual(gi.count("/.claude/skills/"), 1)
        manifest = json.loads((self.root / link_skills.MANIFEST_NAME).read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["links"]), 14)

    def test_refuses_to_overwrite_real_directory_and_foreign_link(self):
        foreign = self.root / ".claude/skills" / "figure-craft"
        foreign.mkdir(parents=True)
        marker = foreign / "my-own-notes.txt"
        marker.write_text("do not delete", encoding="utf-8")

        other_target = self.base / "other-skill-src"
        other_target.mkdir()
        (other_target / "SKILL.md").write_text("# other", encoding="utf-8")
        foreign_link_parent = self.root / ".agents/skills"
        foreign_link_parent.mkdir(parents=True)
        other_link = foreign_link_parent / "turn-report"
        link_skills.create_dir_link(other_link, other_target)

        code = link_skills.main(["--repo", str(self.repo), "--root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertEqual(marker.read_text(encoding="utf-8"), "do not delete")
        self.assertEqual(link_skills.norm_path(other_link), link_skills.norm_path(other_target))
        # 整批预检中止：任一目标冲突时其余目标也不写入，不留半成品状态
        self.assertFalse((self.root / ".claude/skills/research-topic").exists())
        self.assertFalse((self.root / link_skills.MANIFEST_NAME).exists())

        # 清除冲突后可干净完成全量挂载
        self.assertEqual(link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--skills", "research-topic"]), 0)
        self.assertTrue((self.root / ".claude/skills/research-topic/SKILL.md").is_file())

    def test_copy_mode(self):
        self.assertEqual(
            link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--copy", "--skills", "figure-craft"]),
            0,
        )
        for host in (".claude/skills", ".agents/skills"):
            p = self.root / host / "figure-craft"
            self.assertFalse(link_skills.is_link_like(p))
            self.assertTrue((p / "SKILL.md").is_file())
        # 复制是独立的：改源文件不影响副本
        (self.repo / "figure-craft" / "SKILL.md").write_text("changed", encoding="utf-8")
        self.assertIn("# figure-craft", (self.root / ".claude/skills/figure-craft/SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(
            link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--copy", "--skills", "figure-craft"]),
            0,
        )

    def test_check_is_read_only(self):
        code = link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--check"])
        self.assertEqual(code, 1)
        self.assertFalse((self.root / ".claude").exists())
        self.assertFalse((self.root / ".agents").exists())
        self.assertFalse((self.root / ".gitignore").exists())
        self.assertFalse((self.root / link_skills.MANIFEST_NAME).exists())

    def test_check_after_link_and_missing_skill_detected(self):
        link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--skills", "research-topic"])
        self.assertEqual(
            link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--check", "--skills", "research-topic"]),
            0,
        )
        self.assertEqual(
            link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--check", "--skills", "effort-guard"]),
            1,
        )

    def test_unlink_removes_only_own_links(self):
        other_dir = self.root / ".claude/skills" / "my-private-skill"
        other_dir.mkdir(parents=True)
        (other_dir / "SKILL.md").write_text("# private", encoding="utf-8")

        self.assertEqual(link_skills.main(["--repo", str(self.repo), "--root", str(self.root)]), 0)
        self.assertEqual(link_skills.main(["--root", str(self.root), "--unlink"]), 0)
        for host in (".claude/skills", ".agents/skills"):
            for skill in link_skills.SKILLS:
                self.assertFalse(os.path.lexists(self.root / host / skill))
        self.assertTrue((other_dir / "SKILL.md").is_file())
        self.assertFalse((self.root / link_skills.MANIFEST_NAME).exists())
        # 幂等卸载
        self.assertEqual(link_skills.main(["--root", str(self.root), "--unlink"]), 0)

    def test_unlink_preserves_modified_target_link(self):
        self.assertEqual(
            link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--skills", "research-topic"]),
            0,
        )
        # 用户把链接改指向别处
        link = self.root / ".claude/skills/research-topic"
        link.rmdir() if (not link.is_symlink() and os.name == "nt") else link.unlink()
        other_target = self.base / "other-target"
        other_target.mkdir()
        link_skills.create_dir_link(link, other_target)

        code = link_skills.main(["--root", str(self.root), "--unlink"])
        self.assertEqual(code, 1)
        self.assertTrue(link.exists(), "user-modified link must not be deleted")

    def test_invalid_skill_argument_returns_2_without_writes(self):
        self.assertEqual(
            link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--skills", "../evil"]),
            2,
        )
        self.assertFalse((self.root / ".claude").exists())
        # 技能名合法但源仓库不存在
        self.assertEqual(
            link_skills.main(["--repo", str(self.repo), "--root", str(self.root), "--skills", "no-such-skill"]),
            2,
        )
        self.assertFalse((self.root / ".claude").exists())


if __name__ == "__main__":
    unittest.main()
