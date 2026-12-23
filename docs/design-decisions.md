# Risk Evidence — design decisions

## Boundaries

Collect technical evidence, not risk scores, premiums, certification or legal conclusions. The system is the registration boundary; each distinct AI job is the investigation boundary. Multiple repos can implement the same job, and one repo can implement jobs with materially different autonomy. Preserve the difference between code, company claims, observed tests and verified production deployment.

The deterministic Python backend provides file and structural indexing, stage admission, integrity validation, identity/history, reports and local summary disclosure. A host agent performs semantic investigation. An explicitly supplied Git URL during registration may create a dedicated local checkout under the system’s reserved `checkouts/` directory. Registry, run artifacts and disclosures occupy distinct paths; only canonical URL-managed checkouts may reside inside the system store. No implicit fetch/pull occurs during indexing or analysis. Do not execute target code, install target dependencies, modify analyzed repositories or automatically transmit results.

## Storage

First-time registration via `init` creates `system.yaml` (block YAML; legacy JSON-compatible YAML also remains readable) and a per-system SQLite registry. Each system has a private data directory at `~/.risk-evidence/systems/<system-id>/` unless `output` is set. A single global YAML is not required. `systems` enumerates both the current default and the historical `~/.risk-intelligence/systems/` location. New default registrations use the current root; historical registrations remain in place. Duplicate IDs across roots require explicit `--config`. All system-level commands accept `--system ID` (or unique display name); custom locations are addressed by explicit `--config` paths.

Registry state includes runs, stage inputs and artifacts, evidence observations/revisions, structural cache and disclosure history. JSON/JSONL snapshots preserve historical records. Accepted artifact digests detect accidental changes; they are not cryptographic signatures or authenticated storage. Historical queries use snapshots rather than rescanning sources.

## Incremental analysis

Every census re-enumerates files and hashes current eligible bytes. Git alignment compares scoped raw working bytes against HEAD blob identities without invoking Git clean filters; it is not exact Git status (normalization or smudge filters can cause differences, and file modes and excluded paths are not assessed). A deterministic content-addressed cache avoids repeating structural interpretation for unchanged content and parser versions. Python uses AST; other languages currently use a lexical pass. Every run has its own immutable-at-application-level stage records.

Previous semantic results are reusable candidates, not accepted conclusions: check source/dependency digests, scope, configuration, actual harness/model and protocol. The host must re-evaluate relevance and newly introduced dependencies. Function IDs and evidence IDs must be reconciled with previous runs; revise claims or citation provenance separately from observation metadata. Do not infer removal merely from absence in a subsequent run.

## Stage gates

See the [stage contracts](../skills/risk-evidence/references/staged-analysis.md). Indexing is a mandatory predecessor, enforced by the backend. Independent intent, forward and backward discovery, plus structural candidate and action inventories, provide a coverage accounting mechanism, not proof of exhaustive discovery. Partial runs are clearly labelled.

## Model choice

Settings in system.yaml under `analysis.models` can express per-stage preferences (semantic, discover, actions, evidence). The backend reports the preference but never overrides the host model. Record the actual harness/model when known. With unknown or differing model metadata, previous semantic interpretations are not offered as reusable candidates. A provider-specific API runner is not required or included.

## Disclosure

Prepare a frozen recipient-specific summary draft from an identified snapshot using explicitly selected evidence IDs. Review then approve its exact digest in a human-controlled interactive terminal. Generation checks approval and frozen bytes. No automatic transmission. This is a local workflow, not a hardened multi-user trust boundary. Detailed field-level, attachment-level policies and independently authenticated approval are future work.

## Evidence protocol

The insurer's 13 headings are decomposed into 46 atomic signals. Maintain a rectangular function × signal matrix, five distinct evidence statuses, applicability/conflict, proof, scope, commit, deployment alignment, method and human-review metadata. Found-and-tested does not mean passed; retain failed test outcomes. Not found requires scoped inspection and is different from could not be determined. Non-applicable uses null evidence status. Reports are projections, not canonical evidence.

## Future work

Language-specific parsers and dependency edges beyond Python; independently authenticated approvals and signed exports; runtime/deployment connectors; optional headless semantic runners; function split/merge lineage and stronger identity reconciliation; benchmarked semantic coverage/change recall; richer disclosure policies. These are not advertised as implemented.
