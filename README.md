# Risk Evidence

Local technical evidence collection for insurance underwriting of AI systems. It documents evidence **per business function**, linking agents, applications, workflows, capabilities and controls to source evidence. It does not calculate risk scores, determine insurability, or certify compliance.

**Version 0.6.1 · Flow-first assessment preview.** Run the deterministic CLI with a coding-agent harness (Codex, Claude Code, etc.) or explicitly use the OpenAI/OpenRouter API for model-assisted stages. The incremental index, staged validation, three-scope assessment bundle, attributed contextual refinements, historical queries and local summary export (optional approval workflow) are implemented. See [known limitations and remaining work](TODO.md).

**Assessment architecture:** [Baseline assessment v2 and output contract](docs/assessment-v2.md) describes the three scopes, current portable schema 2.0 and remaining design work, including materiality-driven collection and headless/scheduled execution. New automated scans use a bounded flow-first risk pass by default. The legacy exhaustive matrix remains an explicit comparison/debug mode; its results are not interchangeable with the light profile.

## Pipeline overview

Every run starts with indexing. The CLI enforces the stage order; the model-assisted stages cannot consume uncommitted upstream drafts.

```mermaid
flowchart TB
  source["REGISTER SYSTEM<br/>Local repositories or Git URLs"]
  index["1 · INDEX<br/>Files, hashes, structural candidates"]
  semantic["2 · SEMANTIC<br/>Meaning of code, docs, tests and config"]
  ontology["SCAN · ONTOLOGY<br/>Reuse system vocabulary or extract a draft"]
  discover["3 · DISCOVER<br/>Business functions, agents and workflows"]
  capabilities["4 · CAPABILITIES<br/>Actions, autonomy and effects"]
  controls["5 · CONTROLS<br/>Enforcement, limits and protected scope"]
  evidence["6 · RISK CONTEXT<br/>Material flows → risks → triggered criteria"]
  seal["7 · SEAL<br/>Accepted, hash-checked snapshot"]
  assessment["ISOLATED CODEBASE<br/>Portable assessment + questions + execution logs"]
  context["OPTIONAL CONTEXT<br/>Deployment and business documents, Q&A, reviews"]
  refinement["REFINED ASSESSMENT<br/>Attributed claims + parent-linked revision"]
  internal["INTERNAL REVIEW<br/>Reports · gaps · run comparison"]
  disclosure["LOCAL DISCLOSURE<br/>Select brief/evidence → direct or reviewed export"]

  source --> index --> semantic --> ontology --> discover --> capabilities --> controls --> evidence --> seal
  seal --> assessment --> internal
  assessment --> refinement
  context --> refinement
  seal --> disclosure

  classDef local fill:#e6edf7,stroke:#50678c,color:#172c4c,stroke-width:1.5px
  classDef assisted fill:#e8f3f1,stroke:#398476,color:#164a43,stroke-width:1.5px
  classDef review fill:#fff1d9,stroke:#ad7829,color:#583b11,stroke-width:1.5px
  class source,index,seal,assessment,refinement local
  class semantic,discover,capabilities,controls,evidence assisted
  class internal,disclosure,context review
```

**Blue:** deterministic CLI · **Green:** model-assisted analysis · **Amber:** review and disclosure.

Each model-assisted stage has an explicit acceptance gate:

```mermaid
flowchart LR
  draft["Generate draft<br/>Harness or API"] --> review["Show and inspect"]
  review --> validate{"Validate"}
  validate -->|"Pass + operator accepts"| commit["Commit"]
  validate -->|"Gaps or errors"| retry["Investigate / retry"]
  retry --> review
  commit --> next["Next stage"]
```

The CLI does not proceed past uncommitted prerequisites. Index and seal run locally without a model. JSON/JSONL files are the canonical outputs; the table and Markdown views are for review. Flow-first reports open with material scenarios, mapped criteria, controls and follow-up evidence requests. The exhaustive profile retains per-business-function signal tables. Linked evidence and review-context sections hold the original IDs, source references, hashes, methods, test details and limitations without repeating them in every finding.

## Example assessment reports

Four real public agent repositories, assessed at recorded Git commits using the light profile. The provisional, source-scoped examples are selected observations and questions for follow-up, not underwriting decisions or production assurance.

