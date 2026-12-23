# Stage and artifact contracts

## Running the pipeline

1. `init` registers local paths or explicitly supplied Git URLs (cloned once to separate local checkouts); `repos` can update them. A system config may also list separately supplied documents. Use a private output directory outside all checkouts.
2. `index --config CONFIG` creates a new run and writes file census, content hashes, Git metadata, exclusions/gaps and structural parser results. Save the resulting run ID. Exit code 2 means incomplete index. Inspect source-index.json and structural-index.json; census completeness does not mean semantic completeness.
3. For each of semantic, discover, actions and evidence, in that order:
   - Run `stage --config CONFIG --run RUN begin STAGE`. Record actual `--harness` and `--model` when known. The response contains draft location, required files and accepted input artifact references. The CLI reports model preferences; host switching is outside its control.
   - Read the required drafts and preceding artifacts. Inspect relevant indexed local source, including documentation. Complete required records with the correct JSON shapes and source anchors. Use the previous snapshot hints and semantic reuse candidates only after revalidation.
   - Run `stage --config CONFIG --run RUN commit STAGE`. The CLI validates structure, source citations, predecessor artifacts, scope/config freshness, and coverage obligations. Correct validation errors rather than bypassing them. If an unresolved gap cannot be eliminated, use explicit `--allow-partial` on the relevant commits and downstream begins/commits. Partial state propagates.
4. `seal --config CONFIG --run RUN` verifies and records a snapshot. Use `--allow-partial` only for explicitly provisional snapshots. Review `report` and `gaps`. If source or configuration changes during analysis, create a new index run; do not modify committed artifacts.

The generated drafts are the operational templates; the package schemas and validators are versioned with the CLI. Read the complete CLI error and use the supplied input paths.

| Stage | Main accepted artifacts |
|---|---|
| Index | source-index.json, structural-index.json, index-delta.json, index-manifest.json |
| Semantic | semantic-index.json |
| Discover | function-discovery.json |
| Actions | action-inventory.json |
| Evidence | evidence.jsonl, function-findings.json, system-inventory.json |
| Seal | snapshot/evidence.jsonl, function-findings.json, system-inventory.json, relationships.json, requirements.json, coverage.json, run-manifest.json |

Stage manifests and registered digests are the authority for accepted artifacts. Snapshot reports are separate read-only projections; disclosure is not an analysis stage.

## Semantic examination

Analyze all indexed files, including README, PRDs, API docs, architecture, workflow, CI, tests, configuration and dependency manifests. Record meaning, relevant symbols, dependency references, limitations, or why a file is irrelevant. A structural keyword is not evidence of enforcement. Locate real call paths, control gates, error/fallback handling, version and trust boundaries. Read model and tool definitions as data; do not run them.

Use previous interpretation suggestions only after checking all declared dependencies and neighboring changed files. Model matching is necessary but not sufficient. Large files, dynamic registrations and unsupported formats remain explicit gaps when their meaning cannot be determined.

## Independent discovery perspectives

Define a function as a distinct AI-supported business job with an intended outcome and execution boundary, not a method, model, tool or repository. One job can span several repos. Split jobs or describe variants when autonomy, privilege or effects differ materially. Confirm ambiguous boundaries with engineering owners.

- **Intent / top-down:** derive candidates from PRDs, README, user workflows, API and deployment docs, configs, user-supplied catalog. Documented-only work stays a candidate rather than proven deployed functionality.
- **Forward / ingress:** independently enumerate routes, handlers, workflows, CLI, queues, schedules, model invocations, plugin declarations and agent/tool registration. Follow execution to effects; examine alternate and failure paths.
- **Backward / egress:** independently enumerate consequential sinks (payments, messages, CRUD, permissions, network, filesystem, sensitive data, model/tool calls); trace backward to triggering jobs. Distinguish reachable writes from simulation, read-only and unused tools.

Reconcile the lists against source anchors and all structural candidates, including non-functions. Then examine unassigned sinks and unexplained paths, not just the initial list. Record unresolved, excluded and non-AI candidates with reasons. Register stable function/action identities and consult prior-snapshot hints.

Static analysis cannot guarantee semantic exhaustiveness: dynamic plugins, hosted services, missing repos, runtime routing, deployment flags and generated code may hide functions. Keep coverage conditional on enumerated, scoped observable surfaces. Do not claim a system-wide completeness percentage.

## Evidence

Read the [insurer protocol](insurer-protocol.md) and use `signals` to inspect the current catalog. Each discovered function gets one row per signal. Evidence can be reused across functions only after applicability is established. Cite indexed local paths, content hashes, commits and line ranges; never fabricate proof, tests or human reviewers. Track adverse observations and contradictions. Distinguish code existence from actual enforcement and production activation.

Use stable evidence identity keys for the underlying mechanism or claim, not the run, description, line number or commit. Reuse prior IDs when the same mechanism persists; use `risk-evidence id SYSTEM CATEGORY IDENTITY_KEY` for evidence IDs. At seal, revision changes track changed claim or citation provenance. Missing rediscovery is not confirmed removal. Registry state persists outside the codebase.

For disclosure, use a separate frozen and reviewed summary package. A human must approve its exact digest in the terminal. Never share the internal report or complete registry by default.
