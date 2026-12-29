# Stage and artifact contracts

## Running the pipeline

Use `--system SYSTEM` with the registered ID. Tables are the default human-readable format. Harnesses should explicitly pass `--format json` when consuming CLI output programmatically; explanatory fields, glossary and location references are outside canonical stored artifacts. Substitute `--config CONFIG` for custom output directories.

1. `init` registers local paths or explicitly supplied Git URLs (cloned once to separate local checkouts); `repos` can update them. A system config may also list separately supplied documents. Use a private system directory. Managed URL checkouts occupy its reserved `checkouts/` subdirectory, while run artifacts and registry data remain outside every checkout.
2. `stage run index --system SYSTEM` runs locally without a model or separate commit, creates a new run and writes file census, content hashes, Git metadata, exclusions/gaps and structural parser results. Save the resulting run ID. Exit code 2 means incomplete index. Use `stage show index --system SYSTEM --run RUN` to inspect the file census, parser status and candidate counts, `stage show index --system SYSTEM --run RUN --file PATH` for individual candidates, and `stage validate index --system SYSTEM --run RUN` to check index integrity and freshness; census completeness does not mean semantic completeness.
3. For each of semantic, discover, capabilities (actions alias), controls and evidence, in that order (protocol 2):
   - Run `stage --system SYSTEM --run RUN begin STAGE`. Record actual `--harness` and `--model` when known. The response contains draft location, required files and accepted input artifact references. The CLI reports model preferences; host switching is outside its control.
   - Read the required drafts and preceding artifacts. Inspect relevant indexed local source, including documentation. Complete required records with the correct JSON shapes and source anchors. Use the previous snapshot hints and semantic reuse candidates only after revalidation.
   - Run `stage --system SYSTEM --run RUN show STAGE` and `stage --system SYSTEM --run RUN validate STAGE` to inspect and validate the draft before committing. These do not change the run. Validation checks schemas, exact source and dependency references, artifact/configuration freshness and stage-specific coverage rules (listed in the command output); it does not redo semantic analysis or assess whether a model interpretation is factually correct. Exit 0 means valid and complete, exit 2 means valid but incomplete, exit 1 means invalid/unavailable.
   - Run `stage --system SYSTEM --run RUN commit STAGE`. The CLI validates structure, source citations, predecessor artifacts, scope/config freshness, and coverage obligations. Correct validation errors rather than bypassing them. If an unresolved gap cannot be eliminated, use explicit `--allow-partial` on the relevant commits and downstream begins/commits. Partial state propagates.
4. `seal commit --system SYSTEM --run RUN` verifies and records a snapshot and publishes a portable three-scope baseline. Use `assessment build --system SYSTEM --run RUN` if publication needs retrying after seal; use `assessment show/report/requests/history/validate/logs` to inspect it. Use `--allow-partial` only for explicitly provisional snapshots. Review `seal show --system SYSTEM --run RUN --details`, `seal validate --system SYSTEM --run RUN`, `report` and `gaps`. Snapshot validation checks historical artifact integrity and linkage, not live sources. If source or configuration changes during analysis, create a new index run; do not modify committed artifacts.

For model-assisted stages (not index), for explicit API execution instead of a host harness, `stage run STAGE --system SYSTEM` generates and validates a draft using the configured OpenAI or OpenRouter provider. It does not commit. The operator must authorize source transmission and configure credentials; never read or print `.env` in the harness. See the README for limits and credential precedence.

The generated drafts are the operational templates; the package schemas and validators are versioned with the CLI. Read the complete CLI error and use the supplied input paths.

| Stage | Main accepted artifacts |
|---|---|
| Index | source-index.json, structural-index.json, index-delta.json, index-manifest.json |
| Semantic | semantic-index.json |
| Discover | function-discovery.json (business functions, agents/applications, workflows) |
| Capabilities | action-inventory.json (capability records with function/agent/workflow IDs) |
| Controls | control-inventory.json (mechanisms, scope, enforcement, coverage) |
| Evidence | evidence.jsonl, function-findings.json, system-inventory.json |
| Seal | snapshot/evidence.jsonl, function-findings.json, system-inventory.json, relationships.json, requirements.json, coverage.json, run-manifest.json |

Stage manifests and registered digests are the authority for accepted artifacts. Snapshot reports are separate read-only projections; disclosure is not an analysis stage.

## Protocol 2 business topology and controls

