#!/usr/bin/env python3
"""PAIRFLINT CI/CD client. No generation or scoring engine is bundled."""
from __future__ import annotations

import json
import math
import os
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

ACTOR = "oaresh~pairflint-ai-agent-exams"
ACTOR_URL = "https://api.apify.com/v2/actors/" + ACTOR + "/run-sync-get-dataset-items"
LOCALES = {"mixed", "en-US", "en-GB", "de-DE", "fr-FR", "es-ES", "he-IL"}
FOCUSES = {"mixed", "date_flip", "date_equivalent", "decimal_flip", "decimal_equivalent",
           "correction", "negation", "identifier", "unit_conversion"}
MAX_RESPONSE = 8_500_000
REPORT = "pairflint-report.json"


class CIError(Exception):
    """Safe-to-display infrastructure/configuration error."""


def integer(value, name, low, high):
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise CIError(f"{name} must be an integer.") from None
    if not low <= n <= high:
        raise CIError(f"{name} must be between {low} and {high}.")
    return n


def decimal(value, name, low, high):
    try:
        n = Decimal(value)
        if not n.is_finite() or not Decimal(str(low)) <= n <= Decimal(str(high)):
            raise ValueError
    except (InvalidOperation, TypeError, ValueError):
        raise CIError(f"{name} must be between {low} and {high}.") from None
    return n


