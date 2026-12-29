# Public repository examples

The four packages below are provisional source-only assessments produced by the light, flow-first API pipeline. No target code or tests were executed by the scanner. They are not complete assessments, human-verified findings, production attestations or underwriting decisions.

| Public repository | Pinned commit | Functions / workflows | Risks / requests | Controls / assessed links / unassessed links | Test objectives | Package |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| [Airline customer service](https://github.com/openai/openai-cs-agents-demo) | [7115e7e](https://github.com/openai/openai-cs-agents-demo/tree/7115e7e47a342d98364ff03141e4f1638c9568ef) | 4 / 5 | 9 / 16 | 13 / 16 / 1 | 4 | [Brief](reports/airline-risk/brief.md) · [JSON](reports/airline-risk/assessment.json) · [Test objectives](reports/airline-risk/test-objectives.json) · [Requests](reports/airline-risk/information-request.md) · [Manifest](reports/airline-risk/manifest.json) · [Package README](reports/airline-risk/README.md) |
| [Executive assistant](https://github.com/langchain-ai/executive-ai-assistant) | [758db71](https://github.com/langchain-ai/executive-ai-assistant/tree/758db7174223da7864feea7c9f8d1aba12923037) | 4 / 4 | 10 / 17 | 14 / 18 / 0 | 18 | [Brief](reports/executive-risk/brief.md) · [JSON](reports/executive-risk/assessment.json) · [Test objectives](reports/executive-risk/test-objectives.json) · [Requests](reports/executive-risk/information-request.md) · [Manifest](reports/executive-risk/manifest.json) · [Package README](reports/executive-risk/README.md) |
| [Trading agent](https://github.com/isianioui/Alpaca-AI-Trading-Agent) | [312f490](https://github.com/isianioui/Alpaca-AI-Trading-Agent/tree/312f490eaa0b1b6cf2ee902c7f36971618eb205a) | 5 / 5 | 12 / 19 | 14 / 29 / 0 | 6 | [Brief](reports/trading-risk/brief.md) · [JSON](reports/trading-risk/assessment.json) · [Test objectives](reports/trading-risk/test-objectives.json) · [Requests](reports/trading-risk/information-request.md) · [Manifest](reports/trading-risk/manifest.json) · [Package README](reports/trading-risk/README.md) |
| [CRM / deal flow](https://github.com/bobaoxu2001/dealflow-ai-agent) | [08d73b2](https://github.com/bobaoxu2001/dealflow-ai-agent/tree/08d73b26bc71b33561c76451b7758c7ce1d3059f) | 4 / 3 | 11 / 18 | 14 / 25 / 1 | 10 | [Brief](reports/crm-risk/brief.md) · [JSON](reports/crm-risk/assessment.json) · [Test objectives](reports/crm-risk/test-objectives.json) · [Requests](reports/crm-risk/information-request.md) · [Manifest](reports/crm-risk/manifest.json) · [Package README](reports/crm-risk/README.md) |

The **Control assessment by risk** section in each brief shows where a safeguard applies, what it can prevent or detect, and which conditions remain uncertain. One control can govern multiple actions. An unassessed link has no action-specific judgment. These counts do not measure effectiveness.

## How to read a package

Start with its README and underwriting brief. The brief describes business functions, workflows, capabilities, controls, selected source observations and confidence. The information request identifies deployment and business-context evidence needed to refine the assessment. Each package has matching JSON, schemas and a manifest recording revision, method, coverage and hashes.

Packages can have different contents depending on when and how they were exported. The current packages contain:

| Output | Purpose |
| --- | --- |
| `README.md` | Package scope, provenance and where to start. |
| `ontology.md` | Explore the hierarchy, definitions, ambiguous boundaries and links to assessment nodes. |
| `ontology.json` and `ontology.schema.json` | Inspect the graph, evidence references and discovery mapping for the version used by the scan. |
| `brief.md` | Workflow-oriented insurer brief, with selected risks and controls. |
| `assessment.json` and `underwriting-brief.schema.json` | Structured brief, including the `risks` array, evidence references and workflow relationships, with its schema. |
| `information-request.md`, `information-request.json` and `information-request.schema.json` | Questions and requested evidence for deployment and business context, in readable and structured forms. |
| `test-objectives.json` and `test-objectives.schema.json` | Candidate objectives and their schema for Testgap; neither test cases nor evidence of passing tests. |
| `manifest.json` and `manifest.schema.json` | Package metadata and file hashes, with the manifest schema. |

These are basic exports; they do not contain an automated source review, offline HTML view, or reconciled assessment. An export made with `--automated-review` can include those files, but its model-assisted findings are not independently verified.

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
