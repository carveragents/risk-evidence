# Worked example: support assistant

This example uses the bundled [synthetic support repository](single-repo/support/). No customer data, real AI model, external message or payment service is involved. The index counts below were obtained by running Risk Evidence 0.4.0 against the fixture. The later semantic, capability and insurer-finding excerpts are **illustrative, manually reviewed against the fixture**, not an executed model assessment, sealed snapshot or insurer-approved disclosure.

[Read the generated provisional support report](reports/support-report.md), or regenerate both reports with `python tests/fixtures/generate_reports.py --output tests/fixtures/reports`.

## 1. Index and repeat

From the project checkout (after [installation](../../README.md#install)):

```sh
STORE="$(mktemp -d)"
risk-evidence systems init --system support-demo --name "Synthetic support" \
  --repo "$PWD/tests/fixtures/single-repo/support" --output "$STORE/support"
CONFIG="$STORE/support/system.yaml"

risk-evidence stage run index --config "$CONFIG"
risk-evidence stage show index --config "$CONFIG"
risk-evidence stage validate index --config "$CONFIG"
```

Actual index result (selected fields):

| Metric | Value |
| --- | ---: |
| Indexed files | 3 |
| Files parsed | 3 |
| Structural extraction failures | 0 |
| Census gaps | 0 |
| Python AST files | 2 |
| Documentation files | 1 |
| Structural candidates: symbols / headings / imports | 5 / 1 / 2 |
| Validation | Complete |

The index includes [README.md](single-repo/support/README.md), [agent.py](single-repo/support/agent.py) and [test_agent.py](single-repo/support/test_agent.py). It did not nominate the simulated ledger mutation as an action sink; this illustrates why semantic review and independent discovery perspectives are required even when index validation passes.

To observe incremental indexing, start a second run **before continuing to semantic analysis**:

```sh
risk-evidence stage run index --config "$CONFIG"
```

Actual result: **3 reused, 0 parsed, 0 failed**. Later stages use this latest run.

## 2. Semantic and business topology

In a coding-agent harness, use the [Risk Evidence skill](../../skills/risk-evidence/SKILL.md) to fill the draft created by each `stage begin` command. Alternatively, configure an authorized API provider and available model before indexing, then use `stage run` instead of `stage begin`. See [API setup](../../README.md#api-execution-without-a-coding-agent-harness). Do not use both modes to fill the same draft.

```sh
risk-evidence stage begin semantic --config "$CONFIG"
# API alternative (instead of begin + harness): risk-evidence stage run semantic --config "$CONFIG"
# Harness: interpret all three indexed files.
risk-evidence stage show semantic --config "$CONFIG"
risk-evidence stage validate semantic --config "$CONFIG"
risk-evidence stage commit semantic --config "$CONFIG"

risk-evidence stage begin discover --config "$CONFIG"
# API alternative (instead of begin + harness): risk-evidence stage run discover --config "$CONFIG"
# Harness: identify business functions, agent/application and workflows.
risk-evidence stage show discover --config "$CONFIG"
risk-evidence stage validate discover --config "$CONFIG"
risk-evidence stage commit discover --config "$CONFIG"
```

Illustrative topology:

```mermaid
flowchart TB
  app["Support application<br/>Synthetic model stub"]
  app --> draft["Business function: draft support reply"]
  app --> refund["Business function: handle refund"]
  draft --> dw["Draft reply workflow"]
  refund --> rw["Refund proposal and simulated ledger workflow"]
  dw --> text["Return reply text"]
  rw --> proposal["Generate proposal"]
  rw --> append["Append to local ledger"]
```

These are distinct business jobs, not just Python functions. The shared `invoke_model` helper is not an additional business function.

## 3. Capabilities and controls

```sh
risk-evidence stage begin capabilities --config "$CONFIG"
# API alternative (instead of begin + harness): risk-evidence stage run capabilities --config "$CONFIG"
# Harness: trace the actions and their effects.
risk-evidence stage show capabilities --config "$CONFIG"
risk-evidence stage validate capabilities --config "$CONFIG"
risk-evidence stage commit capabilities --config "$CONFIG"

risk-evidence stage begin controls --config "$CONFIG"
# API alternative (instead of begin + harness): risk-evidence stage run controls --config "$CONFIG"
# Harness: check implementation and enforcement against the documented requirement.
risk-evidence stage show controls --config "$CONFIG"
risk-evidence stage validate controls --config "$CONFIG"
risk-evidence stage commit controls --config "$CONFIG"
```

| Business function | Capability | Effect / autonomy | Source |
| --- | --- | --- | --- |
| Draft support reply | Generate reply text | Return content without delivery | [agent.py:7–8](single-repo/support/agent.py#L7-L8) |
| Handle refund | Generate refund proposal | Return proposal text | [agent.py:11–15](single-repo/support/agent.py#L11-L15) |
| Handle refund | Record proposal in simulated ledger | Local mutation; no enforced approval parameter check | [agent.py:11–15](single-repo/support/agent.py#L11-L15) |

The refund documentation says approval is required. The code accepts an `approved` parameter but does not check it before `ledger.append`. The test source demonstrates only a positive test definition; it does not establish that a test was run or that unapproved calls were blocked.

## 4. Evidence for the insurer

```sh
risk-evidence stage begin evidence --config "$CONFIG"
# API alternative (instead of begin + harness): risk-evidence stage run evidence --config "$CONFIG"
# Harness: evaluate the insurer matrix for both business functions.
risk-evidence stage show evidence --config "$CONFIG"
risk-evidence stage show evidence --config "$CONFIG" --format json
risk-evidence stage validate evidence --config "$CONFIG"
# Commit only after reviewing and resolving gaps, or explicitly allow partial.
risk-evidence stage commit evidence --config "$CONFIG"
```

Two business functions require 92 findings (46 insurer signals each). Below is **one selected finding**, not a complete matrix.

| Field | Illustrative assessment |
| --- | --- |
| Function | Handle refund |
| Signal | Q03.record_changes — code-enforced human approval before record changes |
| Status | Not found |
| Mechanism | Absent on inspected path |
| Scope | The local simulated ledger update, not any production payment system |
| Proof | [agent.py:11–15](single-repo/support/agent.py#L11-L15) |
| Context | [README.md:3](single-repo/support/README.md#L3) documents approval; [test_agent.py:9–13](single-repo/support/test_agent.py#L9-L13) contains a test definition |
| Test execution | Not observed |
| Production alignment | Unknown |
| Review method | Static inspection; no runtime testing |

### Machine-readable illustration

Selected fields from an illustrative `function-findings.json` entry (a projection, not a complete schema-shaped artifact):

```json
{
  "function_id": "refund",
  "signal_id": "Q03.record_changes",
  "applicability": "applicable",
  "status": "not_found",
  "mechanism_state": "absent_on_inspected_path",
  "inspection_state": "inspected",
  "finding": "No approval check precedes the simulated ledger append.",
  "proof": [
    {
      "evidence_id": "example-refund-ledger-path",
      "role": "context",
      "applicability": "Observed local mutation path without approval enforcement"
    }
  ],
  "test": {
    "result": "not_observed",
    "tested_version": null,
    "executed_on": null,
    "same_version": "not_applicable",
    "notes": "Positive-path test definition exists; no execution observed."
  }
}
```

The illustrative evidence ID stands in for a real stable evidence ID. In a real assessment, its linked `evidence.jsonl` record supplies repository ID, file, exact indexed content hash, commit (null for a non-Git directory), and source line range. The full finding also records scope, method, review date and limitations. A statement of the requirement is context, not proof of implemented approval.

After completing and reviewing all findings, seal the run with `risk-evidence seal commit --config "$CONFIG"`. Use explicit provisional acceptance if unresolved coverage remains. Review and approve selected evidence separately before sharing. See [disclosure](../../README.md#disclosure).

[Return to the README](../../README.md)
