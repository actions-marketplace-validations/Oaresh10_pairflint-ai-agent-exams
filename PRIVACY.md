# PAIRFLINT GitHub Action — Privacy Notice

Effective date: December 28, 2026

Publisher: PAIRFLINT AI Tools, the publisher of this GitHub integration and the hosted PAIRFLINT AI Agent Exams Actor on Apify.

## Scope and purpose

The Integration supports synthetic AI agent reliability testing. It runs in your own GitHub Actions runner or local environment and connects to the Apify Actor and your chosen test adapter. Its published client code does not include analytics trackers or send telemetry to a separate publisher-operated monitoring endpoint. This notice explains the data flows of the Integration; GitHub, Apify, and any external agent provider have their own applicable terms and privacy practices.

## Information processed and where it goes

| Information | Destination and purpose |
| --- | --- |
| Exam configuration (seed, number of pairs, locale, test category) | Sent to the hosted PAIRFLINT Actor on Apify to create an exam and grade it consistently. |
| Synthetic instructions, case ID, locale and prompt | Sent to your configured test adapter to obtain an AI-generated answer. The client does not send the reference answer key to the adapter. |
| Structured agent responses and original exam configuration | Sent to the hosted PAIRFLINT Actor on Apify for scoring. |
| Apify API token | Used to authenticate requests to Apify, not forwarded to the test adapter by the client. |
| Optional adapter token | Used to authenticate HTTPS requests to your chosen adapter. |
| Exam/grade results and workflow summary | Returned to your runner. The JSON grading report may contain expected answers and is stored by the example workflow as a GitHub Actions artifact. |
| Support communications and available aggregate usage statistics | The publisher may receive information you voluntarily provide when requesting support and may view platform-provided aggregate usage or monetization statistics to maintain the product. Public issues and comments may be visible to anyone. |

The Integration is intended for synthetic scenarios only. Do not include personal data, production records, secrets, or credentials in prompts, answers, seeds, reports, or public support requests. An agent may nevertheless return unexpected data; configure and monitor your isolated test environment accordingly.

## Credentials, access, and storage

Use repository secrets or another approved credential store and trusted runners. The client sends the configured API tokens to their corresponding services through authenticated requests rather than placing tokens in URLs; it does not intentionally print them. Keep reports private when necessary. The example workflow requests 14 days of artifact retention; your actual platform settings and policies apply. Apify run input and output are subject to Apify's storage settings and policies. Configure deletion and retention in your own accounts.

## Sharing and international processing

The Integration uses services you choose for execution, API calls, scoring, and storage. These services may process data in different countries depending on the provider, account, runner, and endpoint configuration. Review their notices and settings before use:

- [GitHub General Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)
- [Apify Privacy Policy](https://docs.apify.com/legal/privacy-policy)
- The privacy and data-processing terms of your chosen test adapter or model provider.

The published Integration contains no feature to sell personal data or use personal data for advertising. Information voluntarily supplied to the publisher for support is used to respond to requests, address issues, and maintain the Integration, and is retained only as reasonably needed for those purposes or legal obligations.

## Questions and privacy requests

The publisher is responsible for the handling of personal information it receives directly. For questions or to request access, correction, deletion, or other rights available under applicable law, contact the publisher using the [GitHub Issues page](https://github.com/Oaresh10/pairflint-ai-agent-exams/issues) or the [PAIRFLINT Actor page](https://apify.com/oaresh/pairflint-ai-agent-exams). If your request involves personal or confidential information, request a private contact method without posting the information in a public issue. For information held by GitHub, Apify, or your agent service, contact the relevant provider. Use the platform settings to manage or delete your own runs, logs, and artifacts.

This notice may be updated when the Integration or its data practices change.