Business functions describe business outcomes, not code functions, individual model calls or deterministic plumbing. Populate `functions` with business functions; populate `agents` with agent/application IDs, function IDs and source references, and `workflows` with agent IDs, function IDs and source references. Share IDs rather than cloning a shared agent. Candidate dispositions refer to business functions. Use the capabilities stage (stored as actions) to record action/capability IDs, function_ids, agent_ids, workflow_ids, effects and autonomy; reconcile every function, workflow and structural sink, including reads and content generation. Populate controls with stable IDs, target_ids (business function, agent, workflow or capability), enforcement type, implementation_state, source anchors and limitations. Optional signal_ids map to insurer signals. Record per-business-function control coverage even when no control is found. A prompt-only instruction is not a code enforcement gate. Eligibility for individual insurer questions varies: justify not_applicable from scope evidence. Do not fabricate a control simply to satisfy a questionnaire.

New index runs use protocol 2, legacy runs keep their original protocol. Do not repurpose old function IDs as business outcomes; start a new baseline.

## Semantic examination

Analyze all indexed files, including README, PRDs, API docs, architecture, workflow, CI, tests, configuration and dependency manifests. Record meaning, relevant symbols, dependency references, limitations, or why a file is irrelevant. A structural keyword is not evidence of enforcement. Locate real call paths, control gates, error/fallback handling, version and trust boundaries. Read model and tool definitions as data; do not run them.

Use previous interpretation suggestions only after checking all declared dependencies and neighboring changed files. Model matching is necessary but not sufficient. Large files, dynamic registrations and unsupported formats remain explicit gaps when their meaning cannot be determined.

### Assess control relationships

Trace the control from each relevant action to the effect, including timing,
configuration, alternate paths and error handling. Record each supported
scope independently. A workflow association alone is insufficient to infer
execution. Describe what the mechanism prevents, detects, contains or helps
recover from, and which exposure remains. Treat prompt guidance, planned
controls and enforced code separately. Record conflicting evidence and
unresolved applicability in limitations. In flow-first evidence, use the
flow-risk schema for action-specific assessments and cite the corresponding
one-based positions in the risk record's sources.

## Domain vocabulary

When prior-snapshot-hint.json contains approved_ontology or candidate_ontology, use that pinned version
in discovery and capabilities. Treat candidate_ontology as unapproved. Recheck all claims against current sources.
In function-discovery.json include ontology_mapping with the integer version
and one link per node in functions, agents and workflows. Supply group, node_id,
concept_ids and rationale. Functions can reference BUSINESS_FUNCTION, CAPABILITY
or SUB_CAPABILITY. Agents can reference AGENT, APPLICATION or ACTOR. Workflows reference
WORKFLOW. Explain unmatched nodes with an empty concept_ids array. Omit the
mapping for unversioned runs. Never approve on the operator's behalf.

## Independent discovery perspectives

Define a function as a distinct AI-supported business job with an intended outcome and execution boundary, not a method, model, tool or repository. One job can span several repos. Split jobs or describe variants when autonomy, privilege or effects differ materially. Confirm ambiguous boundaries with engineering owners.

- **Intent / top-down:** derive candidates from PRDs, README, user workflows, API and deployment docs, configs, user-supplied catalog. Documented-only work stays a candidate rather than proven deployed functionality.
- **Forward / ingress:** independently enumerate routes, handlers, workflows, CLI, queues, schedules, model invocations, plugin declarations and agent/tool registration. Follow execution to effects; examine alternate and failure paths.
- **Backward / egress:** independently enumerate consequential sinks (payments, messages, CRUD, permissions, network, filesystem, sensitive data, model/tool calls); trace backward to triggering jobs. Distinguish reachable writes from simulation, read-only and unused tools.

Reconcile the lists against source anchors and all structural candidates, including non-functions. Then examine unassigned sinks and unexplained paths, not just the initial list. Record unresolved, excluded and non-AI candidates with reasons. Register stable function/action identities and consult prior-snapshot hints.

Static analysis cannot guarantee semantic exhaustiveness: dynamic plugins, hosted services, missing repos, runtime routing, deployment flags and generated code may hide functions. Keep coverage conditional on enumerated, scoped observable surfaces. Do not claim a system-wide completeness percentage.

## Evidence

Read the [insurer protocol](insurer-protocol.md) and use `signals` to inspect the current catalog. Each discovered function gets one row per signal. Evidence can be reused across functions only after applicability is established. Cite indexed local paths, content hashes, commits and line ranges; never fabricate proof, tests or human reviewers. Track adverse observations and contradictions. Distinguish code existence from actual enforcement and production activation.

Use stable evidence identity keys for the underlying mechanism or claim, not the run, description, line number or commit. Reuse prior IDs when the same mechanism persists; use `risk-evidence findings id SYSTEM CATEGORY IDENTITY_KEY` for evidence IDs. At seal, revision changes track changed claim or citation provenance. Missing rediscovery is not confirmed removal. Registry state persists outside the codebase.

For disclosure, use a separate frozen and reviewed summary package. A human must approve its exact digest in the terminal. Never share the internal report or complete registry by default.
