import json
import unittest
from pathlib import Path

from shared.skill_utils import build_skill_tool_schema, load_skills, parse_frontmatter


class SkillTests(unittest.TestCase):
    def setUp(self):
        self.skills = load_skills(Path(__file__).resolve().parents[1] / "popqa/skills")

    def test_examples(self):
        self.assertEqual(set(self.skills), {
            "lookup_creative_work", "lookup_family_relation",
            "lookup_geography", "lookup_person_fact",
        })
        for name, skill in self.skills.items():
            with self.subTest(name=name):
                self.assertEqual(skill["execution_mode"], "memory")
                self.assertTrue(skill["body"].startswith("# "))
                self.assertTrue(skill["description"])
                self.assertTrue(skill["when_to_use"])
                self.assertTrue(skill["user_invocable"])

    def test_header(self):
        fields, body = parse_frontmatter(
            "---\ndescription: Lookup: place\narguments: [city, country]\n"
            "user-invocable: false\n---\n# Lookup\n"
        )
        self.assertEqual(fields["description"], "Lookup: place")
        self.assertEqual(fields["arguments"], ["city", "country"])
        self.assertFalse(fields["user-invocable"])
        self.assertEqual(body, "# Lookup")

    def test_plain_markdown(self):
        self.assertEqual(parse_frontmatter("# Plain"), ({}, "# Plain"))

    def test_schema(self):
        tool = json.loads(json.dumps(build_skill_tool_schema(self.skills)))
        self.assertEqual(tool["type"], "function")
        fn = tool["function"]
        self.assertEqual(fn["name"], "Skill")
        params = fn["parameters"]
        self.assertEqual(params["required"], ["skill"])
        self.assertCountEqual(params["properties"]["skill"]["enum"], self.skills)
        for skill in self.skills.values():
            self.assertIn(skill["when_to_use"], fn["description"])

    def test_hidden_skill(self):
        self.skills["lookup_geography"]["user_invocable"] = False
        fn = build_skill_tool_schema(self.skills)["function"]
        self.assertNotIn("lookup_geography", fn["description"])
        self.assertNotIn("lookup_geography", fn["parameters"]["properties"]["skill"]["enum"])
