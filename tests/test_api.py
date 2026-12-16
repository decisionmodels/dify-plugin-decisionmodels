import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import decisionmodels_api as api  # noqa: E402


class BuildRequest(unittest.TestCase):
    def test_choice_body_and_eu_header(self):
        q = api.choice_question("Which team?", "billing: invoices\nsupport\n\nsales")
        headers, body = api.build_request({"api_key": "KEY", "region": "eu"}, "hello", q, "s1-pro")
        self.assertEqual(headers["S1-Region"], "eu")
        self.assertEqual(headers["Authorization"], "Bearer KEY")
        self.assertEqual(headers["User-Agent"], "dify-plugin-decisionmodels/0.1.1")
        self.assertEqual(body["model"], "s1-pro")
        self.assertEqual(body["questions"]["q"]["criteria"], {"billing": "invoices", "support": None, "sales": None})
        json.dumps(body)

    def test_key_default_region_sends_no_header(self):
        headers, _ = api.build_request({"api_key": "KEY", "region": "key_default"}, "x", api.boolean_question("ok?"), "s1-fast")
        self.assertNotIn("S1-Region", headers)

    def test_saved_global_region_remains_compatible(self):
        headers, _ = api.build_request({"api_key": "KEY", "region": "global"}, "x", api.boolean_question("ok?"), "s1-fast")
        self.assertEqual(headers["S1-Region"], "global")

    def test_default_region_is_eu_and_unknown_model_falls_back(self):
        headers, body = api.build_request({"api_key": "KEY"}, "x", api.boolean_question("ok?"), "gpt-4")
        self.assertEqual(headers["S1-Region"], "eu")
        self.assertEqual(body["model"], "s1-fast")

    def test_validation_errors(self):
        with self.assertRaises(api.DecisionModelsError):
            api.choice_question("q", "only-one")
        with self.assertRaises(api.DecisionModelsError):
            api.score_question("q", "single")
        with self.assertRaises(api.DecisionModelsError):
            api.build_request({}, "x", api.boolean_question("ok?"), "s1-fast")


class ParseAnswer(unittest.TestCase):
    def test_choice_answer(self):
        resp = {"id": "dec_1", "model": "s1-fast-2", "tier": "eu", "usage": {"input_tokens": 90, "output_tokens": 0, "decisions": 1},
                "answers": {"q": {"type": "choice", "choice": "billing", "confidence": 0.9, "probabilities": {"billing": 0.9, "support": 0.1}}}}
        out = api.parse_answer(resp)
        self.assertEqual((out["choice"], out["decision_id"], out["tier"], out["input_tokens"]), ("billing", "dec_1", "eu", 90))

    def test_missing_answer(self):
        with self.assertRaises(api.DecisionModelsError):
            api.parse_answer({"answers": {}})


if __name__ == "__main__":
    unittest.main()
