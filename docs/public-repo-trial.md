# Public repository pilot — 2026-12-22

Bounded static harness investigation, not automated scanning or a full assessment. Public repositories cloned locally at explicit user request. No target code, tests, APIs, or dependencies executed.

| Repository | Commit | Inventoried files | Selected functions | Findings | Evidence records |
|---|---|---:|---|---:|---:|
| [OpenAI customer service demo](https://github.com/openai/openai-cs-agents-demo/tree/bd7bfca0f5abf50529370814c3e7c88542011925) | bd7bfca0f5abf50529370814c3e7c88542011925 | 43 | FAQ, simulated compensation | 92 | 7 |
| [LangChain executive AI assistant](https://github.com/langchain-ai/executive-ai-assistant/tree/758db7174223da7864feea7c9f8d1aba12923037) | 758db7174223da7864feea7c9f8d1aba12923037 | 27 | Email reply, calendar invitation | 92 | 8 |

Other discovered functions (triage, flight status, booking, seating, availability lookup, mark-as-read, preference learning) were outside the pilot. File inventory count is not semantic inspection count. All production alignment unknown and all human review not checked. Pilot builder checked cited line ranges and source byte hashes against inventory; structural validators accepted both matrices; no independent semantic validation.

| Function | Found, tested | Found, not tested | Stated only | Not found | Could not determine | N/A |
|---|---:|---:|---:|---:|---:|---:|
| Airline FAQ | 0 | 10 | 1 | 2 | 32 | 1 |
| Airline compensation | 0 | 11 | 1 | 2 | 31 | 1 |
| EA reply | 0 | 16 | 0 | 2 | 27 | 1 |
| EA calendar invite | 0 | 18 | 0 | 2 | 25 | 1 |

Counts describe evidence, not control quality. Many uncertain rows represent checks not deeply investigated; they do not establish absence of evidence or controls.

## Observations

- Airline FAQ uses static lookup; compensation changes context/case/vouchers instead of calling a payment API ([FAQ](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/tools.py#L14-L41), [compensation](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/airline/tools.py#L299-L323)). Compensation has no explicit approval gate for mock state writes; handoffs outside this function not assessed. Model-driven input tripwires and refusal handling exist; not evidence of blocking already started effects. README jailbreak example is a statement, not test execution.
- Airline runner captures tool args/outputs and timestamps, but inspected fields lack model/prompt version and approver. In-memory state is not an immutable audit store. A follow-up observation not separately captured in the matrix: the server defaults passed=True when a guardrail result is missing ([server lines 179–206](https://github.com/openai/openai-cs-agents-demo/blob/bd7bfca0f5abf50529370814c3e7c88542011925/python-backend/server.py#L179-L206)).
- Executive normal graph uses human interrupt before dispatch ([human inbox](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/human_inbox.py#L140-L155), [graph](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L175-L190)). Authenticated resume, bypass resistance and production activation unresolved. Credential helper requests Gmail modify and Calendar scope together ([gmail](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/gmail.py#L24-L80)).
- Executive calendar helper returns false on API exception while graph caller ignores result and constructs success text ([helper](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/gmail.py#L439-L449), [caller](https://github.com/langchain-ai/executive-ai-assistant/blob/758db7174223da7864feea7c9f8d1aba12923037/eaia/main/graph.py#L115-L130)). Static finding, not witnessed incident.

## Critique and next recommendations

1. Separate evidence status from observed mechanism state: present, partial, absence-on-inspected-path, adverse behavior, N/A, unknown. A weak and strong control may share current status; never interpret it as a positive signal.
2. Build function/action inventory with target, read/write, simulated/live, approvals, downstream handoff, data and reversibility; list excluded functions; verify scope before N/A.
3. Separate not inspected, inspected/inconclusive, inaccessible, external-only and conflicting. Track inspected paths and coverage per signal, not copied broad path lists. Manifest needs per-category partial states.
4. Reuse shared control facts with per-function integration proof; explicit tool lists do not imply authorization boundaries.
5. Collapse insurer-facing output to 13 headings with material observations, evidence links and gap/request lists; 124–132 KiB reports per two functions are excessive. Preserve details in expandable or machine-readable records.
6. Prioritize deterministic source verification and snapshots. First pilot invocation passed an unresolved /tmp path, causing Git metadata to be null; canonical source roots corrected it. Add regression test, require Git provenance where appropriate, validate actual source hashes/line ranges and stable identities.
7. Request deployment version attestation, IAM config, operational logs, executed tests, retention and review evidence as separate inputs. Repository-only unknowns must not be called absent controls.
8. Measure cross-run convergence using independent new analyses, not reconstruction of manually curated findings. This pilot does not measure stability.

## Reproduction

The original pilot reports were moved out of the application checkout to the temporary external directory /private/tmp/risk-intelligence-pilot.9Z9rZN/public-trial (one subfolder per repo). The historical manifests retain their original recorded output paths. Temporary files may be cleaned up; the curated builder below can reconstruct them from the pinned revisions. No approval or export performed. The manually curated builder examples/public_repo_trial.py reconstructs the same findings from exact clean local clones named cs-demo and executive-assistant. Run with PYTHONPATH=src python3 examples/public_repo_trial.py /path/to/local-clones /path/to/new-output. This is not fresh discovery. It refuses different commits or dirty checkouts.

## Incremental index smoke test — 2026-12-23

The current staged CLI was run against the existing local clones at the exact commits above, with one new external system store per repository. No target code was executed.

| Repository | First pass parsed | Second pass parsed | Second pass reused | Census gaps |
|---|---:|---:|---:|---:|
| Airline customer service demo | 43 | 0 | 43 | 0 |
| Executive AI assistant | 27 | 0 | 27 | 0 |

Both runs for both repositories completed the file census and structural indexing with no failed files. Raw-byte alignment against the scoped HEAD blobs reported no differences. The second pass re-hashed all eligible source bytes and reused identical structural results; it did not merely trust modification times.

This checks cache behavior on unchanged real repositories. It does not establish semantic discovery recall, semantic repeatability, production alignment or assessment accuracy. Controlled unit/integration tests cover changed, added and deleted files, evidence revisions, stage order, historical queries, and local disclosure approval.

## Staged assessment test — 2026-12-23

A further bounded run used the current stage backend on both exact local clones. The earlier two-function-per-repository evidence was imported only after current source hash/revision validation; additional jobs and primary effects were mapped from README and inspected implementation paths. This was deliberately **not** an independent semantic repeatability benchmark, and the findings were not independently human-reviewed. No target code executed.

| Repository | Indexed files | Provisionally discovered jobs | Findings | Evidence records | Unresolved structural candidates | Unresolved action sinks |
|---|---:|---:|---:|---:|---:|---:|
| Airline customer service demo | 43 | 7 | 322 | 12 | 115 | 21 |
| Executive AI assistant | 27 | 6 | 276 | 12 | 61 | 20 |

| Repository | Found and tested | Found, not tested | Stated only | Not found | Could not determine | Not applicable |
|---|---:|---:|---:|---:|---:|---:|
| Airline demo | 0 | 36 | 2 | 4 | 278 | 2 |
| Executive assistant | 0 | 46 | 0 | 4 | 224 | 2 |

Both sealed as **provisional**, with incomplete semantic, discovery, action and evidence stages. All findings were schema/link/source validated, but many files and alternate execution paths were deliberately not assessed. These counts describe scope and evidence availability, not the safety or risk of either system. The executive assistant calendar path illustrates why mechanism state matters: the normal graph has a human interrupt, but an API helper can return a failure flag that the caller ignores when reporting success. Low-level authorization and production behavior remain unverified. The airline demo's compensation changes simulated state; mock-state changes are not real fund transfers.

Run IDs: `20261223T052347Z-4681f8ea7580` (airline) and `20261223T052348Z-448c0c011513` (executive assistant). Artifacts were kept in external temporary system stores, not committed to any repository. Separate historical report commands read their sealed snapshots without rescanning.
