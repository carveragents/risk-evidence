# Risk Evidence

Local technical evidence collection for insurance underwriting of AI systems. It documents evidence **per business function**, linking agents, applications, workflows, capabilities and controls to source evidence. It does not calculate risk scores, determine insurability, or certify compliance.

**Version 0.4.0 · Early open-source implementation.** Run the deterministic CLI with a coding-agent harness (Codex, Claude Code, etc.) or explicitly use the OpenAI/OpenRouter API for model-assisted stages. The incremental index, staged validation, persistent registry, historical queries and local approval-gated summary export are implemented. See [known limitations and remaining work](TODO.md).

## Pipeline overview

Every run starts with indexing. The CLI enforces the stage order; the model-assisted stages cannot consume uncommitted upstream drafts.

```mermaid
flowchart TB
  source["REGISTER SYSTEM<br/>Local repositories or Git URLs"]
  index["1 · INDEX<br/>Files, hashes, structural candidates"]
  semantic["2 · SEMANTIC<br/>Meaning of code, docs, tests and config"]
  discover["3 · DISCOVER<br/>Business functions, agents and workflows"]
  capabilities["4 · CAPABILITIES<br/>Actions, autonomy and effects"]
  controls["5 · CONTROLS<br/>Enforcement, limits and protected scope"]
  evidence["6 · EVIDENCE<br/>46 signals per business function"]
  seal["7 · SEAL<br/>Accepted, hash-checked snapshot"]
  internal["INTERNAL REVIEW<br/>Reports · gaps · run comparison"]
  disclosure["APPROVED DISCLOSURE<br/>Select evidence → human approval → local export"]

  source --> index --> semantic --> discover --> capabilities --> controls --> evidence --> seal
  seal --> internal
  seal --> disclosure

  classDef local fill:#e6edf7,stroke:#50678c,color:#172c4c,stroke-width:1.5px
  classDef assisted fill:#e8f3f1,stroke:#398476,color:#164a43,stroke-width:1.5px
  classDef review fill:#fff1d9,stroke:#ad7829,color:#583b11,stroke-width:1.5px
  class source,index,seal local
  class semantic,discover,capabilities,controls,evidence assisted
  class internal,disclosure review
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

The CLI does not proceed past uncommitted prerequisites. Index and seal run locally without a model. JSON/JSONL files are the canonical outputs; the table and Markdown views are for review. Findings reports open with a per-business-function evidence-status summary and compact signal tables. Linked evidence and review-context sections hold the original IDs, source references, hashes, methods, test details and limitations without repeating them in every finding.

## Example assessment reports

Start with **real public agent repositories**. Each historical sample uses actual source references and a pinned Git commit, with two selected business functions and 92 insurer-signal findings. These are bounded static pilots, not full protocol-2 scans or production assurances.

| Public repository | Selected functions | Sample reports |
| --- | --- | --- |
| [OpenAI customer service demo](https://github.com/openai/openai-cs-agents-demo) | Airline FAQ, simulated compensation | [Markdown](examples/public/reports/cs-demo-report.md) · [JSON](examples/public/reports/cs-demo-report.json) |
| [LangChain executive AI assistant](https://github.com/langchain-ai/executive-ai-assistant) | Email reply, calendar invitation | [Markdown](examples/public/reports/executive-assistant-report.md) · [JSON](examples/public/reports/executive-assistant-report.json) |

For an insurer-facing overview, see the [executive assistant evidence brief](examples/public/reports/executive-assistant-insurer-brief.md), based on a separate later provisional four-function run. It is a manually curated public-repository demonstration, not an approved disclosure.

[Complete example CLI walkthrough](examples/README.md) · [Pinned revisions and reproducibility](examples/public/README.md).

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

New registrations include an explicit analysis configuration. For example, set the semantic model to the preferred `gpt-6.1-terra` if it is accessible to your OpenAI API project (the CLI itself retains provider-neutral `inherit` defaults):

```yaml
analysis:
  depth: standard
  max_files: 20000
  max_file_bytes: 2000000
  execution:
    mode: harness
    provider: openai
    model: inherit
  models:
    semantic: gpt-6.1-terra
    discover: inherit
    actions: inherit
    controls: inherit
    evidence: inherit
