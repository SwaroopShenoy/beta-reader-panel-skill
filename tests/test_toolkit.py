# Author: Swaroop Shenoy (https://github.com/SwaroopShenoy) - MIT License
﻿"""Smoke tests for beta-reader-panel. Standard library only; needs manuscript-editor installed
(or NW_TOOL_PATH set) because the prompt builders read chapters through its nw_tool.py."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TOOLKIT = ROOT / "toolkit"
EXAMPLES = ROOT / "examples"


def find_project():
    rel = Path("manuscript-editor") / "examples" / "lantern-keeper"
    for base in (ROOT.parent, Path.home() / ".claude" / "skills"):
        if (base / rel).is_dir():
            return base / rel
    return None


PROJECT = find_project()


def run(script, *args):
    r = subprocess.run([sys.executable, str(TOOLKIT / script), *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


@unittest.skipIf(PROJECT is None, "manuscript-editor example project not found")
class Smoke(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.proj = self.tmp / "lantern-keeper"
        shutil.copytree(PROJECT, self.proj)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_analyst_flow(self):
        code, out = run("init_analyst.py", self.proj)
        self.assertEqual(code, 0, out)
        ref = self.proj / "_story_analysis" / "living_reference.md"
        self.assertTrue(ref.is_file())
        before = ref.read_text(encoding="utf-8")
        code, out = run("init_analyst.py", self.proj)  # idempotent
        self.assertEqual(code, 0)
        self.assertEqual(before, ref.read_text(encoding="utf-8"))

        bundle = self.tmp / "b.txt"
        code, out = run("build_analyst_prompt.py", self.proj, self.proj, "Chapter 1", "--out", bundle)
        self.assertEqual(code, 0, out)
        text = bundle.read_text(encoding="utf-8")
        self.assertIn("=== INSTRUCTIONS ===", text)
        self.assertIn("theo marsh", text.lower())

        code, out = run("record_analysis.py", self.proj, "1 - Chapter 1", EXAMPLES / "sample-analysis-ch1.txt")
        self.assertEqual(code, 0, out)
        log = ref.read_text(encoding="utf-8")
        self.assertIn("7/10", log)
        self.assertIn("Mara", log)

    def test_panel_flow(self):
        code, out = run("select_panel.py", "--list")
        self.assertEqual(code, 0)
        self.assertIn("craft_critic", out)
        code, out = run("select_panel.py", self.proj, "--personas", "craft_critic,casual_reluctant")
        self.assertEqual(code, 0, out)
        code, again = run("select_panel.py", self.proj)  # existing panel is reused, not re-rolled
        self.assertIn("Elsa", again)
        self.assertIn("Wilson", again)

        bundle = self.tmp / "p.txt"
        code, out = run("build_persona_prompt.py", "craft_critic", self.proj, self.proj, "Chapter 1", "--out", bundle)
        self.assertEqual(code, 0, out)
        self.assertIn("role-playing", bundle.read_text(encoding="utf-8"))

        code, out = run("record_reaction.py", "craft_critic", self.proj, "1 - Chapter 1",
                        EXAMPLES / "sample-reaction-ch1.txt")
        self.assertEqual(code, 0, out)
        ref = self.proj / "_beta_reviews" / "craft_critic" / "living_reference.md"
        self.assertIn("8/10", ref.read_text(encoding="utf-8"))

    def test_missing_nw_tool_message(self):
        env = dict(os.environ, NW_TOOL_PATH=str(self.tmp / "nope.py"))
        r = subprocess.run([sys.executable, str(TOOLKIT / "build_analyst_prompt.py"),
                            str(self.proj), str(self.proj), "Chapter 1"],
                           capture_output=True, text=True, encoding="utf-8", env=env)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("nw_tool.py", r.stderr)

    def test_manuscript_unchanged(self):
        before = {p: p.read_bytes() for p in self.proj.rglob("*") if p.is_file()}
        run("init_analyst.py", self.proj)
        run("build_analyst_prompt.py", self.proj, self.proj, "Chapter 2", "--out", self.tmp / "x.txt")
        for p, data in before.items():
            self.assertEqual(p.read_bytes(), data, p)


if __name__ == "__main__":
    unittest.main()

