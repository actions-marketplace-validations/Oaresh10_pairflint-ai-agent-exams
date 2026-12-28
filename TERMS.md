# PAIRFLINT GitHub Action — End User License Agreement and Terms of Use

Effective date: December 28, 2026

Publisher: PAIRFLINT AI Tools, the publisher of the PAIRFLINT GitHub integration and the hosted PAIRFLINT AI Agent Exams Actor on Apify.

## 1. Scope

These terms govern use of the PAIRFLINT GitHub Action and its example integration code (the "Integration"). The Integration is a client that calls the hosted PAIRFLINT Actor and a test adapter you configure. It is not the hosted exam generation or scoring engine. Your use of GitHub, Apify, and your selected model or adapter provider remains subject to their respective terms.

By using the Integration, you agree to these terms to the extent permitted by applicable law.

## 2. Permission to use

The publisher grants you a non-exclusive, royalty-free permission to install, run, copy, and adapt the Integration as reasonably necessary to test AI systems that you own or are authorized to test, including in your internal commercial development and CI/CD workflows. This permission does not grant access to, ownership of, or rights to reproduce the hosted PAIRFLINT engine, proprietary algorithms, or publisher trademarks. Any rights you have under GitHub's applicable terms or mandatory law remain unaffected. All other rights are reserved.

## 3. Costs and third-party services

No separate license fee is charged for use of this Integration. Running exams and grading reports through Apify may incur charges under your own Apify account; the agent provider, runner, and other services may also incur charges. Consult provider pricing and configure budgets and workflow triggers before running. A completed evaluation ordinarily requests two Actor runs. The Integration allows a per-run Apify charge cap; any external agent or runner costs are separate. The example workflow is manually triggered by default.

## 4. Responsible use and limitations

- Use only authorized, isolated test systems and synthetic test data. Do not transmit passwords, secrets, personal records, or production customer data as test answers or prompts.
- Store credentials securely and restrict access to your CI runner and reports. Never include credentials in public repositories or feedback.
- PAIRFLINT generates template-based synthetic cases and evaluates structured answers. Your external AI system generates the responses being tested. It may generate incorrect, unexpected, or inappropriate content.
- Scores are limited evaluation signals, not guarantees of intelligence, safety, legal compliance, production readiness, or fitness for a specific use. Use human review and other relevant tests before releasing systems. You are responsible for release decisions and for disabling all real-world actions in your test environment.
- Comply with applicable laws, third-party rights, and the terms and technical limits of the connected services. Do not use the Integration for unlawful access, abuse, malicious activity, or unauthorized data collection.

## 5. Support and feedback

Report defects, incorrect outputs, security concerns, or documentation problems via the [GitHub Issues page](https://github.com/Oaresh10/pairflint-ai-agent-exams/issues) or the hosted Actor's [Apify page](https://apify.com/oaresh/pairflint-ai-agent-exams). Do not include confidential or personal information in public issues. If a matter is sensitive, request a private contact method without posting its details. You may also use GitHub's own reporting channels for Marketplace concerns. See the [CI/CD guide](CI-CD.md) for setup and intended use.

## 6. Availability, warranties, and liability

The Integration is provided as available and without warranties to the extent permitted by applicable law. The publisher does not promise uninterrupted service or error-free operation, and cannot control GitHub, Apify, your agent, or other third-party providers. To the extent permitted by law, the publisher is not responsible for indirect losses or for provider charges or release decisions arising from your use of the Integration. Nothing in these terms excludes or restricts any liability or rights that cannot lawfully be excluded or restricted.

## 7. Privacy and changes

See [Privacy Notice](PRIVACY.md) for information about data flows. The publisher may publish updated terms with future releases. The terms applicable to your version remain available in the repository history. Stop using versions or services whose terms you do not accept.
