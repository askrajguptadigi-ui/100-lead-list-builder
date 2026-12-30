"""Run with: python3 -m unittest discover tests"""
import copy
import datetime as dt
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "100-lead-list-builder"
spec = importlib.util.spec_from_file_location(
    "build_lists", ROOT / "plugins" / NAME / "skills" / NAME / "scripts" / "build_lists.py")
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)
TODAY = dt.date(2026, 12, 30)
PLANS = {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "examples").glob("*/plan.json"))}


def errors(plan, count=100):
    return b.check(b.normalise(plan), plan, count, TODAY)[0]


class Examples(unittest.TestCase):
    def test_each_example_is_100_different_working_rows(self):
        self.assertGreaterEqual(len(PLANS), 3)
        for name, plan in PLANS.items():
            with self.subTest(name):
                self.assertEqual(errors(plan), [])
                data = b.table(b.normalise(plan), plan, TODAY)
                self.assertEqual(len(data), 100)
                self.assertEqual(len({(d[2], d[3], d[4]) for d in data}), 100)
                for d in data:
                    self.assertEqual(len(d), len(b.HEADERS))
                    self.assertTrue(d[4].startswith("https://www."))
                    self.assertNotIn(" ", d[4])


class Rules(unittest.TestCase):
    def setUp(self):
        self.plan = copy.deepcopy(PLANS["it-professionals-into-ai"])
        self.people = next(r for r in self.plan["lists"] if r["run_on"] == "linkedin_people" and len(r["terms"]) == 2)
        self.post = next(r for r in self.plan["lists"] if r.get("site") == "linkedin.com/posts/")

    def broken(self, text):
        self.assertTrue(any(text in e for e in errors(self.plan)), errors(self.plan))

    def test_count(self):
        self.plan["lists"].pop()
        self.broken("exactly 100")

    def test_repeat(self):
        self.plan["lists"][1] = copy.deepcopy(self.plan["lists"][0])
        self.broken("same search")

    def test_repeat_with_another_spelling_of_the_country(self):
        one = {**self.people, "location": "US"}
        self.plan["lists"][0], self.plan["lists"][1] = one, {**one, "location": "United States"}
        self.broken("same search")

    def test_operator_in_term(self):
        self.people["terms"][1] = "PMP OR CSM"
        self.broken("operator")

    def test_no_or_on_linkedin(self):
        self.people["any_of"] = ["PMP", "CSM"]
        self.broken("google only")

    def test_years(self):
        self.people["terms"][1] = "8 to 10 years of experience"
        self.broken("nobody writes years")

    def test_country_as_keyword(self):
        self.people["terms"][1] = "India"
        self.broken("is a place")

    def test_first_term_is_a_job_title(self):
        self.people["terms"] = ["BNI", "PCC"]
        self.broken("Start with a job title")

    def test_competitor(self):
        self.people["terms"][1] = "AI Career Coach"
        self.broken("sellers")

    def test_undated_post(self):
        self.post.pop("recent_days")
        self.broken("recent_days")

    def test_hook_needed_and_honest(self):
        self.people["hook"] = ""
        self.broken("needs \"hook\"")
        self.people["hook"] = "Fellow PMP here."
        self.broken("may not share")

    def test_influencer_needs_a_name(self):
        self.plan["lists"][0]["followers_of"] = ""
        self.broken("followers_of")

    def test_placeholder(self):
        self.people["terms"][1] = "[CERTIFICATION]"
        self.broken("placeholder")

    def test_missing_psychology(self):
        self.plan["lists"] = [r for r in self.plan["lists"] if r["psychology"] != "community"]
        self.broken("community has 0")

    def test_country_profile_site_is_fine(self):
        row = next(r for r in self.plan["lists"] if r.get("site") == "linkedin.com/in/")
        row["site"] = "in.linkedin.com/in/"
        self.assertEqual(errors(self.plan), [])


class Output(unittest.TestCase):
    def test_people_link(self):
        plan = {"location": "United States", "lists": [{"run_on": "linkedin_people", "terms": ["Engineering Manager", "IEEE"]}]}
        row = b.normalise(plan)[0]
        self.assertEqual(b.query(row, TODAY), '"Engineering Manager" AND "IEEE"')
        self.assertEqual(b.link(row, b.query(row, TODAY)),
                         "https://www.linkedin.com/search/results/people/?keywords=%22Engineering%20Manager%22%20AND%20%22IEEE%22"
                         "&geoUrn=%5B%22103644278%22%5D")

    def test_unknown_place_is_never_guessed(self):
        row = b.normalise({"lists": [{"run_on": "linkedin_people", "terms": ["Dentist"], "location": "Austin, Texas"}]})[0]
        self.assertNotIn("geoUrn", b.link(row, '"Dentist"'))
        self.assertIn("set by hand", b.filter_text(row))

    def test_google_query(self):
        row = b.normalise({"lists": [{"run_on": "google", "site": "https://www.linkedin.com/posts/", "terms": ["AI certified"],
                                      "any_of": ["happy", "proud"], "recent_days": 60}]})[0]
        self.assertEqual(b.query(row, TODAY), 'site:linkedin.com/posts/ "AI certified" ("happy" OR "proud") after:2026-10-31')


if __name__ == "__main__":
    unittest.main()
