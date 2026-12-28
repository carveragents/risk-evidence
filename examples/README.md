# Examples

## Current public assessment packages

Four provisional, flow-first source assessments of real public agent repositories. Each package includes the insurer brief, structured assessment, targeted information requests, their schemas and a provenance/checksum manifest. These are machine-generated source observations, not underwriting decisions or production-control attestations.

| System / repository | Focus | Functions / workflows | Observations / requests | Package |
| --- | --- | ---: | ---: | --- |
| [Airline customer service](https://github.com/openai/openai-cs-agents-demo) | FAQ, booking and simulated compensation | 4 / 5 | 11 / 14 | [Brief](public/reports/airline-risk/brief.md) · [JSON](public/reports/airline-risk/assessment.json) · [Requests](public/reports/airline-risk/information-request.md) · [Package](public/reports/airline-risk/README.md) |
| [Executive assistant](https://github.com/langchain-ai/executive-ai-assistant) | Email triage/replies, scheduling and preference learning | 4 / 4 | 10 / 13 | [Brief](public/reports/executive-risk/brief.md) · [JSON](public/reports/executive-risk/assessment.json) · [Requests](public/reports/executive-risk/information-request.md) · [Package](public/reports/executive-risk/README.md) |
| [Trading agent](https://github.com/isianioui/Alpaca-AI-Trading-Agent) | Stock/options orders, position exits and simulation | 5 / 4 | 12 / 15 | [Brief](public/reports/trading-risk/brief.md) · [JSON](public/reports/trading-risk/assessment.json) · [Requests](public/reports/trading-risk/information-request.md) · [Package](public/reports/trading-risk/README.md) |
| [CRM / deal flow](https://github.com/bobaoxu2001/dealflow-ai-agent) | Customer context, opportunity analysis, CRM updates and retrieval | 4 / 3 | 12 / 15 | [Brief](public/reports/crm-risk/brief.md) · [JSON](public/reports/crm-risk/assessment.json) · [Requests](public/reports/crm-risk/information-request.md) · [Package](public/reports/crm-risk/README.md) |

[Reviewed revisions and reproduction instructions](public/README.md). Counts describe recorded business jobs, workflow links and selected observations; they do not measure control effectiveness or risk severity.

## Fast path: two commands per repository

After [installation](../README.md#install), configure an authorized provider key (environment or `.env`) and select a model available to your account. Register only systems that do not already exist. Each repository is an independent system.

```sh
risk-evidence systems init --system airline-risk --repo https://github.com/openai/openai-cs-agents-demo.git
risk-evidence systems init --system executive-risk --repo https://github.com/langchain-ai/executive-ai-assistant.git
risk-evidence systems init --system trading-risk --repo https://github.com/isianioui/Alpaca-AI-Trading-Agent.git
risk-evidence systems init --system crm-risk --repo https://github.com/bobaoxu2001/dealflow-ai-agent.git

for SYSTEM in airline-risk executive-risk trading-risk crm-risk; do
  (
    risk-evidence scan --system "$SYSTEM" --profile light \
      --provider openai --model gpt-6.1-terra \
      --max-requests 35 --max-input-chars 6000000 --allow-partial
  )
done
```

The light profile identifies material flow risks and maps potentially relevant criteria rather than assessing every clause. The scan commits structurally validated API drafts, seals the snapshot, and publishes the private canonical assessment plus execution logs. Exit code 2 means valid but provisional, not a failed scan; exit code 1 signals an error. A fresh scan uses the current checkout, which may differ from the pinned example revision. Neither automatic commit nor seal is human review. For a stopped open run, resume with `scan --system ID --run RUN_ID --allow-partial`. For an interactive run, see the walkthrough below.

### Inspect and refine the current assessment

```sh
risk-evidence assessment show --system airline-risk
risk-evidence assessment report --system executive-risk --format markdown
risk-evidence assessment requests --system airline-risk --scope deployment --format json
risk-evidence assessment requests --system airline-risk --scope business --format json
risk-evidence assessment logs --system airline-risk
risk-evidence assessment validate --system airline-risk
risk-evidence assessment template --system airline-risk --question QUESTION_ID --finding FINDING_ID --format json > intake.json
# Edit the template with a real attributed answer and any local attachment/anchor.
risk-evidence assessment refine --system airline-risk --input intake.json
risk-evidence assessment history --system airline-risk
```

The checked-in packages are selected source-scope summaries, not full private assessment bundles. A fresh scan or `assessment build` from an accepted snapshot produces the canonical scoped assessment. Do not include private runtime evidence, supplemental answers or execution logs in public examples. See the [intake contract](../README.md#review-and-progressively-refine-the-assessment) for contextual refinement.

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
risk-evidence systems config --system "$SYSTEM" model default gpt-6.1-terra
```

All model-assisted stages inherit the configured default model unless explicitly overridden. If no model is configured, later stages can inherit the previously committed model for the same provider. Existing runs retain their recorded models: configuration changes require a new index run. In a coding-agent harness, use `stage begin STAGE` and let the harness fill the draft instead of using `stage run STAGE`; the show/validate/commit sequence below remains the same.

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

### Local disclosure

The report is private. Export the selected underwriting brief locally without approval:

```sh
risk-evidence findings export --system "$SYSTEM" direct --run "$RUN" \
  --brief --recipient "Example insurer" --include-source-locations \
  --output "./risk-evidence-output/$SYSTEM.zip"
```

This creates an explicitly unreviewed ZIP and prints the absolute path. Inspect it, then unpack into `examples/public/reports/<system>/` if suitable for public sharing. Keep the internal README, assessment, information requests, schemas and package manifest together. For optional interactive approval of selected evidence instead, use:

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

Preview the concise underwriting summary with `risk-evidence assessment brief --system airline-risk` (add `--format json` for machine-readable output). Follow the main [README disclosure workflow](../README.md#share-a-brief-with-an-insurer-no-additional-model-calls) before sharing.

## Refresh the four public packages

Use the latest accepted snapshots without another scan or API call. A timestamped output directory preserves earlier ZIPs.

```sh
OUTPUT="./risk-evidence-output/$(date +%Y%m%d-%H%M%S)"
for SYSTEM in airline-risk executive-risk trading-risk crm-risk; do
  risk-evidence findings export --system "$SYSTEM" direct --brief \
    --recipient "Insurance firm" --include-source-locations \
    --output "$OUTPUT/$SYSTEM.zip"
done
```

After inspecting the packages and confirming they contain only information intended for public sharing, extract their files per system:

```sh
for SYSTEM in airline-risk executive-risk trading-risk crm-risk; do
  DEST="examples/public/reports/$SYSTEM"
  mkdir -p "$DEST"
  unzip -o "$OUTPUT/$SYSTEM.zip" -d "$DEST"
done
```

`unzip -o` replaces matching example files but does not remove files from an older package. When formats differ, move the old directory aside and extract into an empty directory so no stale files are left behind. Keep each package intact so its manifest checksums remain valid. Review any changed counts or source revisions and update both READMEs. The direct ZIP explicitly records that human review has not been performed; the optional approval workflow is not required for this local export. For the available output types and their meanings, see [How to read a package](public/README.md#how-to-read-a-package).

A healthcare source scan is a possible additional demonstration, but no healthcare package is currently included here.
