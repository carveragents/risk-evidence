# Public repository examples

The four packages below are provisional source-only assessments produced by the light, flow-first API pipeline. No target code or tests were executed by the scanner. They are not complete assessments, human-verified findings, production attestations or underwriting decisions.

| Public repository | Pinned commit | Functions / workflows | Observations / requests | Package |
| --- | --- | ---: | ---: | --- |
| [Airline customer service](https://github.com/openai/openai-cs-agents-demo) | [7115e7e](https://github.com/openai/openai-cs-agents-demo/tree/7115e7e47a342d98364ff03141e4f1638c9568ef) | 4 / 5 | 11 / 14 | [HTML](reports/airline-risk/index.html) · [Brief](reports/airline-risk/brief.md) · [Review](reports/airline-risk/review.md) · [JSON](reports/airline-risk/assessment.json) · [Requests](reports/airline-risk/information-request.md) · [Manifest](reports/airline-risk/manifest.json) · [Package README](reports/airline-risk/README.md) |
| [Executive assistant](https://github.com/langchain-ai/executive-ai-assistant) | [758db71](https://github.com/langchain-ai/executive-ai-assistant/tree/758db7174223da7864feea7c9f8d1aba12923037) | 4 / 4 | 11 / 14 | [HTML](reports/executive-risk/index.html) · [Brief](reports/executive-risk/brief.md) · [Review](reports/executive-risk/review.md) · [JSON](reports/executive-risk/assessment.json) · [Requests](reports/executive-risk/information-request.md) · [Manifest](reports/executive-risk/manifest.json) · [Package README](reports/executive-risk/README.md) |
| [Trading agent](https://github.com/isianioui/Alpaca-AI-Trading-Agent) | [312f490](https://github.com/isianioui/Alpaca-AI-Trading-Agent/tree/312f490eaa0b1b6cf2ee902c7f36971618eb205a) | 5 / 5 | 12 / 15 | [HTML](reports/trading-risk/index.html) · [Brief](reports/trading-risk/brief.md) · [Review](reports/trading-risk/review.md) · [JSON](reports/trading-risk/assessment.json) · [Requests](reports/trading-risk/information-request.md) · [Manifest](reports/trading-risk/manifest.json) · [Package README](reports/trading-risk/README.md) |
| [CRM / deal flow](https://github.com/bobaoxu2001/dealflow-ai-agent) | [08d73b2](https://github.com/bobaoxu2001/dealflow-ai-agent/tree/08d73b26bc71b33561c76451b7758c7ce1d3059f) | 4 / 3 | 12 / 15 | [HTML](reports/crm-risk/index.html) · [Brief](reports/crm-risk/brief.md) · [Review](reports/crm-risk/review.md) · [JSON](reports/crm-risk/assessment.json) · [Requests](reports/crm-risk/information-request.md) · [Manifest](reports/crm-risk/manifest.json) · [Package README](reports/crm-risk/README.md) |

## How to read a package

Start with its README and underwriting brief. The brief describes business functions, workflows, capabilities, controls, selected source observations and confidence. The information request identifies deployment and business-context evidence needed to refine the assessment. Each package has matching JSON, schemas and a manifest recording revision, method, coverage and hashes.

Packages can have different contents depending on when and how they were exported. A reviewed export can include:

| Output | Purpose |
| --- | --- |
| `README.md` | Package scope, provenance and where to start. |
| `brief.md` | Workflow-oriented insurer brief, with selected risks and controls. |
| `assessment.json` and `underwriting-brief.schema.json` | Structured brief, including the `risks` array, evidence references and workflow relationships, with its schema. |
| `information-request.md`, `information-request.json` and `information-request.schema.json` | Questions and requested evidence for deployment and business context, in readable and structured forms. |
| `review.md` and `review.json` | Optional model-assisted source review, proposed corrections and human-review questions. These are not independently verified findings. |
| `index.html` | Optional self-contained offline view of the brief, review and information requests. |
| `reconciled-assessment.json` and `reconciled-assessment.schema.json` | Optional claim-level links to review items, evidence IDs and source pages, with the corresponding schema. |
| `manifest.json` and `manifest.schema.json` | Package metadata and file hashes, with the manifest schema. |

The automated reviewer reads source and records its opinion in `review.json`. In the traceability output, `source_review_status: not_reviewed` means that the **separate reconciliation re-check** has not been performed; it does not mean that the automated reviewer did not read source. `human_review` is a recommendation, not a record of completed human review. Evidence entity links and references to pages read do not by themselves prove a claim.

The working-tree alignment and scan limitations are recorded in each manifest. Counts describe recorded scope and selected observations, not independent verification or completeness. No private registry, raw execution logs or source excerpts are included.

## Reproduce or refresh

Follow the [complete CLI walkthrough](../README.md) to register, scan, inspect and export these repositories. For a fresh analysis at the exact pinned revision, clone and detach at that commit before registering the local checkout; a URL registration alone checks out current HEAD. For example:

```sh
CHECKOUTS="$(mktemp -d)"
git clone https://github.com/openai/openai-cs-agents-demo.git "$CHECKOUTS/airline-risk"
git -C "$CHECKOUTS/airline-risk" checkout --detach 7115e7e47a342d98364ff03141e4f1638c9568ef
risk-evidence systems init --system pinned-airline-risk --repo "$CHECKOUTS/airline-risk"
git clone https://github.com/langchain-ai/executive-ai-assistant.git "$CHECKOUTS/executive-risk"
git -C "$CHECKOUTS/executive-risk" checkout --detach 758db7174223da7864feea7c9f8d1aba12923037
risk-evidence systems init --system pinned-executive-risk --repo "$CHECKOUTS/executive-risk"
git clone https://github.com/isianioui/Alpaca-AI-Trading-Agent.git "$CHECKOUTS/trading-risk"
git -C "$CHECKOUTS/trading-risk" checkout --detach 312f490eaa0b1b6cf2ee902c7f36971618eb205a
risk-evidence systems init --system pinned-trading-risk --repo "$CHECKOUTS/trading-risk"
git clone https://github.com/bobaoxu2001/dealflow-ai-agent.git "$CHECKOUTS/crm-risk"
git -C "$CHECKOUTS/crm-risk" checkout --detach 08d73b26bc71b33561c76451b7758c7ce1d3059f
risk-evidence systems init --system pinned-crm-risk --repo "$CHECKOUTS/crm-risk"

risk-evidence scan --system pinned-airline-risk --profile light \
  --provider openai --model gpt-6.1-terra --allow-partial
```

Repeat the scan for other pinned systems if desired. The model must be accessible to your provider account. New scans may differ even at the same commit; the example bundles retain the actual recorded run. To regenerate selected export files from existing accepted snapshots, use the [refresh commands](../README.md#refresh-the-four-public-packages). A standard export needs no API call; adding `--automated-review` makes paid API calls.

## Historical methodology

The older two-function curated pilot reports have been replaced by these four current-format packages. Their methodology and limitations remain documented in the [historical public repository trial](../../docs/public-repo-trial.md).
