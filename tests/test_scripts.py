"""Tests for check_instance, build_map and check_leaks. Run: python3 -m unittest discover tests"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

FRAMEWORK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FRAMEWORK / "scripts"))

import agents_lib  # noqa: E402
import build_map  # noqa: E402
import check_leaks  # noqa: E402

DEMO = FRAMEWORK / "examples" / "demo-instance"


class DemoCopy(unittest.TestCase):
    """Each test gets its own copy of the demo instance to mutate."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.root = self.tmp / "instance"
        shutil.copytree(DEMO, self.root)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def data(self) -> dict:
        return json.loads((self.root / "agents.json").read_text())

    def save(self, data: dict):
        (self.root / "agents.json").write_text(json.dumps(data))

    def errors(self) -> list[str]:
        return agents_lib.validate(self.root)

    def assertError(self, fragment: str):
        errs = self.errors()
        self.assertTrue(any(fragment in e for e in errs), f"no error containing {fragment!r} in {errs}")


class CheckInstanceTests(DemoCopy):
    def test_demo_is_valid(self):
        self.assertEqual(self.errors(), [])

    def test_missing_field(self):
        d = self.data()
        del d["agents"][0]["job"]
        self.save(d)
        self.assertError("missing 'job'")

    def test_bad_status(self):
        d = self.data()
        d["agents"][0]["status"] = "fired"
        self.save(d)
        self.assertError("status must be one of")

    def test_unknown_tool(self):
        d = self.data()
        d["agents"][0]["tools"].append("fax")
        self.save(d)
        self.assertError("unknown tool 'fax'")

    def test_read_of_never_read_path(self):
        d = self.data()
        d["agents"][1]["reads"].append("notes:Private/salaries.md")
        self.save(d)
        self.assertError("touches never_read 'Private/'")

    def test_read_of_whole_tool_with_never_read_path(self):
        d = self.data()
        d["agents"][1]["reads"].append("notes:")
        self.save(d)
        self.assertError("touches never_read")

    def test_two_writers_same_place(self):
        d = self.data()
        d["agents"][1]["writes"] = ["notes:Meetings/weekly/"]
        self.save(d)
        self.assertError("both write to notes:")

    def test_brief_missing_section(self):
        brief = self.root / "briefs" / "weekly.md"
        brief.write_text(brief.read_text().replace("## Context\n", ""))
        self.assertError("missing section '## Context'")

    def test_brief_wrong_agent(self):
        brief = self.root / "briefs" / "weekly.md"
        brief.write_text(brief.read_text().replace("agent: weekly", "agent: other"))
        self.assertError("front matter 'agent' must be 'weekly'")

    def test_brief_not_found(self):
        (self.root / "briefs" / "weekly.md").unlink()
        self.assertError("not found")

    def test_find_instance_without_agents_json(self):
        with self.assertRaises(agents_lib.InstanceError):
            agents_lib.find_instance(str(self.tmp))


class BuildMapTests(DemoCopy):
    def test_renders_demo(self):
        out = self.tmp / "map.html"
        self.assertEqual(build_map.main(["--instance", str(self.root), "--out", str(out)]), 0)
        html = out.read_text()
        self.assertNotIn(build_map.PLACEHOLDER, html)
        self.assertIn("Weekly support summary", html)

    def test_script_tag_in_data_cannot_close_block(self):
        d = self.data()
        d["agents"][0]["name"] = "</script><script>alert(1)</script>"
        html = build_map.render(d, build_map.TEMPLATE.read_text())
        data_block = html.split('id="agents-data" type="application/json">', 1)[1].split("</script>", 1)[0]
        self.assertIn("\\u003c/script>", data_block)
        self.assertEqual(json.loads(data_block)["agents"][0]["name"], d["agents"][0]["name"])

    def test_refuses_invalid_instance(self):
        d = self.data()
        d["agents"][0]["status"] = "fired"
        self.save(d)
        self.assertEqual(build_map.main(["--instance", str(self.root), "--out", str(self.tmp / "x.html")]), 1)


class CheckLeaksTests(unittest.TestCase):
    def test_finds_terms_in_content_and_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("hello\nWorks at ACME corp\n")
            (root / "acme-notes.txt").write_text("clean")
            hits = check_leaks.scan(root, ["acme"])
            self.assertTrue(any(h.startswith("a.md:2") for h in hits), hits)
            self.assertTrue(any("file name" in h for h in hits), hits)

    def test_whole_words_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a.md").write_text("pacmeal")
            self.assertEqual(check_leaks.scan(root, ["acme"]), [])

    def test_framework_is_clean_of_demo_terms(self):
        terms_file = DEMO / "leak-terms.txt"
        terms = check_leaks.load_terms(terms_file)
        self.assertEqual(check_leaks.scan(FRAMEWORK, terms, exclude=terms_file), [])


if __name__ == "__main__":
    unittest.main()
