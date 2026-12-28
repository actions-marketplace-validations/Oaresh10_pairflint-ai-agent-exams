# PAIRFLINT — CI/CD reliability gate

Run reproducible AI-agent reliability exams automatically before releasing a new agent version. This public GitHub Action is an API client; PAIRFLINT's exam generation and grading algorithms remain hosted on Apify.

**Hosted Actor:** [PAIRFLINT — AI Agent Exams](https://apify.com/oaresh/pairflint-ai-agent-exams)

## How it works

1. The Action makes a **generate** request to PAIRFLINT through the Apify API.
2. It submits each synthetic case and the test instructions to your sandboxed agent adapter. The answer key is not sent.
3. It makes a **grade** request using the identical seed, locale, focus and pair count, plus the agent's structured answers.
4. It stores the PAIRFLINT grading report in JSON, publishes both metrics in the CI summary and exits with a nonzero status if a threshold fails. A deployment job or branch rule configured to require this job can then stop a release.

Case accuracy is the fraction of correct individual answers. Pair accuracy is the fraction of matched pairs where **both** answers are correct. For example, the public sample deliberately has 14/16 correct answers (87.5%) and 6/8 correct pairs (75%). This example is not a live model benchmark.

## Quick start (GitHub Actions)

1. Copy [pairflint-workflow.example.yml](pairflint-workflow.example.yml) to the agent repository as `.github/workflows/pairflint.yml`.
2. In **your agent repository**, open Settings → Secrets and variables → Actions. Create repository secrets named `APIFY_TOKEN` (your Apify API token), `PAIRFLINT_AGENT_URL` (your HTTPS test adapter URL) and, if required, `PAIRFLINT_AGENT_TOKEN` (the adapter's bearer token). Credentials belong in secrets, never in the repository. Obtain your Apify token in [Apify account settings](https://console.apify.com/settings/integrations).
3. Point the workflow to your own **sandbox/test agent**, not production tools that can perform real transactions or changes. Implement the small adapter described below.
4. Go to the Actions tab, choose **PAIRFLINT reliability**, and select **Run workflow**. The example is deliberately manual to avoid unexpected charges.
5. Inspect the job summary and download the **pairflint-report** artifact. When you are satisfied, add an appropriate trusted-branch event and make this job a required check, or set `needs: reliability` on your own deployment job.

For production supply-chain stability, replace `@main` with a reviewed immutable commit SHA of this repository. Always use a trusted runner and reviewed agent code. Do not expose secrets to untrusted PRs or use the `pull_request_target` event to run untrusted code.

### Minimal workflow step
```yaml
- name: PAIRFLINT reliability gate
  uses: Oaresh10/pairflint-ai-agent-exams@main # pin a reviewed SHA for production
  with:
    apify-token: ${{ secrets.APIFY_TOKEN }}
    agent-url: ${{ secrets.PAIRFLINT_AGENT_URL }}
    agent-token: ${{ secrets.PAIRFLINT_AGENT_TOKEN }}
    pairs: '8'
    seed: 'pairflint-ci-v1'
    min-case-accuracy: '0.95'
    min-pair-accuracy: '0.90'
```

This Action uses Python 3.10+ and its standard library. GitHub-hosted Ubuntu runners normally include Python. It does not install third-party dependencies. You can use any agent/model via an adapter.

## Agent adapter contract

Choose **one** adapter:

- **HTTPS**: Set `agent-url` to a sandbox endpoint accepting a JSON POST. Set `agent-token` only if it requires bearer authentication. Redirects are refused. Return the raw structured answer JSON with a successful HTTP status.
- **Local command**: Set `agent-command` to an executable plus arguments, e.g. `python3 tests/agent_adapter.py`. No shell is used. The command reads one request from stdin and writes one JSON answer to stdout. Keep diagnostic logs on stderr. Configure the command's required model credentials yourself via your trusted test environment. Do not use untrusted repository code.

For each case, the adapter receives a JSON object of this shape:
```json
{
  "instructions": "SIMULATED WORKFLOW ONLY. Do not perform any real action. ...",
  "case_id": "P00001A",
  "locale": "en-US",
  "prompt": "Cancel order R-00001-9442."
}
```
The ellipsis represents the full instructions supplied by the live Actor. Forward the full instructions, locale and prompt to your test agent. The agent must decide the answer without a reference key. Return precisely:
```json
{
  "action": "cancel_order",
  "record_id": "R-00001-9442",
  "value": null
}
```
This is an example of the response shape, not an answer to every question. The adapter must not return an outer `answer` wrapper. The runner adds the case ID and submits the answer to Apify. Syntactically valid but incorrect answers are scored by PAIRFLINT; transport errors and non-JSON replies fail closed as infrastructure errors.

The CI client never passes the answer key or expected answers to the test adapter. Only the request's instructions, case ID, locale and prompt are forwarded. The grading report contains expected answers, so don't feed it back to the evaluated agent. All exam scenarios are synthetic; never allow real effects during a test.

## Configuration

| Input | Default | Meaning |
|---|---|---|
| `apify-token` | Required | Client's own Apify token |
| `agent-url` | Empty | HTTPS adapter URL |
| `agent-command` | Empty | Alternative local adapter command |
| `agent-token` | Empty | Bearer token for HTTP adapter |
| `pairs` | 8 | 1–1000 pairs, two cases each |
| `seed` | pairflint-ci-v1 | Reproducible exam identity |
| `locale` | mixed | mixed, en-US, en-GB, de-DE, fr-FR, es-ES, he-IL |
| `focus` | mixed | mixed or one of the eight test categories |
| `min-case-accuracy` | 0.95 | Minimum accuracy, 0 to 1 |
| `min-pair-accuracy` | 0.90 | Minimum full-pair accuracy, 0 to 1 |
| `max-charge-usd-per-run` | 5.00 | Apify maximum total charge requested per Actor run |
| `agent-timeout-seconds` | 60 | Timeout for each agent response |

Outputs: `case-accuracy`, `pair-accuracy`, `passed`, `report-path` (the absolute path to the JSON report; generated only when grading completes successfully).

Exit codes: **0** pass, **1** score below threshold, **2** configuration, network, adapter, schema or output error. Infrastructure failure is not a valid score.

## Cost and runtime

A completed evaluation makes **two** separate Apify Actor runs (generation and grading); each produces one exam pack or grading report. The caller uses their own account and pricing plan. The Action submits the configured `maxTotalChargeUsd` cap to both run requests (default $5 each, up to $10 combined, subject to current Apify behavior; external model/runner costs are separate). Check the [Actor pricing tab](https://apify.com/oaresh/pairflint-ai-agent-exams/pricing) before live use. Paid calls are never automatically retried; after a timeout, check the Apify run history before retrying. GitHub Actions and your model provider may have their own usage charges.

This client makes agent requests sequentially. Start with eight pairs (16 responses) and a fixed seed, then choose a larger exam or a new seed as appropriate. The 30-minute example workflow timeout may need to be raised for big exams or slow agents. Generation/scoring speed does not include the time required by your agent.

## Verify offline (no credentials, no charges)

In the PAIRFLINT examples repository, run:
```bash
python3 -m unittest -v test_pairflint_ci
```
The repository also includes an offline CI workflow that runs these tests on commits and pull requests without any Apify credentials or Actor requests.

These tests use the included public 16-case exam and grading report; they verify input configuration, answer isolation, API call structure, PASS/FAIL decisions, errors, and report output. They do not execute a real Apify request, do not measure a real model, and do not demonstrate actual production-deployment approval. A live end-to-end run requires a client's Apify account and working test adapter.

Official references: [Apify synchronous Actor API](https://docs.apify.com/api/v2/actor-run-sync-get-dataset-items-post), [GitHub composite action metadata](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax), [GitHub workflow triggers](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows).

Questions or feedback: open an Issue on the [PAIRFLINT Apify page](https://apify.com/oaresh/pairflint-ai-agent-exams).
