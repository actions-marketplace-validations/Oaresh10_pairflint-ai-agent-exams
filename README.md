# PAIRFLINT — AI Agent Exams

**Test AI agent reliability before deployment.**

PAIRFLINT generates reproducible, synthetic evaluation packs and grades structured agent responses against exact answer keys. It is designed for developers testing instruction-following, multilingual handling, and regression reliability.

[Try PAIRFLINT on Apify](https://apify.com/oaresh/pairflint-ai-agent-exams)

![Two identical-looking dates have different meanings in US and UK locales](pairflint-demo.png)

## What PAIRFLINT tests

Each matched pair tests whether the agent changes its answer when the meaning changes, or preserves the answer when different formats convey the same meaning.

- Ambiguous dates and equivalent date formats
- Decimal separator differences and equivalent number formats
- Explicit corrections
- Negation
- Exact identifiers, including leading zeros
- Unit conversion

Generate up to **2,000 cases per exam** (1,000 pairs) across **eight test categories** and **five languages**, including English (US and UK locales), German, French, Spanish and Hebrew.

## Quick start

1. Open [PAIRFLINT on Apify](https://apify.com/oaresh/pairflint-ai-agent-exams).
2. In the Actor input, choose JSON and use [sample-input.json](sample-input.json). This example generates eight pairs / 16 cases.
3. Pass only the generated questions and instructions to the agent you want to test. Keep the answer key separate.
4. Collect structured answers in the same format as the predictions in [sample-grade-input.json](sample-grade-input.json).
5. Run the Actor in grade mode using the original seed, locale, focus and pair count. The report contains case-level accuracy, pair-level accuracy and per-case status.

PAIRFLINT does not execute real-world actions or call your AI model automatically. No external AI API is required for test generation or scoring. You supply your agent's responses.

## Sample files

| File | Purpose |
| --- | --- |
| [sample-input.json](sample-input.json) | Reproducible 16-case input |
| [sample-questions.json](sample-questions.json) | Questions and instructions, with no answer key |
| [sample-answer-key.json](sample-answer-key.json) | Reference answers and pair relationships |
| [sample-grade-input.json](sample-grade-input.json) | Simulated responses ready for grading |
| [sample-grading-report.json](sample-grading-report.json) | Actual local engine scoring result for those simulated responses |

The sample intentionally includes two failures: an ignored negation and an identifier mismatch. The grading report correctly records **14/16 correct cases (87.5%)** but only **6/8 fully correct pairs (75%)**. This is a controlled illustration, not a benchmark of a particular AI model. The examples were generated and scored locally; the product on Apify is the hosted version.

### Why pair-level accuracy matters

A model can answer one case correctly while misunderstanding the difference that changes the correct response in its matched case. Counting a pair as correct only when both responses are correct helps expose this kind of reliability failure.

## MCP access

Compatible MCP clients can connect to the PAIRFLINT Actor via Apify's MCP server:

```text
https://mcp.apify.com?tools=oaresh/pairflint-ai-agent-exams
```

Authenticate using your own Apify account, according to your client's instructions. Never share API tokens or credentials in public repositories.

## Try the hosted product or share feedback

- [PAIRFLINT on Apify](https://apify.com/oaresh/pairflint-ai-agent-exams)
- Use the Actor's **Issues** section on Apify for product feedback.

This repository contains public example data and documentation only. The PAIRFLINT generation and grading engine source code is not included.
