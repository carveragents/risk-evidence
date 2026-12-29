# Review a domain ontology before assessing risk

Both scan profiles select an ontology after semantic analysis and before
starting discovery. Selection is per registered system across all repositories.
An approved version takes priority, followed by the newest in-review version,
then the newest draft. Rejected and superseded proposals are excluded from new
selections. If none qualifies, the scanner extracts a draft using the discovery
model and indexed sources. Light scans share the remaining API budget with
extraction. Reuse skips extraction calls. The execution log records the version,
review state and request usage.

Discovery and capabilities share a fixed version and review state across retries.
Drafts are explicitly labeled as candidates for independent source verification.
No scan approves a proposal. Resuming an existing discovery stage keeps its
original inputs, including historical runs without a binding. A completed run
is never reopened by scan. Manual stage commands continue to bind only the
approved version unless a scan has already selected a version for that run.

## Concept boundaries

The system is the registry root. A domain groups business functions. Functions
describe outcomes and workflows describe execution paths. A workflow can involve
several reasoning agents and deterministic applications. They perform reusable
capabilities, which can contain narrower sub-capabilities or actions directly.
Actions operate on entities, cross integrations, produce events and change
states. Actors can trigger work. Constraints restrict behavior.

[Boundary questions and counterexamples](../src/risk_evidence/ontology_boundaries.py)
guide the model for all 14 types. [Tests](../tests/test_ontology_boundaries.py)
exercise missing links, invalid edge directions and shared responsibilities.
Impossible typed edges, invalid references and hierarchy cycles fail validation.
Missing expected connections produce review gaps. These can be legitimate
scope limitations. The review does not infer missing edges or establish that
a label is semantically correct. The readable view also checks older versions
without changing them. Explicit extraction creates a new version using the
current prompt even when a prior ontology exists.

## Evidence status corrections

An IMPLEMENTED claim requires an implementation, configuration or database
schema citation. When a generated claim lacks that evidence, the extractor
uses TEST_ONLY for tests alone, DECLARED_ONLY for documentation or specifications
with or without tests, and INFERRED for uncertain support. It preserves
CONFLICTING and INFERRED judgments. These checks use citation types. Reviewers
still need to verify that the cited material supports the claim.

Corrections appear on stderr and in the draft limitations. The JSON fields
`payload.audit.status_corrections` and `payload.requires_review` identify
affected concepts. The relationship pass receives the corrected statuses.
Invalid references and line ranges still fail validation. Manual imports
require consistent statuses and are never silently rewritten.

## Read the latest version

```sh
risk-evidence ontology show --system crm-risk
risk-evidence ontology show --system crm-risk --concept approve_pending_task
risk-evidence ontology show --system crm-risk --details | less
```

Show defaults to the newest version, including drafts. Use a key from the summary
for --concept. Pass --format json for machine-readable output.

## Create and inspect a draft

```sh
SYSTEM=crm-risk
risk-evidence ontology extract --system "$SYSTEM" --model gpt-6.1-terra --format json > candidate.json
risk-evidence ontology history --system "$SYSTEM"
VERSION=$(jq -r .version candidate.json)
risk-evidence ontology show --system "$SYSTEM" --version "$VERSION"
```

Use --run to select a run explicitly. Sealed and provisional runs also work
when the configuration and indexed sources still match. Extraction reads the
committed semantic index without reopening the run. Approval applies to future
discovery stages and leaves existing assessment results unchanged. Keep redirected output outside the
indexed repositories. The registry stores the full version even without redirection.
Use the same provider and model configuration as discovery. API limits default
to 35 requests, 6 million input characters and 16,000 output tokens per response.
Concepts and relationships use separate responses with a shared request and
input budget. Short catalog IDs are expanded into full source references before
storage. Only a fully validated graph creates a version. If either pass reaches
the output limit, rerun extraction on the same run with a larger supported
--max-output-tokens value. Both passes restart. The full semantic index and catalog must fit. Extraction does not sample away files
or claim every catalog entry was inspected. A failed call creates no version.

Inspect payload.graph for business functions, agents, workflows, domains,
capabilities, sub-capabilities, actors, entities, actions, states, events,
constraints and integrations. CONTAINS and PART_OF describe hierarchy. Evidence
references use source ID, repository-relative path and file digest, plus optional
line bounds and symbol. Inspect payload.scope for revisions, inventory gaps and
unprocessed semantic files. Compare possible_duplicates, requires_review and
changes with the source. A valid reference establishes file identity and bounds.
A reviewer still needs to verify the symbol, interpretation and relevance.

## Review and decide

Use the version you actually inspected. Review and approval record local operator
attestations under the system registry's filesystem permissions. Reviewer names
are self-reported. There is no external identity or role service.

```sh
risk-evidence ontology review --system "$SYSTEM" --version "$VERSION" \
  --reviewer "$USER" --reason "Opened source review"
# After checking the evidence, replace the reason with your own decision.
risk-evidence ontology approve --system "$SYSTEM" --version "$VERSION" \
  --reviewer "$USER" --reason "Checked domain boundaries and citations"
```

Use reject instead of approve to decline a proposal. Ambiguities, contradictions
and CONFLICTING concepts block approval. For corrections, extract the graph,
edit it and submit a new draft. Keep keys stable across renames or reclassification.
For a merge or split update links and cite all resulting concepts. Every missing
previous key requires an explicit --retire KEY on approval. The old version remains
available. A proposal based on a superseded version cannot be approved.

```sh
jq '.payload.graph' candidate.json > graph.json
risk-evidence ontology catalog --system "$SYSTEM" --format json > sources.json
# Edit graph.json using the indexed reference_id values in sources.json.
risk-evidence ontology extract --system "$SYSTEM" --file graph.json
```

A local harness can also create graph.json from the
[graph schema](../src/risk_evidence/schemas/domain-ontology.schema.json) and
[extraction instructions](../src/risk_evidence/ontology.py). Manual imports
perform the same reference checks without calling a provider.

## Reuse and compare

Discovery pins the selected version when the stage begins. Changes
approved later apply to future discovery runs. The capabilities stage reuses
the same vocabulary. Discovery records the mapping in function-discovery.json.
Each business node must reference compatible IDs from that version or explain an empty
match. New observations cannot edit an approved definition. No ontology review
constitutes verification of operational controls or deployment.

Run extract twice without --file on the same run for independent model
requests, then compare their actual version numbers.

```sh
risk-evidence ontology compare --system "$SYSTEM" --version 1 --other 2
```

Compare checks source fingerprints and reports added, missing and modified
concepts, changed citations, relationships and review notes. Keys determine
identity within a system. Similar spellings only trigger review suggestions.
A shared fingerprint does not establish accuracy or stability. Check model,
provider, prompt and base version before interpreting differences. Historical
runs without a binding remain unversioned. The SQLite tables store immutable
proposal payloads, append-only review events and per-run bindings. The CLI
does not provide tamper protection against direct database edits.