| System / repository | Focus | Functions / workflows | Risks / requests | Controls / assessed links / unassessed links | Test objectives | Package |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| [Airline customer service](https://github.com/openai/openai-cs-agents-demo) | FAQ, booking and simulated compensation | 4 / 5 | 9 / 16 | 13 / 16 / 1 | 4 | [Brief](examples/public/reports/airline-risk/brief.md) · [JSON](examples/public/reports/airline-risk/assessment.json) · [Test objectives](examples/public/reports/airline-risk/test-objectives.json) · [Requests](examples/public/reports/airline-risk/information-request.md) · [Package](examples/public/reports/airline-risk/README.md) |
| [Executive assistant](https://github.com/langchain-ai/executive-ai-assistant) | Email triage/replies, scheduling and preference learning | 4 / 4 | 10 / 17 | 14 / 18 / 0 | 18 | [Brief](examples/public/reports/executive-risk/brief.md) · [JSON](examples/public/reports/executive-risk/assessment.json) · [Test objectives](examples/public/reports/executive-risk/test-objectives.json) · [Requests](examples/public/reports/executive-risk/information-request.md) · [Package](examples/public/reports/executive-risk/README.md) |
| [Trading agent](https://github.com/isianioui/Alpaca-AI-Trading-Agent) | Stock/options orders, position exits and simulation | 5 / 5 | 12 / 19 | 14 / 29 / 0 | 6 | [Brief](examples/public/reports/trading-risk/brief.md) · [JSON](examples/public/reports/trading-risk/assessment.json) · [Test objectives](examples/public/reports/trading-risk/test-objectives.json) · [Requests](examples/public/reports/trading-risk/information-request.md) · [Package](examples/public/reports/trading-risk/README.md) |
| [CRM / deal flow](https://github.com/bobaoxu2001/dealflow-ai-agent) | Customer context, opportunity analysis, CRM updates and retrieval | 4 / 3 | 11 / 18 | 14 / 25 / 1 | 10 | [Brief](examples/public/reports/crm-risk/brief.md) · [JSON](examples/public/reports/crm-risk/assessment.json) · [Test objectives](examples/public/reports/crm-risk/test-objectives.json) · [Requests](examples/public/reports/crm-risk/information-request.md) · [Package](examples/public/reports/crm-risk/README.md) |

The **Control assessment by risk** section in each brief shows where a safeguard applies, what it can prevent or detect, and which conditions remain uncertain. One control can govern multiple actions. An unassessed link has no action-specific judgment. These counts do not measure effectiveness.

[Complete example CLI walkthrough](examples/README.md) · [Pinned revisions and reproducibility](examples/public/README.md).

<!-- ontology:start -->
## Domain ontologies

Each public example includes the ontology used by its scan. Open the report for definitions, source references and ambiguous boundaries. The JSON contains the full graph and its mapping to assessment nodes.

Discovery can group several concepts into one business function or identify additional workflows. This can change the counts in the assessment.

| Ontology report | Version | State at scan | Concepts | Relationships | Ambiguities | Contradictions | Data |
| --- | ---: | --- | ---: | ---: | ---: | ---: | --- |
| [airline-risk](examples/public/reports/airline-risk/ontology.md) | 1 | draft | 65 | 79 | 8 | 4 | [JSON](examples/public/reports/airline-risk/ontology.json) · [Schema](examples/public/reports/airline-risk/ontology.schema.json) |
| [executive-risk](examples/public/reports/executive-risk/ontology.md) | 1 | draft | 53 | 80 | 8 | 5 | [JSON](examples/public/reports/executive-risk/ontology.json) · [Schema](examples/public/reports/executive-risk/ontology.schema.json) |
| [trading-risk](examples/public/reports/trading-risk/ontology.md) | 1 | draft | 65 | 92 | 9 | 11 | [JSON](examples/public/reports/trading-risk/ontology.json) · [Schema](examples/public/reports/trading-risk/ontology.schema.json) |
| [crm-risk](examples/public/reports/crm-risk/ontology.md) | 3 | in review | 62 | 87 | 11 | 7 | [JSON](examples/public/reports/crm-risk/ontology.json) · [Schema](examples/public/reports/crm-risk/ontology.schema.json) |

### Executive assistant hierarchy

Version 1 · draft at scan time · 53 concepts · 80 relationships

Arrows show containment from domain to business function to workflow. A standalone node has no direct parent shown here.

```mermaid
flowchart TD
    n0["Domain · Executive correspondence and scheduling"]
    n1["Business Function · Correspondence assistance"]
    n2["Business Function · Meeting coordination"]
    n3["Workflow · Email handling"]
    n4["Workflow · Feedback reflection"]
    n5["Workflow · Mailbox ingestion"]
    n0 --> n1
    n0 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n3
```

<!-- ontology:end -->

## Install

Python 3.10+ and Git (for Git-backed sources). PyYAML is required; the optional standards extra enables full JSON Schema validation and is recommended for assessment runs.

```sh
python3 -m venv .venv
source .venv/bin/activate  # macOS/Linux
python -m pip install '.[standards]'
risk-evidence --version
# Minimal installation without full JSON Schema validation: pip install .
```

Alternatively, after installing dependencies in your environment, run `./risk-evidence` directly from this checkout. New configurations are written as conventional block YAML using PyYAML; legacy JSON-compatible YAML remains readable. Convert an existing configuration in place with `risk-evidence systems config --system SYSTEM format`.

Load [the portable skill](skills/risk-evidence/SKILL.md) in Codex, Claude Code or another agent harness that supports skills, or provide its instructions to the harness manually. Install the CLI on the harness's PATH separately. Model selection in harness mode is owned by the harness; no API keys are required in that mode.

## Quick start: automated API scan

For a public repository (or an authorized private repository), initialize once, then use one command to run index, semantic understanding, discovery, capabilities, controls, evidence collection, validation, commit and seal. This mode sends approved source context to the configured API provider and incurs model charges.

```sh
risk-evidence systems init --system airline-risk --repo https://github.com/openai/openai-cs-agents-demo.git
risk-evidence scan --system airline-risk --profile light --provider openai --model gpt-6.1-terra --max-requests 35 --max-input-chars 6000000 --allow-partial
```

Use a model ID accessible to your provider, with the key in your environment or local/global `.env`. Without `--model`, use the configured per-stage or environment model preferences. **Scan automatically commits structurally validated drafts**; it does not assert human review, run target tests, or approve external disclosure. The default light profile deliberately leaves uninvestigated candidates and criteria unresolved; use `--allow-partial` to accept a provisional baseline (exit code 2). The explicit `--profile exhaustive` retains the prior per-function questionnaire investigation and can be used when clause-level evidence is specifically needed. A complete sealed scan returns 0; errors return 1. In light scans the request and cumulative serialized-input-byte limits are shared across all remaining stages in one invocation; in exhaustive scans they are per stage. These are not dollar caps; provider output tokens, costs and utilization vary. Limits reset when explicitly resuming. A retry must explicitly select the printed open run ID:

```sh
risk-evidence scan --system airline-risk --run RUN_ID --provider openai --model gpt-6.1-terra --allow-partial
```

The scan publishes a private portable bundle at `~/.risk-evidence/systems/SYSTEM/runs/RUN_ID/assessment/` (or configured output), with `manifest.json`, `assessment.json`, `execution.json`, `execution-events.jsonl`, `schemas/` and human-readable `reports/report.md`, `reports/brief.md` and `reports/execution.md`. `json_report` now points to the schema-2.0 `assessment.json`; the previous questionnaire-shaped JSON remains available via `findings report --format json`. Scan no longer writes duplicate legacy report files. If publication was interrupted after seal, repeat `scan --run RUN_ID` or use `assessment build`; no model calls are needed for that sealed run. Historical status fields and sealed artifacts are unchanged. Missing deployment/business inputs alone do not make a source scan provisional.

In the **exhaustive profile only**, the evidence stage groups up to ten insurer findings for one business function into each ordinary API conversation, with four independent conversations running concurrently by default (not the provider's Batch API). Set `--workers 1` for serial execution or `--workers 2` through `--workers 8` to tune concurrency on `scan` or `stage run evidence`. All workers share a single atomic request/input-byte budget per invocation, and completed responses are checkpointed immediately and merged in deterministic order. The pipeline stages themselves remain sequential. On provider failure, no new conversations are scheduled and successful in-flight conversations are checkpointed; resume the same open run. Lower concurrency if you encounter provider rate limits. Stop any earlier invocation before resuming; do not run two scans against the same open run concurrently.

For exhaustive catalog v1.1 evidence, the context is compact and centered on the requested function and signals. Historical identity hints are restricted to requested evidence categories (including shared identities), without retransmitting prior claims or source anchors. Prerequisite notes retain topology links, shared controls, file dependencies and abbreviated summaries; compact file references resolve through the complete source catalog. The source scope and proof validators are unchanged. Context hints are not sufficient to establish absence. Matching batch checkpoints are reusable only under the recorded input and prompt/batch versions; prompt changes in 0.5.0 require a fresh run or matching checkpoint; newly generated batches record context version, context and instruction hashes, and context size, with mixed context versions summarized in the stage audit. Conversations still resend their accumulated history because provider storage is disabled; the byte budget counts all serialized requests, not only unique source bytes.

### What the light profile changes

The same validated index, semantics, ontology selection, discovery, capabilities and controls stages run first. Light groups semantic inputs into larger bounded chunks and skips the repeated discovery candidate follow-up conversations; the original structural ledger still records unresolved leads. Controls are inventoried once without filling the insurer catalog.

The last stage uses at most two ordinary model requests (plus transient retries): (1) reason about up to 12 material risk scenarios using compact topology and bounded excerpts from actual accepted source anchors, with ordered flow steps, relevant shared controls, conditional consequence and a concrete follow-up; (2) map these scenarios to potentially relevant catalog criteria. The second call sees only risk summaries and criterion questions, not repository text. This is a **relevance mapping**; neither mapped nor unmapped criteria have been independently assessed. The canonical assessment records scenario evidence with `attributes.flow_risk`, stable local IDs based on scenario keys, and sparse contextual links in the legacy findings collection for existing Q&A/refinement interfaces. `analysis_mode: flow_first` and `flow_limitations` distinguish this from the exhaustive profile. The model's scenario-key stability remains a best-effort convention. Scope is bounded and materiality-oriented, not a complete source audit. No target tests run.

Each API request explicitly states its insurance due-diligence and defensive engineering purpose and requests JSON in an input message (not merely in the top-level API instructions). The scanner does not perform offensive security testing or execute target actions.

The flow-first scan distinguishes a **source-supported failure hypothesis** (a specific source path can contradict a defined functional outcome, such as reporting success after failure) from an **underwriting inquiry** (a routine action or control concern whose relevance depends on the business context). Neither establishes insurance materiality. New scenarios include the classification basis and a specific materiality question in the machine-readable `underwriting` object; this is a request for business and deployment evidence, not a severity rating. Earlier flow-first scenarios without an explicit classification are conservatively projected as inquiries without a new model call or alteration of their sealed snapshots. Flow-first briefs with evidence quality use [schema 1.5](src/risk_evidence/schemas/underwriting-brief-v1.5.schema.json). Existing 1.0–1.4 packages retain their original contracts.

### How to read control coverage

Run `risk-evidence assessment brief --system crm-risk | less` and search for
**Control assessment by risk**. Start with the risk and action, then follow
the C-number to the scope, mechanism and limitations in the control register.

| Question | What the brief reports |
|---|---|
| Where is the control recorded? | Business, workflow, agent, application, action or technical targets. Unresolved targets are counted separately. |
| Which outcome might it affect? | Prevention, detection, containment, recovery or unknown. |
| Does it apply here? | Applies, conditional, does not apply or unknown, separately for each assessed action and route. |
| What happens on this route? | A check on the inspected path, conditional execution, a bypass, guidance only or unknown. |
| How well supported is that link? | 0 unassessed, 1 limited or 2 supported by indexed implementation lines. Independent corroboration (3) is reserved. |

For example, a dry-run setting may prevent a remote write while leaving a
misleading local success record. An audit entry may help detect the discrepancy
without blocking the write. Neither establishes which settings are live.

New light scans collect these judgments during the risk pass. One control can
have different roles for different actions. In the brief JSON each risk's
`control_assessments` records control and action IDs, conditions, rationale,
scope, confidence and one-based `source_positions` into the risk evidence
record. When locations are shared, these positions correspond to
`proof[0].locations`. A null action marks an unassessed association.
Historical links remain unassessed unless a fresh scan traces those paths.
The exhaustive questionnaire retains its separate criterion-level judgments.

An incomplete stage prints concrete coverage gaps (counts and dispositions) and inherited incomplete prerequisites as separate progress lines. For example, capability coverage can be locally resolved while the stage is recorded incomplete because discovery is incomplete. The light evidence pass explains its deliberately bounded scope and, when applicable, unavailable criteria mapping. The same derived explanations appear in `stage show` / `stage validate` and their JSON `coverage_gaps` collection. They are not new source findings and require no API calls.

If the final relevance-mapping request alone is rejected with HTTP 400 (`invalid_request_error`, parameter `input`), the light profile retains the validated scenarios under its explicit `--allow-partial` policy. The assessment remains provisional, each scenario records `criteria_mapping_state: unavailable`, criterion links remain empty, and the brief and JSON explain the missing mapping. Information requests remain available. Other provider errors or structurally invalid mappings still stop the stage; no rejected model response is accepted.

The stage can also be invoked on an existing indexed run with committed prerequisites and no evidence stage: `risk-evidence stage run evidence --system SYSTEM --run RUN_ID --profile light --allow-partial`. The profile is pinned to that run; stop before creating a conflicting evidence draft. A successful risk-context response is checkpointed before criteria mapping; a retry on the same run can reuse it. Old exhaustive runs remain readable without rerunning. Compare runs only within the same profile.

For step-by-step review before each commit, use the staged workflow below. A manual `seal commit` also publishes the portable baseline.

## Share a brief with an insurer (no additional model calls)

The brief groups each workflow by business function, with one table listing its capabilities, directly linked and broader controls, and risks. A source-derived function-to-workflow diagram is shown for smaller systems; shared risk and control registers include all recorded control limitations. Complete selected claims, source references and criterion links are in the accompanying JSON; complete follow-up questions are in the standalone information request. Previously exported packages retain their original presentation; generate a new export to use the current layout.

Preview the short materiality-led summary of the latest finished assessment, including old exhaustive runs. It selects up to eight legacy source observations (adverse paths first, diverse control families), or up to twelve flow-first scenarios. The machine-readable view uses the same source data.

```sh
risk-evidence assessment brief --system airline-risk
risk-evidence assessment brief --system airline-risk --format json
risk-evidence assessment information-request --system airline-risk
risk-evidence assessment information-request --system airline-risk --format json
risk-evidence findings export --system airline-risk direct --brief --recipient "Example insurer" --include-source-locations
```

The brief summarizes each workflow and business function in a separate table, distinguishing directly linked controls from broader controls whose applicability is not established. Shared control details include all recorded limitations; unallocated items are identified and source links remain in the structured assessment. The structured `function_assessments` links the existing IDs without inventing relationships. Each topology, capability, control and risk observation has an ordinal evidence-support score: **0** unassessed, **1** limited/indirect indexed reference, **2** source-anchored implementation/configuration lines, **3** independently corroborated (reserved, never assigned by the source-only projection). This is not a likelihood, model probability, severity or control-effectiveness score. Conditional exposure has its own confidence field (0 until independently established); all scores have rationales. Information requests use schema 1.1 and annotate affected business function names and IDs. Existing completed scans can produce the updated brief without rerunning the scan or altering the sealed assessment.

At seal, a bounded deterministic **evaluation evidence consistency** check records recognized stored evaluation JSON reports, comparison run-ID and metric mismatches, and explicit README file-specific claims that conflict with stored metrics or regression flags. It is independent of the API/harness and requires no model calls or target-code execution. New snapshots include `evidence-quality.json`; portable assessments embed `evidence_quality` and schema 1.4 briefs disclose the summary and targeted system-level requests (not assumed workflow associations). Unrecognized formats and empty findings do not establish evidence integrity. Earlier sealed snapshots and approved packages remain unchanged.

The brief now includes a deployment questions section asking about the deployed workflow and integration scope; effective identities, permissions and credential boundaries; human approval for consequential actions and alternate paths; operator stop behavior for new, queued and in-progress work; and configuration-bound evidence that deployed guardrails work. These are shared questions to be answered per applicable workflow and environment, not findings that a control exists or is missing. Related prior responses are flagged for review, not accepted as verified closure. Regenerate a brief from an existing sealed assessment to receive the new questions; previously exported packages remain unchanged.

Omit `--include-source-locations` to exclude repository-relative file/line references. This package deliberately does not contain raw excerpts, full private assessments, local checkout paths, execution logs, prompts or attached context claims. Selected summaries may still contain confidential information and must be reviewed. `prepare` creates a private `draft.zip` and prints its package ID and SHA-256. The local interactive reviewer must enter their name and the exact hash to approve disclosure to the named recipient. Only `generate` creates the exact `approved.zip` under the system's `disclosures/PACKAGE_ID/` directory. It contains `brief.md`, `assessment.json`, `underwriting-brief.schema.json`, `information-request.md`, `information-request.json` and `information-request.schema.json`. The brief indexes the request register by priority, scope, observation, respondent and ID; the standalone information request includes the full questions, evidence types and rationale. Related attributed responses are marked for review, not treated as verified closure. A scenario with no catalog mapping still produces an information request; without question/finding links, it requires an offline response until direct scenario intake is supported. No files are sent automatically. Approval is local disclosure authorization, not independent checking of factual claims. Package review displays the verified workflow-oriented brief instead of recursively printing JSON keys (older package versions retain the separate named workflow-to-function-to-agent table); use `review PACKAGE_ID --format json` or inspect the exact ZIP for the complete machine-readable payload.

## Review and progressively refine the assessment

| Scope | What the assessment can establish | Typical additional inputs |
| --- | --- | --- |
| Isolated codebase | Mapped capabilities, source-enforced controls, potential exposure, test definitions and source-backed observations. | Source code, README, configuration and tests. |
| Production deployment | Context about actual deployment, identities, versions, operating conditions and observed behavior, as supported by supplied evidence. | Other service repos, infrastructure, redacted test/production traces, configuration and logs. |
| Business function | Context about approved mandates, workflow, intended outcomes, authority, limits and ownership. | PRDs, policies, user Q&A and leadership reviews. |

The primary scan is source inspection (bounded and materiality-driven by default). The other scopes start as `not_provided` unless explicitly scoped contextual inputs are supplied. A codebase finding is not proof of deployment activation or stakeholder authorization. Source observations, conditional capability scenarios and attributed context remain separate. Test and production profiles are not conflated.

```sh
# Latest finished run and latest assessment revision by default
risk-evidence assessment show --system airline-risk
risk-evidence assessment brief --system airline-risk
risk-evidence assessment brief --system airline-risk --format json
risk-evidence assessment report --system airline-risk --format markdown
risk-evidence assessment requests --system airline-risk --scope deployment --format json
risk-evidence assessment requests --system airline-risk --scope business --format json
risk-evidence assessment logs --system airline-risk
risk-evidence assessment validate --system airline-risk
risk-evidence assessment history --system airline-risk
```

To add context, choose a question ID and the affected finding ID(s) from the JSON request register. Generate a blank intake template, supply the attributed answer and optionally attach a local document/trace reference:

```sh
risk-evidence assessment template --system airline-risk --question QUESTION_ID --finding FINDING_ID --format json > intake.json
# Edit intake.json: fill author, role, statement, date, scope/profile, and stance.
# For a document, set kind=document, attachment (local path) and anchor (page/section/event).
risk-evidence assessment refine --system airline-risk --input intake.json
risk-evidence assessment history --system airline-risk
risk-evidence assessment report --system airline-risk
```

Repeat `--finding` for multiple explicitly covered findings. Deployment entries require `environment` (`production`, `test`, `staging`, `development`, `unknown`) and `profile`; add `observed_version` if known. `kind` is `document`, `qa`, or `review`; `stance` is `information`, `confirm`, `qualify`, `dispute`, or `unknown`. The documented [intake schema](src/risk_evidence/schemas/assessment-intake.schema.json) is the machine contract. Attachment bytes are hashed locally, not copied, parsed or transmitted by refinement; the submitter or harness must supply the relevant statement and precise anchor. Review identity and authority are declared, not independently authenticated. A response may narrow the questions or dispute a claim; the source finding is not overwritten and the claim is not promoted to proof merely by submission. Refinement creates a new, parent-bound revision in `runs/RUN_ID/refinements/` without calling a model. Preserve the exact intake and authorized original document externally if independent verification is needed.

An external consumer can validate a copied private bundle using `risk-evidence assessment validate --path /path/to/assessment`. JSON Schema definitions and SHA-256 artifact digests are included; this is local integrity/linkage validation, not cryptographic signing or factual attestation. Review and approve a separate shareable package before sending anything outside the organization. The existing `findings export` applies only to selected sealed snapshot evidence, not supplemental context claims.

## First run (no YAML necessary)

```sh
risk-evidence systems init --system support --name "Customer support" \
  --repo https://github.com/openai/openai-cs-agents-demo.git
risk-evidence systems
# Optional: add another local repository only if it belongs to this same system.
# risk-evidence systems repos --system support add /absolute/path/to/another-repo
# If using the API, set provider and model preferences before indexing (see API setup).
risk-evidence stage run index --system support
```

A system may contain several local repositories, documents and other supplied evidence. Repeat `--repo` on `systems init` (mix local directories and Git URLs), or add repositories later with `systems repos --system ID add PATH_OR_URL`. All registered repositories share one system-level index, business topology, run history and registry. There is one config and SQLite registry per system. Use `systems init --output /absolute/path/to/private/storage` for a different location; use the resulting config path explicitly with `--config PATH`. For ordinary systems, `--system ID` (alias `--system-name`) locates the config automatically. An exact, unique display name also works; ambiguous names must be replaced by system IDs. `--name` on `systems init` is optional and defaults to the system ID. Output inside analyzed repositories or the Risk Evidence checkout is rejected. Indexing and all analysis commands operate on local checkouts and never execute target code. Explicit Git URL registration is the only clone operation.

New systems use `~/.risk-evidence`. Existing systems registered under `~/.risk-intelligence/systems/` are still listed and resolved by `--system`; their configurations, checkouts, registries and run history remain in place. No automatic migration or copying takes place. If the same ID exists in both locations, select its exact `system.yaml` using `--config`.

New registrations include an explicit analysis configuration. The default OpenAI model for all model-assisted stages is `gpt-6.1-terra`. Individual stages inherit this default unless explicitly overridden. Select a different model if it is not accessible to your API project:

```yaml
analysis:
  depth: standard
  max_files: 20000
  max_file_bytes: 2000000
  execution:
    mode: harness
    provider: openai
    model: gpt-6.1-terra
  models:
    semantic: inherit
    discover: inherit
    actions: inherit
    controls: inherit
    evidence: inherit
```

Existing users can add missing fields with `risk-evidence systems config --system SYSTEM defaults` (preserves explicit preferences), or set the shared model with `risk-evidence systems config --system SYSTEM model default gpt-6.1-terra --provider openai`. Finish any open run before changing analysis configuration: a change requires a fresh index run. Stage-specific overrides are preserved. `inherit` resolves through the default model, provider environment, or most recent committed API stage using the same provider in this run; in harness mode the harness selects its own model. The `mode` field documents preference; explicit `stage run` invokes API mode for model-assisted stages and `stage begin` remains a template-only operation.

Example external storage layout:

```text
~/.risk-evidence/systems/support/
  system.yaml
  registry.sqlite
  checkouts/repo-<hash>/      # managed URL imports only
  runs/<run-id>/
    01-index/
    drafts/
    02-semantic/
    03-discover/
    04-actions/
    05-controls/
    06-evidence/
    snapshot/
  disclosures/<package-id>/
```


### Register a Git repository URL

```sh
risk-evidence systems init --system review --name "Agent review" \
  --repo https://github.com/langchain-ai/executive-ai-assistant.git
# To register an independently cloned checkout, use a different system:
# risk-evidence systems init --system review-local --repo /path/to/executive-ai-assistant
```

Git URLs can point to any Git host using HTTP/HTTPS, SSH (including SCP-style SSH) or a local `file://` URL. A URL triggers an explicit one-time clone into the system’s dedicated checkout directory, e.g. `~/.risk-evidence/systems/review/checkouts/repo-<hash>/`; scan artifacts remain in the separate `runs/` and `disclosures/` directories. Existing external or legacy sibling checkouts remain supported. The URL and local path are recorded in system.yaml. No implicit pull, refresh or submodule checkout occurs on later index runs. The operator must update the checkout explicitly before a new scan. Embedded URL credentials, query strings, and external Git helpers are rejected. Prefer HTTPS: plain HTTP is unencrypted; for private repositories requiring custom credential helpers, clone independently and register the local directory.

To relocate an existing managed checkout from an older version, stop active scans, move the checkout into the system’s `checkouts/` directory (keeping its `repo-<hash>` name), then use `risk-evidence systems repos --system review move <repo-id> <new-local-path>`. This preserves the repository ID and historical records. Start a fresh index run after changing the path; previously open runs will be stale.

## Analysis model (protocol 2)

New index runs use protocol 2. Business functions are business outcomes (e.g. email management), not code functions. An agent/application can serve several functions; workflows can involve several agents and serve multiple functions. Capabilities link to business functions, agents and workflows, and represent both read-only/content-generation jobs and state-changing actions. Controls link to the IDs they actually constrain, with an enforcement type and implementation state. Shared mechanisms are stored once. Insurer signals guide evidence collection; mark a signal not applicable with supporting scope evidence rather than assuming a required control exists everywhere.

An index run created by an older version retains protocol 1. Historical artifacts are read using their original contracts. Start a new index run to use this model; the registry and existing checkouts do not need to be deleted. Cross-protocol comparison is refused because the unit of assessment changed. `stage ... capabilities` is an alias for the existing `actions` artifact/stage name.

## Analysis stages

The CLI enforces prerequisite stages, source/config freshness and accepted artifact hashes. The following is a complete walkthrough for a registered system called `support`. Replace that ID with yours. Stage and seal commands below use the latest run; findings use the latest sealed or provisional snapshot. When running concurrently or reviewing a specific run, pin the run returned by index using `--run RUN_ID`.

| Step / CLI name | Purpose | Canonical output |
| --- | --- | --- |
| 1. `index` | Enumerate and hash files, extract structural candidates, reuse unchanged results | `source-index.json`, `structural-index.json`, `index-delta.json`, `index-manifest.json` |
| 2. `semantic` | Understand code, README, documentation, configuration, tests and dependencies | `semantic-index.json` |
| 3. `discover` | Identify business outcomes, agents/applications and workflows; reconcile candidates | `function-discovery.json` |
| 4. `capabilities` | Map capabilities to functions, agents, workflows, systems, effects and autonomy | `action-inventory.json` |
| 5. `controls` | Inventory implemented controls, enforcement and protected scope | `control-inventory.json` |
| 6. `evidence` | Light: risk scenarios then criterion relevance; exhaustive: assess individual signals per business function | `evidence.jsonl`, `function-findings.json` |
| 7. `seal` | Record a hash-checked historical snapshot | `snapshot/` and registry observations |

### Step-by-step walkthrough

For model-assisted stages, the examples show both routes: execute either `stage begin` and have the harness fill the draft, **or** use `stage run` with an authorized, configured API provider. Then show, validate and commit. See [API setup](#api-execution-without-a-coding-agent-harness) before running API commands.

**1. Index** — establish the source scope before interpreting anything. If you already indexed in First run above, use show and validate on that run rather than creating another. Unlike subsequent stages, index runs locally without a model, creates a new run, and records its artifacts automatically; there is no draft to begin or commit. Repeat `stage run index` for incremental indexing or add `--full` to reparse all eligible files. Use show and validate to inspect an existing run without creating another.

```sh
SYSTEM=support
risk-evidence stage run index --system "$SYSTEM"
risk-evidence stage show index --system "$SYSTEM"
risk-evidence stage validate index --system "$SYSTEM"
```

**2. Semantic analysis** — account for every indexed file and record its meaning or limitations. `begin` only creates/resumes draft templates; it does not invoke a model. Ask your coding-agent harness to do the analysis between `begin` and `show`.

```sh
risk-evidence stage begin semantic --system "$SYSTEM"
# Harness: inspect the indexed source and docs, then fill semantic-index.json in the draft.
# OR (instead of begin + harness): risk-evidence stage run semantic --system "$SYSTEM"
risk-evidence stage show semantic --system "$SYSTEM"
risk-evidence stage validate semantic --system "$SYSTEM"
risk-evidence stage commit semantic --system "$SYSTEM"
```

For example, in Codex or Claude Code: “Use the risk-evidence skill to complete the semantic draft for system support in its latest open run. Read every indexed file, including README and other documentation. Record interpretations, source dependencies and limitations. Show and validate the draft, then pause for my review before committing.” Review output before running commit. Set `--model` and `--harness` at begin when the actual model and harness are known.

**Domain ontology** — regular scans reuse the approved system ontology, then
an in-review version or draft, and generate a draft if none is available.
Use `risk-evidence ontology show --system "$SYSTEM" --details` to inspect
relationships and hierarchy gaps. To explicitly generate a fresh proposal
after committing semantic analysis, run
`risk-evidence ontology extract --system "$SYSTEM" --model gpt-6.1-terra`.
[Inspect, approve and compare versions](docs/domain-ontology.md) before starting
discovery. Future scans reuse the approved vocabulary and record mappings for
business functions, agents and workflows.

**3. Discover business functions, agents and workflows** — reconcile documentation intent, forward traces and backward action traces. Identify actual business outcomes, not code functions or model calls. Link agents/applications and workflows using shared IDs (many-to-many).

```sh
risk-evidence stage begin discover --system "$SYSTEM"
# Harness: fill function-discovery.json; reconcile every structural candidate.
# OR (instead of begin + harness): risk-evidence stage run discover --system "$SYSTEM"
risk-evidence stage show discover --system "$SYSTEM"
risk-evidence stage validate discover --system "$SYSTEM"
risk-evidence stage commit discover --system "$SYSTEM"
```

**4. Inventory capabilities and actions** — identify each function's actions, targets, autonomy and effects, including external writes and destructive operations.

```sh
risk-evidence stage begin capabilities --system "$SYSTEM"
# Harness: fill action-inventory.json; account for candidate action sinks.
# OR (instead of begin + harness): risk-evidence stage run capabilities --system "$SYSTEM"
risk-evidence stage show capabilities --system "$SYSTEM"
risk-evidence stage validate capabilities --system "$SYSTEM"
risk-evidence stage commit capabilities --system "$SYSTEM"
```

**5. Inventory controls** — record mechanisms once, using scope IDs for the business functions, agents, workflows or capabilities they protect. Distinguish enforcement in code/configuration from prompt-only or operational controls, and distinguish observed implementation from assertions. Control discovery is required before evidence, but no particular control is universally mandatory.

```sh
risk-evidence stage begin controls --system "$SYSTEM"
# Harness: fill control-inventory.json with controls and per-business-function inspection coverage.
# OR (instead of begin + harness): risk-evidence stage run controls --system "$SYSTEM"
risk-evidence stage show controls --system "$SYSTEM"
risk-evidence stage validate controls --system "$SYSTEM"
risk-evidence stage commit controls --system "$SYSTEM"
```

**6. Collect risk evidence** — assess each distinct business function against the insurer questionnaire, with source proof, scope, method and explicit uncertainty. The 13 question groups contain 46 individual signals; the expected matrix contains 46 findings per function, including explicitly supported not-applicable dispositions. Four functions therefore require 184 findings.

```sh
risk-evidence stage begin evidence --system "$SYSTEM"
# Harness: fill evidence.jsonl and function-findings.json.
# OR (instead of begin + harness): risk-evidence stage run evidence --system "$SYSTEM"
risk-evidence stage show evidence --system "$SYSTEM"
risk-evidence stage validate evidence --system "$SYSTEM"
risk-evidence stage commit evidence --system "$SYSTEM"
```

**7. Seal and review** — register the accepted assessment, inspect and validate the snapshot, then generate an internal findings report. Export is a separate [local disclosure step](#disclosure).

```sh
risk-evidence seal commit --system "$SYSTEM"
risk-evidence seal show --system "$SYSTEM"
risk-evidence seal validate --system "$SYSTEM"
# Latest sealed/provisional snapshot by default:
risk-evidence findings report --system "$SYSTEM"
risk-evidence findings report --system "$SYSTEM" --format json
risk-evidence findings gaps --system "$SYSTEM"
```

Incomplete census or coverage is explicit; index returns exit code 2 for incomplete census. To proceed with gaps, use `--allow-partial` on relevant stage and seal commands; such snapshots remain provisional. Static discovery cannot guarantee that every runtime function is visible, so reconcile intent, forward traces and backward action traces and record unresolved candidates.

### API execution without a coding-agent harness

The same pipeline can generate drafts via the OpenAI or OpenRouter Responses-compatible API. No SDK or additional dependency is required. For model-assisted stages, `stage run` is an explicit opt-in to transmitting indexed source text, relevant prior artifacts and analysis instructions to the model provider. Confirm your authorization to send this data before running it. The request uses `store: false`; this is not a guarantee of zero provider retention. No target code is executed, and the runner cannot disclose an insurer package.

Set `OPENAI_API_KEY` or `OPENROUTER_API_KEY` (depending on your provider) in the environment or in a literal `.env` file in the working directory or `~/.risk-evidence/.env`. Precedence is environment > working-directory `.env` > global `.env`; missing values fall back. `OPENAI_MODEL` and `OPENROUTER_MODEL` are optional. A dotenv inside an analyzed input is never loaded. `.env` is ignored by Git; use literal assignments, no shell syntax, expansion or multiline values. Never put credentials in system.yaml.

```sh
# List API-accessible model identifiers (no repository content is sent).
risk-evidence systems models --system support
# Use gpt-6.1-terra if listed by the provider; otherwise choose an accessible model.
risk-evidence systems config --system support model default gpt-6.1-terra
# Start a new index after setting model preferences.
risk-evidence stage run index --system support
risk-evidence stage run semantic --system support
risk-evidence stage show semantic --system support
risk-evidence stage validate semantic --system support
risk-evidence stage commit semantic --system support
# Repeat in order; stop and inspect any nonzero exit code.
# Discovery:
risk-evidence stage run discover --system support
risk-evidence stage show discover --system support
risk-evidence stage validate discover --system support
risk-evidence stage commit discover --system support
# Capabilities:
risk-evidence stage run capabilities --system support
risk-evidence stage show capabilities --system support
risk-evidence stage validate capabilities --system support
risk-evidence stage commit capabilities --system support
# Controls:
risk-evidence stage run controls --system support
risk-evidence stage show controls --system support
risk-evidence stage validate controls --system support
risk-evidence stage commit controls --system support
# Evidence:
risk-evidence stage run evidence --system support
risk-evidence stage show evidence --system support
risk-evidence stage validate evidence --system support
risk-evidence stage commit evidence --system support
# Snapshot:
risk-evidence seal commit --system support
risk-evidence seal validate --system support
```

An untouched draft initialized without harness/model metadata can be adopted; an empty failed API draft in any stage can be retried with a different model or provider. Drafts already populated by a model or operator must retain their recorded provenance or use a new run. The `analysis.execution` configuration selects the default provider and model. CLI `--provider` and `--model` override per-stage preferences, followed by matching provider defaults and provider-specific environment variables. If those are all `inherit` or absent, the runner inherits the model from the latest committed prerequisite stage using the same API provider within this run. With no such model it fails before making an API request, rather than guessing a default. Legacy string stage preferences remain valid; a stage can also use a `{provider, model}` mapping. For model-assisted stages, `stage run` explicitly selects API execution; `begin` still only initializes drafts. Changing config after indexing requires a fresh index run. Use a model available to your account. API calls are billable. The default limits are 100 requests, 8 MB cumulative serialized request bytes, and 16,000 output tokens per request; use `--max-requests`, `--max-input-chars`, and `--max-output-tokens` to adjust. The request limit is not a monetary cap. Transient transport failures, malformed HTTP response JSON, HTTP 408/429 and selected 5xx responses are retried at most twice per request by default, with exponential backoff and jitter. Use `--retries 0` to disable retries or `--retries 1` through `--retries 5` to tune them on `scan` and `stage run`. Provider Retry-After is respected up to 60 seconds; longer delays stop the invocation for later resume. Authentication, quota, missing model, TLS certificate verification, refusals, incomplete model output and evidence-validation failures are not retried automatically. Every attempted retry uses the shared request and input-byte budget and may incur charges even when the previous response was lost. Successful response checkpoints remain reusable. A valid but incomplete draft exits 2; failures exit 1 and are not committed. The generated `api-run.json` records actual model identifiers, token usage, request counts, prompt version and draft hashes and is retained on commit. An API run can be reviewed exactly like a harness draft.

To use OpenRouter, choose a model slug listed by the provider (visibility does not guarantee support for JSON mode or tool calling):

```sh
risk-evidence systems models --system support --provider openrouter
risk-evidence systems config --system support provider openrouter
# Replace the argument with a returned model slug.
risk-evidence systems config --system support model semantic MODEL_SLUG --provider openrouter
risk-evidence stage run index --system support
risk-evidence stage run semantic --system support
# Or override for just one API execution:
risk-evidence stage run semantic --system support --provider openrouter --model MODEL_SLUG
```

OpenRouter requests use restrictive routing (`require_parameters: true`, `data_collection: deny`, `allow_fallbacks: false`) and no alternative model list. This is not a guarantee of zero retention or a pinned upstream service; OpenRouter and its selected upstream provider receive data, and account-level policies may differ. Review their policies before transmitting proprietary code. API records retain the selected provider, model and upstream identity when returned.

API stage responses accept direct schema-shaped documents or an unambiguous filename-keyed envelope. If formatting is incorrect, a bounded repair request reformats the existing response. For non-semantic API stages, `drafts/STAGE/api-response.json` is a private, **unvalidated** checkpoint of the model-produced JSON; it is not committed or exported. Retry can reuse the response if its run, model, inputs, template and prompt version match. Discovery preserves incompatible workflow nominations in a structured review ledger; controls preserve unregistered scope nominations separately from accepted target IDs. These records make coverage incomplete without inventing relationships. Capability processing restores the exact action-sink anchors from the committed structural index, preserves additional model citations for validation, and records omitted sinks as unresolved. If the API metadata is missing, the draft has not been accepted; retry the stage run using the same run and model instead of committing the initial template. If a complete or partial draft has already been generated, a subsequent stage run performs a fresh analysis.

Each API stage also appends metadata-only events to its private `drafts/STAGE/api-requests.jsonl` (the internal directory for capabilities is `actions`). Events identify the invocation and request number, timestamp, serialized input size, output token budget, response duration, available usage and allowlisted response status/reason or HTTP status. HTTP errors additionally record recognized provider error codes, types, parameter names and request IDs when available. They survive failures and retries; they never contain prompts, credentials, tool results, provider error text or model output. Inspect with `tail -f PATH/TO/api-requests.jsonl`. An incomplete response with reason `max_output_tokens` can be retried with a larger `--max-output-tokens` within the model's limit, which may increase cost. Content-filter failures and other errors are distinct; partial responses are never accepted. Request logs are operational diagnostics, not committed evidence.

Evidence collection uses bounded batches of at most ten signals for one business function at a time. A saved legacy response is reused where its individual findings pass validation. Proof source context is reconstructed from validated references; missing inspection scope cannot establish absence. Each batch is privately checkpointed in `api-evidence-batches.json` and can be reused on retry if the input binding matches. Missing or rejected rows remain explicitly unresolved, so an incomplete assessment exits 2 and requires further review or explicit provisional acceptance. If an API budget is exhausted, retry `risk-evidence stage run evidence --system SYSTEM --debug` using the same run, provider and model. Per-invocation budgets reset and matching saved batches are reused. To explicitly allow more serialized input bytes, add `--max-input-chars 16000000`; this can increase billable API usage. The per-request payload safety limit remains fixed.

Discovery also reconciles generic topology nominations (business functions, agents/applications, workflows, controls and capabilities) without double-counting them. Exact compatible aliases are retained in a topology review ledger; ambiguous nominations get a focused source-backed review, and any distinct/uncertain topology lead blocks completeness. Capability/control nominations may be deferred to their dedicated stages. The unvalidated post-processing result is saved in `api-processed.json` for troubleshooting if validation fails.

Discovery reconciles every indexed structural candidate against a deterministic ledger. The model provides dispositions rather than authoritative IDs, and missing or unresolved decisions receive a bounded follow-up review. Any remaining unresolved candidate is retained as an explicit coverage gap; incomplete drafts return exit code 2 and are not committed automatically.

For troubleshooting, append `--debug` to the command to print a Python stack trace on failure, for example `risk-evidence stage run discover --system support --debug`. Tracebacks exclude local variable dumps and chained raw provider messages; they may contain private paths or source-derived values and should not be shared unreviewed.

To diagnose a rejected API request, add `--show-provider-error` to `scan`, `stage run` or `systems models`. This opt-in mode displays the provider's structured `error.message` on stderr, with the active credential and high-confidence secret patterns redacted, control characters escaped and long messages bounded. The message can still contain private repository data or other secrets; do not redirect it to shared logs or disclose it without review. It is not included in scanner request logs, exceptions, assessments or export packages. Explicit content-policy/filter failures are not retried. If no structured message was returned, the diagnostic says so.

The semantic runner reads all indexed eligible text in chunks (binary or likely-secret sources are marked inconclusive). Later stages use a bounded indexed-source reader and existing artifact templates. Secret scanning is heuristic; review scope and data policies before use. This first API runner has only offline mocked validation, not a live provider test or measured semantic quality. Large downstream stages may exceed the limits; do not treat validity as factual correctness. The structural index remains incremental; API semantic generation currently reanalyzes the complete eligible source set. The explicit `scan` command orchestrates the whole pipeline; unattended scheduling remains a backlog item.

### Artifact versioning

New JSON intermediate files, drafts, accepted stages and snapshots carry `schema_version`, `tool_version` (Risk Evidence release that wrote the artifact), and `producer_code_sha256` (fingerprint of the installed Risk Evidence code, schemas and taxonomy). JSONL evidence records carry the same metadata on each record; stage manifests identify the contract for empty streams. The analyzed source commit is separate and remains in the source provenance. `show` and `validate` display artifact versions. Historical files without metadata remain readable and are not modified. Changing producer metadata alone does not change an evidence revision.

Semantic dependency references returned as compact `source_id:path@content_hash` strings are resolved against the exact indexed file identity and converted to source-anchor objects. Unknown, mismatching or malformed references cause explicit inconclusive coverage, not guessed citations.

### Inspect and validate each stage

The CLI exposes the actual JSON output and validation checks, without requiring artifact paths or `jq`. Inspection does not create a run, change drafts or commit anything. If `--run` is omitted, these commands use the latest run (even if it has not completed the requested stage); specify a run ID for historical or concurrent work.

```sh
risk-evidence stage show index --system "$SYSTEM"
risk-evidence stage show index --system "$SYSTEM" --file path/to/file.py
risk-evidence stage show index --system "$SYSTEM" --details
risk-evidence stage validate index --system "$SYSTEM"

# Explicit formats (the default is table; use JSON for scripts):
risk-evidence stage show index --system "$SYSTEM" --format json
risk-evidence stage show index --system "$SYSTEM" --file path/to/file.py --format markdown
risk-evidence stage validate index --system "$SYSTEM" --format markdown

# Available for semantic, discover, capabilities, controls and evidence:
risk-evidence stage show discover --system "$SYSTEM"
risk-evidence stage validate discover --system "$SYSTEM"

# Once sealed:
risk-evidence seal show --system "$SYSTEM" --details
risk-evidence seal validate --system "$SYSTEM"
```

Index inspection lists repositories, files, exclusions, gaps, parser methods, structural candidates and changes since the previous run. Commands with structured output default to `--format table` (aligned Markdown tables). Specify `--format json` for scripts, harnesses or complete machine-readable records; `--format markdown` is the same human-readable view. The scalar `id` helper and explicit report commands retain their dedicated output. The preferred syntax uses positional operations: `stage run/show/validate index`, `stage begin/run/show/validate/commit STAGE`, and `seal commit/show/validate`. Legacy `index create/show/validate`, bare `index` and `seal` and the legacy `--show` / `--validate` flags remain supported for compatibility; the top-level help advertises only the unified stage interface for indexing. The default format change is intentional: scripts that previously parsed stdout as JSON must now pass `--format json`. Each Markdown section explains what its output means. Pipeline results start with absolute config, registry, run and draft/committed document paths plus indexed source roots; each relevant table has its glossary directly above it, defining statuses, parser methods, candidates and other categorical values. JSON includes a separate glossary dictionary. Historical source paths are recorded locations, not archived source copies. JSON responses have additive `explanation` and `section_explanations` fields before the existing payload; persisted artifacts are unchanged. Administrative commands have readable tables too; when JSON is explicitly requested, they explain their purpose on stderr to preserve the original JSON/list/scalar shape. Markdown is a human-readable projection; use JSON for complete machine-readable artifacts. Redirect Markdown output to a file if desired. A file filter includes its candidates with line ranges; if several repositories contain that path, all matches are shown. Stage inspection identifies draft versus committed output, counts records and statuses, and includes the actual documents. Semantic Markdown shows a per-file status table, definitions for every semantic status, file interpretations, dependency locations and limitations. Initial templates are explicitly distinguished from completed semantic notes. Validation reuses the stage commit rules, including source anchors, prerequisite hashes and coverage checks. An old stage can be shown even if its sources have changed, but live validation requires the same scope and source bytes. Sealed snapshot validation checks historical integrity and linkage, not live source freshness.

### What does validate actually do?

`validate` is a **read-only pre-commit check**, not another LLM pass. For the live analysis stages it checks the existing JSON/JSONL files against the indexed source, configuration and accepted prerequisite artifact hashes, then applies the same content rules as `commit`. It does not rerun the analysis, execute the target code, change the draft or certify an AI interpretation.

| Stage | Main validation checks | Complete means |
|---|---|---|
| Index | File census and structural index agree; artifact hashes, counts and current scope match | No census gaps or structural extraction failures; fallback extraction may remain |
| Semantic | Exactly one correctly shaped note per indexed file; valid source/dependency references and hashes; explicit limitations on unresolved notes | Every file is interpreted or not relevant, with complete prerequisites |
| Discover | All structural candidates accounted for; business-function, agent/application, workflow and source links valid | Perspectives complete and candidates resolved; topology accounted for |
| Capabilities | All action sinks accounted for; valid business function, agent and workflow links; coverage for each function and workflow | No unresolved sinks/function/workflow coverage, prerequisites complete |
| Controls | Source-backed control records, valid scope IDs and per-function coverage | Each function inspected, no uncertain implementation records; zero controls may be valid |
| Evidence | Stable IDs, source links, excerpts, insurer signal matrix, finding states and proof references conform to rules | All findings inspected and not undetermined, prerequisites complete |
| Seal | Snapshot and stage artifact hashes, manifests, schemas and registry observation linkage | Historical snapshot recorded as sealed rather than provisional; live checkout not verified |

For example, semantic validation can pass the integrity checks yet return **incomplete** when every file has a valid template labelled `not_inspected`. A fully interpreted draft may validate as complete even if some AI-generated explanations are wrong. Review interpretations before committing. `commit` repeats the checks and records accepted files and their hashes so the next stage can use them. The validator stops on a failed integrity or acceptance rule and reports the error; it does not guarantee that every defect is reported in one invocation.

Validation exit codes: 0 = valid and complete under the stage rules; 2 = valid but incomplete/provisional; 1 = failed validation or unavailable output. These checks do not prove semantic correctness, that every AI function has been discovered, or production behavior. Inspection outputs are internal and may include sensitive evidence; use a selected disclosure package for external sharing.

## Repeated runs

Run the same index command whenever needed, including from a local scheduler. Each run hashes eligible files afresh and reuses structural analysis for identical content, parser and language. Use `--full` to rebuild this cache's results. Semantic reuse is suggested only for matching source and declared dependencies, configuration, protocol and known harness/model; the harness must revalidate. The explicit API `scan` command generates, validates and automatically commits stages and seals the run. It does not grant disclosure approval. No scheduler is bundled; configure your own scheduling and retain appropriate human review gates. Only structural indexing is incrementally cached automatically; semantic reuse still needs review.

```sh
risk-evidence stage runs --system "$SYSTEM"             # all system runs
risk-evidence stage runs semantic --system "$SYSTEM"    # semantic stage history
risk-evidence stage runs controls --system "$SYSTEM"    # controls stage history
risk-evidence status --system "$SYSTEM"                  # latest run
# Set RUN and OLD_RUN to actual historical run IDs from stage runs:
risk-evidence status --system "$SYSTEM" --run "$RUN"
risk-evidence findings report --system "$SYSTEM" --run "$RUN"
risk-evidence findings report --system "$SYSTEM" --run "$RUN" --format json
risk-evidence findings gaps --system "$SYSTEM" --run "$RUN"
risk-evidence findings compare --system "$SYSTEM" "$OLD_RUN" "$RUN"
risk-evidence findings evidence --system "$SYSTEM" list
risk-evidence findings evidence --system "$SYSTEM" show "$EVIDENCE_ID" --run "$RUN"
risk-evidence findings evidence --system "$SYSTEM" history "$EVIDENCE_ID"
```

**Run selection:** Stage and status commands default to the newest registered system run. Reports, gaps, evidence list/show and export preparation default to the newest sealed or provisional snapshot, even while a newer analysis is open. The terminal identifies the selected run and warns when an open run is newer. With no snapshot, these commands explain that a run must be sealed first. An explicit `--run RUN_ID` always selects that exact run; an unsealed run is rejected. Run IDs are shared across stages; `stage runs STAGE` filters the history to runs with that stage recorded, not separate stage-specific run IDs. Evidence history and export package operations are cross-run or package-based, so they do not take a run selector. Comparison takes an older snapshot run ID and optionally a newer snapshot run ID (defaults to the latest sealed or provisional snapshot).

**CLI organization:** `systems` manages registration, repos, config and models; `scan` automates the API pipeline; `assessment` publishes and refines scope-aware reports with execution logs; `stage` manages analysis and run history; `status` summarizes run progress; `seal` finalizes a snapshot; `findings` groups internal reporting, gaps, evidence, comparison and direct or optionally approved export. Use `risk-evidence COMMAND --help` or nested operation help. Older top-level commands still work but are hidden from the public help.

The registry tracks stable evidence identities, revisions and observations. A changed source or changed interpretation may update a revision; missing rediscovery is not proof of removal. Historic sealed/provisional snapshots can be read without live source access.

## Disclosure

Reports and registry data remain private until the operator chooses to share them. For this preview, create a recipient-specific local package without requiring approval:

```sh
risk-evidence findings export --system airline-risk direct --brief \
  --recipient "Example insurer" --include-source-locations
```

The command uses the latest sealed/provisional run unless `--run RUN_ID` is supplied. It writes `unreviewed.zip` under the system's `disclosures/pkg-…/` directory, returns its path and SHA-256, and explicitly records that it is not human-reviewed or approved. The direct brief ZIP is self-contained:

| File | Purpose |
| --- | --- |
| `README.md` | Start here: scope, limitations and links to the other files |
| `brief.md` | Workflow-level assessment, controls, observations and evidence confidence |
| `assessment.json` | Selected machine-readable assessment (not the private full scan) |
| `underwriting-brief.schema.json` | Assessment contract |
| `information-request.md` | Prioritized follow-up for deployment and business context |
| `information-request.json` | Linked, machine-readable questions |
| `information-request.schema.json` | Request contract |
| `manifest.json` | System/run/assessment identity, repository commits and working-tree alignment, method/model metadata, file checksums |
| `manifest.schema.json` | Manifest contract |

Inspect before sharing: source locations and eligible HTTPS repository URLs are opt-in, and free-text summaries can contain sensitive information. Raw execution logs, source excerpts, prompts and the complete repository index are excluded. No network transmission or model call is made.

To also copy the exact ZIP into a convenient local directory, name an output file or directory:

```sh
risk-evidence findings export --system airline-risk direct --brief \
  --recipient "Example insurer" --include-source-locations \
  --output ./risk-evidence-output/airline-risk.zip
# Alternatively: --output-dir ./risk-evidence-output
```

The command prints the absolute ZIP path, registry path, byte count and SHA-256; use `--format json` for scripting. `--output-dir` names the ZIP using the system and run ID. The directory is created if needed; existing ZIPs are never overwritten. Explicit exports may go into this project's examples directory, but not inside an analyzed input. Unpack selected public samples into `examples/public/reports/<system>/` only after inspecting them, then link the per-package README rather than committing private registry artifacts.

The optional approval workflow remains available for operators who want to bind a human attestation to exact package bytes:

```sh
risk-evidence findings export --system "$SYSTEM" prepare --run "$RUN" \
  --recipient "Example Insurer" --include-evidence "$EVIDENCE_ID"
risk-evidence findings export --system "$SYSTEM" review "$PACKAGE_ID"
# HUMAN terminal only:
risk-evidence findings export --system "$SYSTEM" approve "$PACKAGE_ID"
risk-evidence findings export --system "$SYSTEM" generate "$PACKAGE_ID"
risk-evidence findings export --system "$SYSTEM" history
```

The optional approval workflow writes approved bytes locally; neither export path transmits data. Approval is a local workflow gate, not authenticated enterprise identity or tamper-proof storage. Export currently supports summary selection, not arbitrary field or source artifact release.

## Development

The [test fixtures](tests/fixtures/README.md) are separate from the public examples. The tests use isolated temporary repositories, synthetic evidence and mocked model responses (no live API keys or billable requests). Git URL tests use local fixtures or loopback only. CI tests Python 3.10, 3.12 and 3.14, both source checkout and installed package with full JSON Schema validation.

```sh
# In a clean virtual environment, test the minimal source checkout:
python -m pip install 'PyYAML>=6'
PYTHONPATH=src python -m unittest discover -s tests -v

# Test the installed package with full standards dependencies:
python -m pip install '.[standards]'
python -m unittest discover -s tests -v
risk-evidence --version
risk-evidence --help
```

These tests check deterministic contracts, pipeline gates, provenance, reconciliation, historical storage, export approval and mocked API behavior. They do not measure LLM interpretation accuracy or independently certify a target system.

- [Architecture and design](docs/design-decisions.md)
- [Stage and artifact contracts](skills/risk-evidence/references/staged-analysis.md)
- [Insurer investigation protocol](skills/risk-evidence/references/insurer-protocol.md)
- [Examples](examples/README.md)
- [Public repository trial](docs/public-repo-trial.md) (earlier exploratory analysis)
- [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Schemas and the versioned 13-heading, 46-signal questionnaire are bundled in `src/risk_evidence/`. All canonical evidence is JSON/JSONL; Markdown reports are views. The supplied AIUC-1 reference mappings are annotations, not independently verified compliance mappings.

### Automated source review and offline HTML

A direct brief export can optionally run a separate model-assisted source review. It checks recorded workflow claims against indexed source and lists human review actions in `review.md` and `review.json`. The package also includes `index.html`, a self-contained offline view. The review is preliminary; it does not establish deployment or control effectiveness. Unmapped items and completeness require human review. Source files must still match their indexed hashes. Review the package before sharing: generated text can contain confidential information.

```sh
risk-evidence findings export --system trading-risk direct --brief \
  --recipient "Example insurer" --include-source-locations \
  --automated-review --provider openai --model MODEL_ID \
  --max-requests 30 --max-input-chars 6000000 \
  --output ./risk-evidence-output/trading-reviewed.zip
```

This explicit option sends the assessment and source material requested by the model to the API provider and incurs charges. Requests and input bytes are bounded; output tokens and cost vary. Out-of-scope or malformed model items are discarded, and missing or ambiguous claims are marked not reviewed for a human to inspect. If no source is read, unsupported conclusions are downgraded. Coverage warnings are included in the review. If the provider call fails or exceeds the budget, no reviewed package is produced. Ordinary exports do not initiate this review or call an API. Existing package formats remain supported.

Review format 1.1 links each reviewed assessment claim to recorded evidence IDs and source pages actually read for that workflow. Source references identify the page and line range returned by the source reader; they do not prove the model's interpretation. Evidence IDs are derived from recorded evidence entity links and risk proof, not inferred from matching text. A claim with no recorded evidence link remains visible in the human review queue. Proposed corrections use model-supplied issue keys to group related claim results; groups still require human verification. Review conclusions are separate from the assessment and do not automatically change it. The brief flags unresolved proposed corrections, and earlier review packages remain readable.

Reviewed portable exports include `reconciled-assessment.json` and `reconciled-assessment.schema.json`. The versioned projection binds each claim/workflow pair to its original review item, evidence IDs and source references using hashes of the exact assessment and review. The `human_review` field is `required` for corrections, inconclusive items and items not reviewed, and `recommended` for source-supported items. The schema also allows `optional`, but the current generator does not assign it. `source_review_status` is initially `not_reviewed` until a separate source re-check is implemented. This projection does not re-check the source, accept a correction or record a human decision. Evidence entity links are associations and do not by themselves establish that an evidence record proves a claim. Earlier packages remain supported.

### Risk-based test objectives for Testgap

A portable insurer brief export also includes `test-objectives.json` and
`test-objectives.schema.json`. Generate these for a current or older run with:

```bash
risk-evidence findings export --system crm-risk direct --brief \
  --run RUN_ID --recipient "Example insurer" --output-dir ./exports
unzip ./exports/crm-risk-RUN_ID-insurer.zip -d ./exports/crm-risk-RUN_ID
```

The extracted package includes `test-objectives.json` and its schema alongside the assessment and manifest. The JSON is a versioned interface for Testgap. Its `assessment_sha256` is the
SHA-256 of the exact `assessment.json` bytes in the ZIP; system, run,
assessment, producer and repository revisions identify its source. Repository
commits do not establish that a dirty worktree matches that commit; consult the
package manifest. Objective IDs and evidence IDs refer to that assessment;
control source locations are included only when source locations were requested.

An objective is a candidate statement of behavior to establish. A test case is
an executable or manual procedure and its assertions. Evidence of a passing
test additionally requires a trustworthy execution result for an identified
revision and environment. This artifact supplies neither tests nor test results.

The current generator uses selected risk observations and their triggered
underwriting criteria, plus a conservative name match for identified approval,
stop and permission controls. Expectations are proposed underwriting questions
or inferred from an implementation claim; they are not verified requirements.
A linked control is associated with the risk, and may not implement the
particular expectation. This version does not extract documented requirements
as a separate origin or cover every risk, control, action, or insurer question.
Empty objectives mean no supported candidates were generated, not that the
system has no risks or test gaps. Review scope, applicability, expected behavior,
control links, and scenario categories before use. The brief limits the number
of risk observations; consequently this artifact is not a comprehensive test
plan. Findings and tests may also exist outside the inspected repositories.

IDs are deterministic hashes of the system ID and either the source risk ID and
criterion ID, or the control ID and criterion ID. List ordering and wording do
not change IDs; changing the system, source IDs or criterion does. Upstream
risk and control IDs may change across scans when discovery or matching changes;
there is no semantic cross-run matching or guarantee that IDs survive renames,
workflow splits, or control restructuring. Compare entity links and provenance,
not IDs alone. Generation uses fixed templates and no additional model call.
Historical ZIPs remain readable without this optional artifact; re-export an
available run to generate it from its selected assessment. Review exported
content before sharing, including free text and any requested source locations.
