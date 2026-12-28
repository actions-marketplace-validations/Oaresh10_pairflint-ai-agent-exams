# PAIRFLINT — AI Agent Exams

**Test AI agent reliability before deployment.**

PAIRFLINT generates reproducible, synthetic evaluation packs and grades structured agent responses against exact answer keys. It is designed for instruction-following, multilingual testing, and regression reliability.

[Try PAIRFLINT on Apify](https://apify.com/oaresh/pairflint-ai-agent-exams)

![PAIRFLINT](pairflint-demo.png)

## GitHub Actions and CI/CD integration

Automatically test AI agent reliability before deployment.

- Generate up to 2,000 test cases per evaluation.
- Connect your AI agent through an HTTPS or local test adapter.
- Define minimum case accuracy and pair accuracy.
- Fail CI when reliability thresholds are not met.
- Export structured JSON grading reports.
- Run reproducible regression exams using fixed seeds.

[CI/CD setup guide](CI-CD.md) | [Example workflow](pairflint-workflow.example.yml)

The integration has passed its offline GitHub Actions tests. Live evaluations require an Apify account and a configured agent adapter.

## What PAIRFLINT tests

- Ambiguous dates and equivalent date formats
- Decimal separator differences and equivalent number formats
- Explicit corrections
- Negation
- Exact identifiers, including leading zeros
- Unit conversion

Generate up to **2,000 cases per exam** across **eight test categories** and **five languages**, including English, German, French, Spanish and Hebrew.

## Quick start

1. Open [PAIRFLINT on Apify](https://apify.com/oaresh/pairflint-ai-agent-exams).
2. Use [sample-input.json](sample-input.json) to generate an exam.
3. Send the questions and instructions to your AI agent, keeping the answer key separate.
4. Collect structured responses.
5. Submit the responses in grade mode using the original exam settings.

PAIRFLINT does not execute real-world actions or invoke external AI models itself.

## Sample files

| File | Purpose |
| --- | --- |
| [sample-input.json](sample-input.json) | Reproducible exam input |
| [sample-questions.json](sample-questions.json) | Questions and instructions |
| [sample-answer-key.json](sample-answer-key.json) | Reference answers |
| [sample-grade-input.json](sample-grade-input.json) | Simulated responses |
| [sample-grading-report.json](sample-grading-report.json) | Example grading report |

The controlled example records 87.5% case accuracy and 75% pair accuracy. It is not a benchmark of a particular AI model.

## MCP access

Compatible MCP clients can connect to PAIRFLINT using:

```text
https://mcp.apify.com?tools=oaresh/pairflint-ai-agent-exams
```

Authenticate with your own Apify account. Never share API tokens or credentials publicly.

## Hosted product and feedback

- [PAIRFLINT on Apify](https://apify.com/oaresh/pairflint-ai-agent-exams)
- [CI/CD integration guide](CI-CD.md)

This repository contains public documentation, examples and integration code. The proprietary PAIRFLINT generation and grading engine is not included.
