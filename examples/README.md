# Examples

## Public agent repositories

| Repository | Selected business functions | Assessment reports |
| --- | --- | --- |
| [OpenAI customer service demo](https://github.com/openai/openai-cs-agents-demo) | Airline FAQ and simulated compensation | [Markdown](public/reports/cs-demo-report.md) · [JSON](public/reports/cs-demo-report.json) |
| [LangChain executive AI assistant](https://github.com/langchain-ai/executive-ai-assistant) | Email reply and calendar invitation | [Markdown](public/reports/executive-assistant-report.md) · [JSON](public/reports/executive-assistant-report.json) |

The reports are bounded static pilots of two selected functions per repository, not current full protocol-2 scans. They contain actual public source citations, pinned revisions and explicit uncertainty. JSON includes the function findings, linked evidence records, system inventory and run context. [Pinned revisions and pilot methodology](public/README.md).

## Complete CLI walkthrough

After [installation](../README.md#install), choose one of the actual public repositories. Unrelated products belong in different systems.

```sh
risk-evidence systems init --system example-customer-service \
  --repo https://github.com/openai/openai-cs-agents-demo.git
risk-evidence systems init --system example-executive-assistant \
  --repo https://github.com/langchain-ai/executive-ai-assistant.git

risk-evidence systems
SYSTEM=example-customer-service
risk-evidence systems repos --system "$SYSTEM" list
```

A clone is local after registration; the index does not implicitly fetch or refresh it. To add another local repository **in the same system**, use `risk-evidence systems repos --system "$SYSTEM" add /absolute/path/to/repo`.

### Configure execution before indexing

For the API route, authorize source transmission and set the provider's API key in the environment or supported `.env` location. List accessible models first; the preferred example model is `gpt-6.1-terra`. If that model is not available to your account, choose one of the listed IDs instead.

```sh
risk-evidence systems models --system "$SYSTEM" --provider openai
risk-evidence systems config --system "$SYSTEM" provider openai
risk-evidence systems config --system "$SYSTEM" model semantic gpt-6.1-terra
```

Later model-assisted stages inherit the previously committed model unless explicitly configured otherwise. Existing runs retain their recorded models: configuration changes require a new index run. In a coding-agent harness, use `stage begin STAGE` and let the harness fill the draft instead of using `stage run STAGE`; the show/validate/commit sequence below remains the same.

### 1. Index

```sh
risk-evidence stage run index --system "$SYSTEM"
risk-evidence stage show index --system "$SYSTEM"
risk-evidence stage validate index --system "$SYSTEM"
# Inspect full file-level details or get machine-readable output:
risk-evidence stage show index --system "$SYSTEM" --details
risk-evidence stage show index --system "$SYSTEM" --format json
```

Indexing automatically records its output. Repeating its run command starts a new incremental run; don't do this in the middle of an assessment.

### 2. Semantic analysis

```sh
risk-evidence stage run semantic --system "$SYSTEM"
risk-evidence stage show semantic --system "$SYSTEM"
risk-evidence stage validate semantic --system "$SYSTEM"
risk-evidence stage commit semantic --system "$SYSTEM"
```

### 3. Discover business functions, agents and workflows

```sh
risk-evidence stage run discover --system "$SYSTEM"
risk-evidence stage show discover --system "$SYSTEM"
risk-evidence stage validate discover --system "$SYSTEM"
risk-evidence stage commit discover --system "$SYSTEM"
```

### 4. Capabilities

```sh
risk-evidence stage run capabilities --system "$SYSTEM"
risk-evidence stage show capabilities --system "$SYSTEM"
risk-evidence stage validate capabilities --system "$SYSTEM"
risk-evidence stage commit capabilities --system "$SYSTEM"
```

### 5. Controls

```sh
risk-evidence stage run controls --system "$SYSTEM"
risk-evidence stage show controls --system "$SYSTEM"
risk-evidence stage validate controls --system "$SYSTEM"
risk-evidence stage commit controls --system "$SYSTEM"
```

### 6. Insurer evidence

```sh
risk-evidence findings signals
risk-evidence stage run evidence --system "$SYSTEM" --debug
risk-evidence stage show evidence --system "$SYSTEM"
risk-evidence stage validate evidence --system "$SYSTEM"
risk-evidence stage commit evidence --system "$SYSTEM"
```

Review each stage before committing. Exit code 2 means valid but incomplete; do not blindly continue past an error or an incomplete stage. If evidence work exhausts its API budget, retry the same invocation with the same run/model (completed batches are checkpointed).

### 7. Seal and generate a report

```sh
risk-evidence seal commit --system "$SYSTEM"
risk-evidence seal show --system "$SYSTEM"
risk-evidence seal validate --system "$SYSTEM"
risk-evidence stage runs --system "$SYSTEM"
# Latest sealed/provisional snapshot by default:
risk-evidence findings report --system "$SYSTEM"
risk-evidence findings report --system "$SYSTEM" --format json
risk-evidence findings gaps --system "$SYSTEM"
```

If gaps cannot be resolved and the operator explicitly accepts a provisional snapshot, use `--allow-partial` on the affected commits and seal. A provisional report is not a complete risk assessment.

### Run history, comparison and evidence inspection

```sh
risk-evidence status --system "$SYSTEM"
risk-evidence stage runs --system "$SYSTEM"
risk-evidence stage runs semantic --system "$SYSTEM"
# Set RUN to an actual historical run ID when selecting an older snapshot:
RUN=REPLACE_WITH_RUN_ID
risk-evidence status --system "$SYSTEM" --run "$RUN"
risk-evidence findings compare --system "$SYSTEM" OLD_RUN_ID "$RUN"
risk-evidence findings evidence --system "$SYSTEM" list
risk-evidence findings evidence --system "$SYSTEM" show --run "$RUN" EVIDENCE_ID
risk-evidence findings evidence --system "$SYSTEM" history EVIDENCE_ID
```

Stage and status commands default to the latest system run. Findings report, gaps, evidence list/show and export preparation default to the newest sealed/provisional snapshot; pin a historical snapshot with `--run RUN_ID`. The stage-specific history lists the same system run IDs.

### Approved disclosure

The report is private. Select specific evidence IDs from the run; never send the whole report automatically.

```sh
risk-evidence findings export --system "$SYSTEM" prepare --run "$RUN" \
  --recipient "Example insurer" --include-evidence EVIDENCE_ID
risk-evidence findings export --system "$SYSTEM" review PACKAGE_ID
# Human operator in an interactive terminal:
risk-evidence findings export --system "$SYSTEM" approve PACKAGE_ID
risk-evidence findings export --system "$SYSTEM" generate PACKAGE_ID
risk-evidence findings export --system "$SYSTEM" history
```

Generated packages remain local. Replace placeholders with actual identifiers from the relevant command.

See the [main README](../README.md) for storage, models, configuration, validation details and other command options. The [sample system configuration](system.example.yaml) shows the model preference for a manually checked-out public repository.