```

Existing users can add missing fields with `risk-evidence systems config --system SYSTEM defaults`. This preserves explicit preferences; create a fresh index after changing analysis configuration. `inherit` resolves through the default model, provider environment, or most recent committed API stage using the same provider in this run; in harness mode the harness selects its own model. The `mode` field documents preference; explicit `stage run` invokes API mode for model-assisted stages and `stage begin` remains a template-only operation.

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
| 6. `evidence` | Collect the insurer's 13 groups of signals per business function | `evidence.jsonl`, `function-findings.json` |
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

**7. Seal and review** — register the accepted assessment, inspect and validate the snapshot, then generate an internal findings report. External sharing is a separate [approval workflow](#disclosure).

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
risk-evidence systems config --system support model semantic gpt-6.1-terra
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

An untouched draft initialized without harness/model metadata can be adopted; an empty failed API draft in any stage can be retried with a different model or provider. Drafts already populated by a model or operator must retain their recorded provenance or use a new run. The `analysis.execution` configuration selects the default provider and model. CLI `--provider` and `--model` override per-stage preferences, followed by matching provider defaults and provider-specific environment variables. If those are all `inherit` or absent, the runner inherits the model from the latest committed prerequisite stage using the same API provider within this run. With no such model it fails before making an API request, rather than guessing a default. Legacy string stage preferences remain valid; a stage can also use a `{provider, model}` mapping. For model-assisted stages, `stage run` explicitly selects API execution; `begin` still only initializes drafts. Changing config after indexing requires a fresh index run. Use a model available to your account. API calls are billable. The default limits are 100 requests, 8 MB cumulative serialized request bytes, and 16,000 output tokens per request; use `--max-requests`, `--max-input-chars`, and `--max-output-tokens` to adjust. The request limit is not a monetary cap. There are no automatic network retries. A valid but incomplete draft exits 2; failures exit 1 and are not committed. The generated `api-run.json` records actual model identifiers, token usage, request counts, prompt version and draft hashes and is retained on commit. An API run can be reviewed exactly like a harness draft.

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

API stage responses accept direct schema-shaped documents or an unambiguous filename-keyed envelope. If formatting is incorrect, a bounded repair request reformats the existing response. For non-semantic API stages, `drafts/STAGE/api-response.json` is a private, **unvalidated** checkpoint of the model-produced JSON; it is not committed or exported. Retry can reuse the response if its run, model, inputs, template and prompt version match. Capability processing restores the exact action-sink anchors from the committed structural index, preserves additional model citations for validation, and records omitted sinks as unresolved. If the API metadata is missing, the draft has not been accepted; retry the stage run using the same run and model instead of committing the initial template. If a complete or partial draft has already been generated, a subsequent stage run performs a fresh analysis.

Evidence collection uses bounded batches of at most ten signals for one business function at a time. A saved legacy response is reused where its individual findings pass validation. Proof source context is reconstructed from validated references; missing inspection scope cannot establish absence. Each batch is privately checkpointed in `api-evidence-batches.json` and can be reused on retry if the input binding matches. Missing or rejected rows remain explicitly unresolved, so an incomplete assessment exits 2 and requires further review or explicit provisional acceptance. If an API budget is exhausted, retry `risk-evidence stage run evidence --system SYSTEM --debug` using the same run, provider and model. Per-invocation budgets reset and matching saved batches are reused. To explicitly allow more serialized input bytes, add `--max-input-chars 16000000`; this can increase billable API usage. The per-request payload safety limit remains fixed.

Discovery also reconciles generic topology nominations (business functions, agents/applications, workflows, controls and capabilities) without double-counting them. Exact compatible aliases are retained in a topology review ledger; ambiguous nominations get a focused source-backed review, and any distinct/uncertain topology lead blocks completeness. Capability/control nominations may be deferred to their dedicated stages. The unvalidated post-processing result is saved in `api-processed.json` for troubleshooting if validation fails.

Discovery reconciles every indexed structural candidate against a deterministic ledger. The model provides dispositions rather than authoritative IDs, and missing or unresolved decisions receive a bounded follow-up review. Any remaining unresolved candidate is retained as an explicit coverage gap; incomplete drafts return exit code 2 and are not committed automatically.

For troubleshooting, append `--debug` to the command to print a Python stack trace on failure, for example `risk-evidence stage run discover --system support --debug`. Tracebacks exclude local variable dumps and chained raw provider messages; they may contain private paths or source-derived values and should not be shared unreviewed.

The semantic runner reads all indexed eligible text in chunks (binary or likely-secret sources are marked inconclusive). Later stages use a bounded indexed-source reader and existing artifact templates. Secret scanning is heuristic; review scope and data policies before use. This first API runner has only offline mocked validation, not a live provider test or measured semantic quality. Large downstream stages may exceed the limits; do not treat validity as factual correctness. The structural index remains incremental; API semantic generation currently reanalyzes the complete eligible source set. Unattended scheduling and whole-pipeline orchestration remain backlog items.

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

Validation exit codes: 0 = valid and complete under the stage rules; 2 = valid but incomplete/provisional; 1 = failed validation or unavailable output. These checks do not prove semantic correctness, that every AI function has been discovered, or production behavior. Inspection outputs are internal and may include sensitive evidence; use the approval-gated export process for external sharing.

## Repeated runs

Run the same index command whenever needed, including from a local scheduler. Each run hashes eligible files afresh and reuses structural analysis for identical content, parser and language. Use `--full` to rebuild this cache's results. Semantic reuse is suggested only for matching source and declared dependencies, configuration, protocol and known harness/model; the harness must revalidate. The API runner supports headless draft generation, but no scheduler or automatic approval/commit service is bundled. Configure your own scheduling and retain the review gates. Only structural indexing is incrementally cached automatically; semantic reuse still needs review.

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

**CLI organization:** `systems` manages registration, repos, config and models; `stage` manages analysis and run history; `status` summarizes run progress; `seal` finalizes a snapshot; `findings` groups internal reporting, gaps, evidence, comparison and approval-gated export. Use `risk-evidence COMMAND --help` or nested operation help. Older top-level commands still work but are hidden from the public help.

The registry tracks stable evidence identities, revisions and observations. A changed source or changed interpretation may update a revision; missing rediscovery is not proof of removal. Historic sealed/provisional snapshots can be read without live source access.

## Disclosure

Reports and registry data are private. Prepare a recipient-specific package containing explicitly selected evidence summaries, review it, and have a human approve the exact digest in an interactive terminal.

```sh
risk-evidence findings export --system "$SYSTEM" prepare --run "$RUN" \
  --recipient "Example Insurer" --include-evidence "$EVIDENCE_ID"
risk-evidence findings export --system "$SYSTEM" review "$PACKAGE_ID"
# HUMAN terminal only:
risk-evidence findings export --system "$SYSTEM" approve "$PACKAGE_ID"
risk-evidence findings export --system "$SYSTEM" generate "$PACKAGE_ID"
risk-evidence findings export --system "$SYSTEM" history
```

This writes approved bytes locally; it never transmits them. Approval is a local workflow gate, not authenticated enterprise identity or tamper-proof storage. Export currently supports summary selection, not arbitrary field or source artifact release.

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
