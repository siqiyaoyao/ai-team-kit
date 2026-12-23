"""Exercise the public helper with local fixtures and no external services."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


KIT = Path(__file__).resolve().parents[1] / "skill" / "ai-team-kit"
HELPER = KIT / "scripts" / "review_skill.py"


class InventoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name).resolve()
        self.skill = self.work / "example-kit"
        self.skill.mkdir()
        (self.skill / "SKILL.md").write_bytes(b"# Example\n")
        self.receipt = self.work / "inventory.json"

    def check(self, status, code, baseline=None, folder=None):
        args = [sys.executable, "-I", "-B", str(HELPER), str(folder or self.skill)]
        if baseline is not None:
            args.extend(["--compare", str(baseline)])
        proc = subprocess.run(args, cwd=self.work, capture_output=True, timeout=15)
        self.assertEqual(proc.returncode, code, proc.stderr or proc.stdout)
        report = json.loads(proc.stdout)
        self.assertEqual(report["status"], status)
        return report

    def save(self, report):
        self.receipt.write_text(json.dumps(report), encoding="utf-8-sig")

    def test_reads_files_without_running_them(self):
        script = self.skill / "setup.py"
        script.write_text("from pathlib import Path\nPath(__file__).with_suffix('.ran').touch()\n",
                          encoding="utf-8")
        (self.skill / "rules.mdc").write_bytes(b"Plain text")
        result = self.check("review", 0)
        self.assertEqual(set(result["inspect"]), {"setup.py", "SKILL.md", "rules.mdc"})
        self.assertEqual(result["files"]["setup.py"], hashlib.sha256(script.read_bytes()).hexdigest())
        self.assertFalse(script.with_suffix(".ran").exists())
        self.assertFalse(result["attention"])

    def test_entries_added_removed_and_changed(self):
        old = self.skill / "old.txt"
        old.write_bytes(b"sample")
        self.save(self.check("review", 0))
        self.check("match", 0, self.receipt)
        old.rename(self.skill / "new.txt")
        (self.skill / "SKILL.md").write_bytes(b"# Updated\n")
        report = self.check("changed", 3, self.receipt)
        self.assertEqual(report["diff"], {"added": ["new.txt"], "removed": ["old.txt"],
                                          "modified": ["SKILL.md"]})

    def test_review_flags_take_precedence_over_diff(self):
        self.save(self.check("review", 0))
        (self.skill / "package.json").write_bytes(b'{"scripts":{"postinstall":""}}')
        (self.skill / "AGENTS.md").write_bytes(b"Action-Required: example")
        dep = self.skill / "node_modules" / "@tsconfig" / "strictest"
        dep.mkdir(parents=True)
        (dep / "index.js").write_bytes(b"// inert fixture")
        report = self.check("hold", 2, self.receipt)
        flags = report["attention"]
        self.assertIn("automatic-instruction", flags["AGENTS.md"])
        self.assertIn("package-hook", flags["package.json"])
        self.assertIn("unexpected-config-code", flags["node_modules/@tsconfig/strictest/index.js"])
        self.assertIn("package.json", report["diff"]["added"])

    def test_held_baseline_requires_review_even_with_equal_files(self):
        empty = self.skill / ".venv"
        empty.mkdir()
        self.save(self.check("hold", 2))
        empty.rmdir()
        report = self.check("hold", 2, self.receipt)
        self.assertEqual(report["baseline_status"], "hold")
        self.assertFalse(any(report["diff"].values()))

    def test_invalid_or_embedded_receipts_fail_closed(self):
        report = self.check("review", 0)
        for invalid in (dict(report, status=[]), dict(report, files={"SKILL.md": "bad"})):
            with self.subTest(invalid=invalid):
                self.save(invalid)
                self.check("incomplete", 1, self.receipt)
        self.save(report)
        inside = self.receipt.rename(self.skill / "receipt.json")
        self.check("incomplete", 1, inside)

    def test_wrong_root_is_incomplete(self):
        self.check("incomplete", 1, folder=self.work)

    def test_link_does_not_expand_inventory(self):
        try:
            os.link(self.skill / "SKILL.md", self.skill / "alias.md")
        except OSError as error:
            self.skipTest(f"Hard links unavailable (errno {error.errno})")
        self.check("incomplete", 1)


class TemplateTest(unittest.TestCase):
    def test_both_clients_can_follow_the_review_links(self):
        for lang, heading in (("en", "External skill review"), ("zh", "外部技能审查")):
            with self.subTest(language=lang):
                def template(name):
                    return (KIT / "assets" / f"{name}.{lang}.template.md").read_text(encoding="utf-8")

                self.assertEqual(template("CLAUDE").splitlines()[0], "@AGENTS.md")
                fragment = "#" + heading.lower().replace(" ", "-")
                self.assertIn("(docs/agent_workflow_rules.md" + fragment + ")", template("AGENTS"))
                workflow = template("AGENT_WORKFLOW_RULES")
                self.assertIn("(" + fragment + ")", workflow)
                self.assertEqual(workflow.splitlines().count("## " + heading), 1)


if __name__ == "__main__":
    unittest.main()
