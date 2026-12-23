# Public repository examples

These are real GitHub repositories previously inspected at pinned commits. The sample reports cover only a selected subset of business functions, using manually curated static source evidence. They are not exhaustive, production assessments or approved insurer disclosures.

| Git repository | Reviewed commit | Sample |
| --- | --- | --- |
| [openai/openai-cs-agents-demo](https://github.com/openai/openai-cs-agents-demo) | [bd7bfca](https://github.com/openai/openai-cs-agents-demo/tree/bd7bfca0f5abf50529370814c3e7c88542011925) | [Markdown](reports/cs-demo-report.md) · [JSON](reports/cs-demo-report.json) |
| [langchain-ai/executive-ai-assistant](https://github.com/langchain-ai/executive-ai-assistant) | [758db71](https://github.com/langchain-ai/executive-ai-assistant/tree/758db7174223da7864feea7c9f8d1aba12923037) | [Markdown](reports/executive-assistant-report.md) · [JSON](reports/executive-assistant-report.json) |

Each Markdown report links its compact signal tables to the evidence register and shared review contexts. The JSON remains the unchanged detailed assessment. To regenerate the Markdown from the checked-in JSON without rescanning or calling a model, run from the project root:

```sh
PYTHONPATH=src python3 tools/render_public_reports.py
```

See the [pilot methodology and critique](../../docs/public-repo-trial.md).

For a shorter underwriting demonstration based on a separate, later provisional four-function API-assisted assessment, see the [executive assistant insurer brief (draft for human review)](reports/executive-assistant-insurer-brief.md). It is not the earlier two-function curated pilot or an approved disclosure package.

## Run the current CLI on real repositories

After [installation](../../README.md#install), register each unrelated product as a separate system. The HTTPS URL triggers an explicit one-time Git clone into a managed local checkout.

```sh
risk-evidence systems init --system example-customer-service \
  --repo https://github.com/openai/openai-cs-agents-demo.git

risk-evidence systems init --system example-executive-assistant \
  --repo https://github.com/langchain-ai/executive-ai-assistant.git
```

Follow the [complete example command walkthrough](../README.md) for all seven stages, reports, history and approved disclosure. Configure an authorized API provider and preferred available model (`gpt-6.1-terra` for the OpenAI examples) **before indexing**. For the initial index:

```sh
SYSTEM=example-customer-service
risk-evidence stage run index --system "$SYSTEM"
risk-evidence stage show index --system "$SYSTEM"
risk-evidence stage validate index --system "$SYSTEM"
```

For model-assisted stages use `stage run STAGE` in API mode or `stage begin STAGE` followed by the harness's analysis. Always inspect, validate and commit each draft before proceeding. [Every example stage and command](../README.md#complete-cli-walkthrough).

The managed clone initially uses the remote's default branch; its current HEAD may differ from the pinned revisions above. To analyze the exact historical commits, use the reproduction checkout commands below and register the local directories. Do not expect identical findings across models or revisions.

## Reproduce the historical pilot reports offline

Clone and pin the inputs first:

```sh
CHECKOUTS="$(mktemp -d)"
git clone https://github.com/openai/openai-cs-agents-demo.git "$CHECKOUTS/cs-demo"
git -C "$CHECKOUTS/cs-demo" checkout --detach bd7bfca0f5abf50529370814c3e7c88542011925
git clone https://github.com/langchain-ai/executive-ai-assistant.git "$CHECKOUTS/executive-assistant"
git -C "$CHECKOUTS/executive-assistant" checkout --detach 758db7174223da7864feea7c9f8d1aba12923037
```

From the Risk Evidence project root, regenerate the selected-function pilot reports into a new external output directory:

```sh
OUTPUT="$(mktemp -d)"
python tools/reproduce_public_pilot.py "$CHECKOUTS" "$OUTPUT"
```

The historical pilot generator verifies the exact clean commit and each cited byte hash/line range. It validates the findings matrix and renders Markdown without calling a model or executing the target. It is **not** the current protocol-2 pipeline. For a new full run at these exact revisions, register local paths instead:

```sh
risk-evidence systems init --system pinned-cs-demo --repo "$CHECKOUTS/cs-demo"
risk-evidence systems init --system pinned-executive-assistant --repo "$CHECKOUTS/executive-assistant"
risk-evidence stage run index --system pinned-cs-demo
risk-evidence stage run index --system pinned-executive-assistant
```