class _NoRedirect(HTTPRedirectHandler):
    """Do not forward credentials to a redirect destination."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def strict_json(raw):
    def invalid_constant(_):
        raise ValueError("Nonfinite JSON number")
    return json.loads(raw, parse_constant=invalid_constant)


def post_json(url, data, token, timeout, label):
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    try:
        request = Request(url, data=json.dumps(data, ensure_ascii=False, allow_nan=False).encode("utf-8"),
                          headers=headers, method="POST")
        with build_opener(_NoRedirect()).open(request, timeout=timeout) as response:
            raw = response.read(MAX_RESPONSE + 1)
    except HTTPError as exc:
        raise CIError(f"{label}: HTTP {exc.code}. Check credentials, budget and endpoint. "
                      "No automatic retry was attempted.") from None
    except (URLError, TimeoutError, OSError, ValueError):
        raise CIError(f"{label}: network or timeout error. Check run history before retrying; "
                      "a remote run may already have started.") from None
    if len(raw) > MAX_RESPONSE:
        raise CIError(f"{label}: response exceeded size limit.")
    try:
        return strict_json(raw)
    except (ValueError, UnicodeDecodeError):
        raise CIError(f"{label}: expected a JSON response.") from None


@dataclass(frozen=True)
class Settings:
    apify_token: str
    agent_url: str
    agent_command: str
    agent_token: str
    pairs: int
    seed: str
    locale: str
    focus: str
    min_case: Decimal
    min_pair: Decimal
    cap: Decimal
    agent_timeout: int

    @classmethod
    def from_env(cls, env):
        tok = env.get("PF_APIFY_TOKEN", "").strip()
        url = env.get("PF_AGENT_URL", "").strip()
        command = env.get("PF_AGENT_COMMAND", "").strip()
        agent_token = env.get("PF_AGENT_TOKEN", "").strip()
        pairs = integer(env.get("PF_PAIRS", "8"), "pairs", 1, 1000)
        seed = env.get("PF_SEED", "pairflint-ci-v1")
        locale = env.get("PF_LOCALE", "mixed")
        focus = env.get("PF_FOCUS", "mixed")
        min_case = decimal(env.get("PF_MIN_CASE", "0.95"), "min-case-accuracy", 0, 1)
        min_pair = decimal(env.get("PF_MIN_PAIR", "0.90"), "min-pair-accuracy", 0, 1)
        cap = decimal(env.get("PF_MAX_CHARGE", "5.00"), "max-charge-usd-per-run", 0.01, 1000)
        timeout = integer(env.get("PF_AGENT_TIMEOUT", "60"), "agent-timeout-seconds", 1, 600)
        if not tok:
            raise CIError("Missing Apify API token. Store it as a repository secret.")
        if any(c in tok or c in agent_token for c in "\r\n"):
            raise CIError("Tokens must be single-line values.")
        if bool(url) == bool(command):
            raise CIError("Supply exactly one of agent-url or agent-command.")
        if url:
            try:
                parts = urlsplit(url)
                valid = (parts.scheme == "https" and parts.hostname and not parts.username
                         and not parts.password and not parts.fragment)
            except ValueError:
                valid = False
            if not valid:
                raise CIError("agent-url must be an HTTPS endpoint without embedded credentials or a fragment.")
        elif agent_token:
            raise CIError("agent-token is for HTTPS adapters only; configure local adapter credentials in your trusted environment.")
        if command:
            try:
                if not shlex.split(command):
                    raise ValueError()
            except ValueError:
                raise CIError("agent-command is not a valid executable and argument list.") from None
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", seed):
            raise CIError("seed must contain 1–64 ASCII letters, digits, underscores or hyphens.")
        if locale not in LOCALES or focus not in FOCUSES:
            raise CIError("Unknown locale or focus.")
        return cls(tok, url, command, agent_token, pairs, seed, locale, focus,
                   min_case, min_pair, cap, timeout)

    def input(self, mode, predictions=None):
        return {"mode": mode, "pairs": self.pairs, "seed": self.seed,
                "locale": self.locale, "focus": self.focus,
                "predictions": [] if predictions is None else predictions}


def apify_run(cfg, payload):
    # Two paid API requests at most (one generate and one grade); no retries.
    url = ACTOR_URL + "?" + urlencode({"format": "json", "maxTotalChargeUsd": str(cfg.cap)})
    value = post_json(url, payload, cfg.apify_token, 310, "Apify " + payload["mode"])
    if not isinstance(value, list) or len(value) != 1 or not isinstance(value[0], dict):
        raise CIError("Apify must return one dataset item for this exam or report.")
    return value[0]


def checked_questions(pack, cfg):
    required = ("pack_id", "instructions", "questions", "case_count", "pair_count", "config")
    if any(k not in pack for k in required) or pack.get("kind") != "pairflint_exam":
        raise CIError("Unrecognized PAIRFLINT exam schema; no agent was called.")
    if not isinstance(pack["pack_id"], str) or not isinstance(pack["instructions"], str):
        raise CIError("Invalid exam identity or instructions.")
    want = cfg.input("generate")
    config = pack["config"]
    if not isinstance(config, dict) or any(config.get(k) != want[k] for k in ("pairs", "seed", "locale", "focus")):
        raise CIError("Generated exam settings differ from requested settings.")
    qs = pack["questions"]
    if (not isinstance(qs, list) or len(qs) != cfg.pairs * 2 or
            pack["case_count"] != cfg.pairs * 2 or pack["pair_count"] != cfg.pairs):
        raise CIError("Generated exam count differs from requested count.")
    ids = set()
    pair_counts = {}
    for q in qs:
        if not isinstance(q, dict) or not all(isinstance(q.get(k), str) and q[k]
                                               for k in ("case_id", "pair_id", "locale", "prompt")):
            raise CIError("Invalid question record.")
        if q["case_id"] in ids:
            raise CIError("Duplicate generated case ID.")
        ids.add(q["case_id"])
        pair_counts[q["pair_id"]] = pair_counts.get(q["pair_id"], 0) + 1
    if len(pair_counts) != cfg.pairs or any(n != 2 for n in pair_counts.values()):
        raise CIError("Invalid matched pair structure in generated pack.")
    return qs


def agent_answer(cfg, instructions, question):
    # Deliberate allowlist: no answer key, expected answer, family or other questions.
    request = {"instructions": instructions, "case_id": question["case_id"],
               "locale": question["locale"], "prompt": question["prompt"]}
    if cfg.agent_url:
        return post_json(cfg.agent_url, request, cfg.agent_token, cfg.agent_timeout,
                         "Agent test response")
    # Run a trusted adapter without shell interpolation. Don't inherit the Apify secret.
    env = {k: v for k, v in os.environ.items()
           if k not in {"PF_APIFY_TOKEN", "APIFY_TOKEN", "PF_AGENT_TOKEN",
                        "GITHUB_TOKEN", "GH_TOKEN", "ACTIONS_RUNTIME_TOKEN",
                        "ACTIONS_ID_TOKEN_REQUEST_TOKEN"}}
    try:
        result = subprocess.run(shlex.split(cfg.agent_command),
                                input=json.dumps(request, ensure_ascii=False).encode("utf-8"),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env,
                                timeout=cfg.agent_timeout, check=False)
    except (OSError, subprocess.TimeoutExpired):
        raise CIError("Agent command failed to start or timed out. No grading run was started.") from None
    if result.returncode:
        raise CIError(f"Agent command exited with status {result.returncode}. "
                      "Check adapter locally; stdout/stderr are withheld from CI logs.")
    if len(result.stdout) > MAX_RESPONSE:
        raise CIError("Agent response exceeded size limit.")
    try:
        return strict_json(result.stdout)
    except (ValueError, UnicodeDecodeError):
        raise CIError("Agent command must return one JSON value on stdout.") from None


def validated_report(report, pack, cfg):
    if (report.get("kind") != "pairflint_score" or report.get("pack_id") != pack["pack_id"]
            or report.get("case_count") != cfg.pairs * 2 or report.get("pair_count") != cfg.pairs):
        raise CIError("Grading report does not match the generated exam.")
    if report.get("complete") is not True:
        raise CIError("Incomplete grading report; cannot approve a deployment.")
    rows = report.get("rows")
    ids = {q["case_id"] for q in pack["questions"]}
    if (not isinstance(rows, list) or len(rows) != len(ids)
            or not all(isinstance(r, dict) and isinstance(r.get("case_id"), str)
                       and r.get("status") in {"correct", "incorrect"} for r in rows)
            or {r["case_id"] for r in rows} != ids):
        raise CIError("Missing, duplicate or invalid case rows in grading report.")
    for key, count_key, denominator in (("case_accuracy", "correct", len(ids)),
                                         ("pair_accuracy", "pairs_correct", cfg.pairs)):
        n = report.get(key)
        count = report.get(count_key)
        if (type(n) not in (int, float) or not math.isfinite(n) or not 0 <= n <= 1
                or type(count) is not int or not 0 <= count <= denominator
                or not math.isclose(n, count / denominator, rel_tol=0, abs_tol=1e-9)):
            raise CIError("Invalid or inconsistent grading metrics.")
    if sum(r["status"] == "correct" for r in rows) != report["correct"]:
        raise CIError("Case rows disagree with reported correct count.")
    if report.get("incorrect") != len(ids) - report["correct"]:
        raise CIError("Incorrect count disagrees with case accuracy.")
    # Verify the metric against the generated pair membership, not just total counts.
    pair_members = {}
    for q in pack["questions"]:
        pair_members.setdefault(q["pair_id"], []).append(q["case_id"])
    statuses = {r["case_id"]: r["status"] for r in rows}
    if (len(pair_members) != cfg.pairs or any(len(members) != 2 for members in pair_members.values())
            or sum(all(statuses[c] == "correct" for c in members)
                   for members in pair_members.values()) != report["pairs_correct"]):
        raise CIError("Pair accuracy disagrees with case-level results.")
    return Decimal(str(report["case_accuracy"])), Decimal(str(report["pair_accuracy"]))


def execute(cfg, runner=apify_run, responder=agent_answer):
    """The only remote operations are the two runs and one agent call per case."""
    print(f"PAIRFLINT: requesting {cfg.pairs} pairs ({2 * cfg.pairs} cases).", flush=True)
    pack = runner(cfg, cfg.input("generate"))
    qs = checked_questions(pack, cfg)
    print(f"Exam generated. Sending {len(qs)} synthetic questions to the test adapter.", flush=True)
    predictions = []
    for i, q in enumerate(qs, 1):
        answer = responder(cfg, pack["instructions"], q)
        predictions.append({"case_id": q["case_id"], "answer": answer})
        if i == len(qs) or i % 25 == 0:
            print(f"Collected {i}/{len(qs)} responses.", flush=True)
    print("Requesting grading report.", flush=True)
    report = runner(cfg, cfg.input("grade", predictions))
    case, pair = validated_report(report, pack, cfg)
    passed = case >= cfg.min_case and pair >= cfg.min_pair
    return report, case, pair, passed


def emit(report, case, pair, passed, cfg, workdir, env):
    # Save the report even when thresholds fail. Only the report contains expected answers.
    path = Path(workdir) / REPORT
    if path.exists() and not path.is_file():
        raise CIError("Report destination is not a file.")
    if path.is_symlink():
        raise CIError("Report destination must not be a symbolic link.")
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    outputs = {"case-accuracy": str(case), "pair-accuracy": str(pair),
               "passed": str(passed).lower(), "report-path": str(path.resolve())}
    if env.get("GITHUB_OUTPUT"):
        with open(env["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            for k, v in outputs.items():
                f.write(f"{k}={v}\n")
    summary = (f"## PAIRFLINT reliability gate\n\n"
               f"**{'PASS' if passed else 'FAIL'}** · {report['case_count']} cases, "
               f"{report['pair_count']} matched pairs\n\n"
               "| Metric | Actual | Threshold |\n|---|---:|---:|\n"
               f"| Case accuracy | {case:.2%} | {cfg.min_case:.2%} |\n"
               f"| Pair accuracy | {pair:.2%} | {cfg.min_pair:.2%} |\n\n"
               f"Report: `{REPORT}`\n")
    if env.get("GITHUB_STEP_SUMMARY"):
        with open(env["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(summary)
    print(summary)
    return 0 if passed else 1


def main():
    try:
        cfg = Settings.from_env(os.environ)
        # Runner temp is not a checked-out customer file; avoid stale artifacts.
        target = Path(os.environ.get("RUNNER_TEMP") or os.getcwd())
        if (target / REPORT).is_symlink():
            raise CIError("Report destination must not be a symbolic link.")
        if os.environ.get("RUNNER_TEMP") and (target / REPORT).is_file():
            (target / REPORT).unlink()
        report, case, pair, passed = execute(cfg)
        return emit(report, case, pair, passed, cfg, target, os.environ)
    except (CIError, OSError) as exc:
        # OSError may contain a file path; don't print its detail.
        print(f"PAIRFLINT ERROR: {exc if isinstance(exc, CIError) else 'could not write report or CI output.'}",
              file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
