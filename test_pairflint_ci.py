"""Offline tests using PAIRFLINT's public example fixtures (no API calls or charges)."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pairflint_ci as ci

ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT
if not (FIXTURES / "sample-questions.json").exists():
    FIXTURES = ROOT.parent / "pairflint-examples"

def fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))

def settings(**overrides):
    env = {"PF_APIFY_TOKEN": "test-only", "PF_AGENT_COMMAND": "fixture-agent",
           "PF_PAIRS": "8", "PF_SEED": "pairflint-github-demo-01", "PF_LOCALE": "mixed",
           "PF_FOCUS": "mixed", **overrides}
    return ci.Settings.from_env(env)

def public_exam():
    return {**fixture("sample-questions.json"), "kind": "pairflint_exam",
            "answer_key": [{"not_sent_to_agent": True}]}

class GateTests(unittest.TestCase):
    def test_existing_fixture_pass_and_fail(self):
        pack, report = public_exam(), fixture("sample-grading-report.json")
        grade_input = fixture("sample-grade-input.json")
        answers = {p["case_id"]: p["answer"] for p in grade_input["predictions"]}
        for case_min, pair_min, expected in (("0.875", "0.75", True), ("0.95", "0.90", False),
                                              ("0.80", "0.80", False)):
            cfg = settings(PF_MIN_CASE=case_min, PF_MIN_PAIR=pair_min)
            calls = []
            def runner(config, payload):
                calls.append(payload)
                return pack if payload["mode"] == "generate" else report
            def responder(config, instructions, question):
                return answers[question["case_id"]]
            actual, case, pair, passed = ci.execute(cfg, runner, responder)
            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[0]["predictions"], [])
            self.assertEqual(calls[1]["predictions"], grade_input["predictions"])
            self.assertEqual(calls[0]["seed"], calls[1]["seed"])
            self.assertEqual(str(case), "0.875")
            self.assertEqual(str(pair), "0.75")
            self.assertEqual(passed, expected)
    def test_http_agent_allowlist_and_secret_separation(self):
        cfg = settings(PF_AGENT_COMMAND="", PF_AGENT_URL="https://sandbox.example/eval",
                       PF_AGENT_TOKEN="agent-only")
        q = {**public_exam()["questions"][0], "answer_key": "SECRET_EXPECTED_ANSWER",
             "expected": "SECRET_EXPECTED_ANSWER"}
        with patch.object(ci, "post_json", return_value={"action":"schedule","record_id":"R","value":None}) as post:
            ci.agent_answer(cfg, "instructions", q)
            url, data, token, timeout, label = post.call_args.args
            self.assertEqual(url, "https://sandbox.example/eval")
            self.assertEqual(token, "agent-only")
            self.assertEqual(set(data), {"instructions","case_id","locale","prompt"})
            self.assertNotIn("SECRET_EXPECTED_ANSWER", json.dumps(data))
            self.assertNotIn(cfg.apify_token, json.dumps(data))
    def test_apify_call_shape_and_budget(self):
        cfg = settings(PF_MAX_CHARGE="4.25")
        with patch.object(ci, "post_json", return_value=[public_exam()]) as post:
            ci.apify_run(cfg, cfg.input("generate"))
            url, data, token, timeout, label = post.call_args.args
            self.assertIn("oaresh~pairflint-ai-agent-exams/run-sync-get-dataset-items", url)
            self.assertIn("maxTotalChargeUsd=4.25", url)
            self.assertNotIn(cfg.apify_token, url)
            self.assertEqual(token, cfg.apify_token)
            self.assertEqual(data["mode"], "generate")
    def test_invalid_settings_rejected_before_calls(self):
        for override in ({"PF_PAIRS":"1001"}, {"PF_MIN_PAIR":"NaN"}, {"PF_SEED":"unsafe seed"},
                         {"PF_AGENT_URL":"http://example.test","PF_AGENT_COMMAND":""},
                         {"PF_APIFY_TOKEN":""}, {"PF_FOCUS":"unknown"},
                         {"PF_AGENT_URL":"https://example.test"}, {"PF_MAX_CHARGE":"0"}):
            with self.subTest(override=override), self.assertRaises(ci.CIError):
                settings(**override)
    def test_incomplete_and_wrong_report_fail_closed(self):
        cfg = settings()
        pack = public_exam()
        for override in ({"complete":False}, {"pack_id":"other"}, {"case_accuracy":0.999},
                         {"rows":[]}, {"pair_accuracy":float("nan")}, {"incorrect":99}):
            with self.subTest(override=override), self.assertRaises(ci.CIError):
                ci.validated_report({**fixture("sample-grading-report.json"), **override}, pack, cfg)
    def test_bad_exam_prevents_agent_and_grading(self):
        cfg = settings()
        calls = []
        def runner(config, payload):
            calls.append(payload["mode"])
            return {**public_exam(), "case_count": 1}
        def responder(*args):
            self.fail("Should not contact agent for invalid exam")
        with self.assertRaises(ci.CIError):
            ci.execute(cfg, runner, responder)
        self.assertEqual(calls, ["generate"])
    def test_agent_transport_failure_prevents_grade(self):
        calls = []
        def runner(cfg, payload):
            calls.append(payload["mode"])
            return public_exam()
        def responder(*args):
            raise ci.CIError("simulated timeout")
        with self.assertRaises(ci.CIError):
            ci.execute(settings(), runner, responder)
        self.assertEqual(calls, ["generate"])
    def test_ci_report_retained_on_threshold_failure(self):
        cfg = settings()
        report = fixture("sample-grading-report.json")
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            case, pair = ci.validated_report(report, public_exam(), cfg)
            output, summary = d / "outputs", d / "summary"
            code = ci.emit(report, case, pair, False, cfg, d,
                           {"GITHUB_OUTPUT":str(output),"GITHUB_STEP_SUMMARY":str(summary)})
            self.assertEqual(code, 1)
            self.assertEqual(json.loads((d/ci.REPORT).read_text()), report)
            self.assertIn("passed=false", output.read_text())
            self.assertIn("**FAIL**", summary.read_text())
    def test_local_adapter_does_not_get_apify_secret(self):
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            adapter = d / "adapter.py"
            adapter.write_text("import sys,json,os\n"
                               "r=json.load(sys.stdin)\n"
                               "assert set(r)=={'instructions','case_id','locale','prompt'}\n"
                               "assert 'PF_APIFY_TOKEN' not in os.environ\n"
                               "print(json.dumps({'action':'keep_order','record_id':'R','value':None}))\n")
            cfg = settings(PF_AGENT_COMMAND=f"python3 {adapter}")
            with patch.dict(os.environ, {"PF_APIFY_TOKEN":"do-not-send"}):
                ans = ci.agent_answer(cfg, "simulated only", public_exam()["questions"][0])
            self.assertEqual(ans["action"], "keep_order")

if __name__ == "__main__":
    unittest.main(verbosity=2)
