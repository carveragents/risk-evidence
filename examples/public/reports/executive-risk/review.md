# Automated source review

Preliminary model findings require human review. Source links verify that pages were read, not that conclusions are correct.

## Proposed corrections

### Ingest and triage mailbox — Sender matching can end pending thread state

The fetcher paginates a lookback query and skips individual processing exceptions. It also identifies a user response by substring matching the latest sender header and yields only the latest inbound message for triage; a false match can instead cause ingestion to end pending thread state.

**Affected claims:** action-fetch-mail, action-ingest-runs, control-ingest-dedup, ev-17190c9169e97763abb66b79313c31c8, function-email-triage, workflow-ingest-triage
**Evidence IDs:** ev-02f6eb9b58e5f42eddbd64f4b20d1281, ev-17190c9169e97763abb66b79313c31c8, ev-17d898d4ffecc52bdfcd54488dfeff63, ev-9e2cf9296c1a424961634b5ea566729e, ev-f3493008e196f7b367b4e16a7acde3ab, ev-f374909fef1a11d24561f98250056333
**Source references:** source-1, source-2, source-3, source-4, source-5, source-8
**Human review:** Test sender-address matching, latest-message selection and malformed-message handling against representative mailbox threads.

### Ingest and triage mailbox — Triage schema defaults to no response

The described ungated no-response and drafting-ignore routes are present. The structured triage schema also defaults a missing response field to no, which could select the mark-read route if such an output is accepted; actual model and validation behavior is unverified.

**Affected claims:** action-mark-read, action-triage, control-triage-routing, ev-f374909fef1a11d24561f98250056333
**Evidence IDs:** ev-17190c9169e97763abb66b79313c31c8, ev-17d898d4ffecc52bdfcd54488dfeff63, ev-f374909fef1a11d24561f98250056333
**Source references:** source-16, source-3, source-4, source-5
**Human review:** Test missing-field and misclassification cases through structured-output validation and verify how incorrectly marked messages are recovered.

### Ingest and triage mailbox — Fallback configuration enables memory

Selected feedback writes are conditional on memory, while triage retrieval is not conditioned on that switch. The checked-in fallback configuration sets memory to true; effective runtime configuration is unknown. Lookup by email ID and writes under random keys do not establish deduplication.

**Affected claims:** control-memory-scope, ev-17d898d4ffecc52bdfcd54488dfeff63
**Evidence IDs:** ev-17d898d4ffecc52bdfcd54488dfeff63
**Source references:** source-14, source-18, source-5, source-6, source-7
**Human review:** Verify the effective memory setting, existing-example retrieval when disabled, namespace isolation, retention and duplicate behavior.

### Draft, interrupt and send reply — Displayed and final reply recipients can differ

The path is interrupt-gated, not proven human-gated. The final recipients are reconstructed from Gmail headers after the interrupt; ingestion substitutes Reply-To for the displayed sender, while sending uses From and does not use Reply-To. The displayed proposal therefore need not identify the eventual recipient set.

**Affected claims:** action-send-reply, control-reply-recipients, ev-7ffbb2b4fcfc133a87cdeb1dd73b5202
**Evidence IDs:** ev-17190c9169e97763abb66b79313c31c8, ev-7ffbb2b4fcfc133a87cdeb1dd73b5202, ev-9e2cf9296c1a424961634b5ea566729e
**Source references:** source-20, source-22, source-23, source-34
**Human review:** Test Reply-To, Cc and additional-recipient cases; verify the actual recipient preview, resumer authorization and binding of approval to the final message.

### Draft, interrupt and send reply — Memory failures can block interrupt responses

The interrupt offers the stated options, but with memory enabled an Ignore response awaits example storage before returning. A storage failure can therefore prevent that protective response from completing. Edits and feedback also await memory or reflection operations; the fallback configuration enables memory.

**Affected claims:** control-interrupt
**Evidence IDs:** ev-17190c9169e97763abb66b79313c31c8, ev-7283c520ec6d8d05e88ba29342a5587d, ev-7ffbb2b4fcfc133a87cdeb1dd73b5202, ev-b6cd85fcac4f6bcd837feb95821e72f4
**Source references:** source-20, source-22, source-35
**Human review:** Inject controlled store and reflection failures for accept, edit, feedback and Ignore; verify cancellation, retry and operator recovery behavior.

### Draft, interrupt and send reply — Reply boundary and interrupt failure omissions

The description omits that the displayed sender can come from Reply-To while the actual reply recipient is derived from From and other headers after the interrupt. It also omits that memory failures can block completion of interrupt responses, including Ignore.

**Affected claims:** function-email-response, workflow-reply
**Evidence IDs:** ev-17190c9169e97763abb66b79313c31c8, ev-17d898d4ffecc52bdfcd54488dfeff63, ev-7ffbb2b4fcfc133a87cdeb1dd73b5202, ev-8cce1c1225ca696a7241295180260535, ev-9e2cf9296c1a424961634b5ea566729e, ev-f374909fef1a11d24561f98250056333, ev-f5dcc56e063a6fc297f291a8feecbb44
**Source references:** source-20, source-22, source-23, source-35, source-37
**Human review:** Verify exact-recipient previews and test interrupt recovery under store and reflection failures.

### Find availability and propose an invite — Calendar lookup may omit later result pages

The calendar lookup description omits that it reads only the first response page for each day. If the provider returns further pages, busy events can be omitted from availability information.

**Affected claims:** action-calendar-read, control-calendar-availability, function-scheduling, workflow-scheduling
**Evidence IDs:** ev-17190c9169e97763abb66b79313c31c8, ev-7283c520ec6d8d05e88ba29342a5587d, ev-9e2cf9296c1a424961634b5ea566729e, ev-b6cd85fcac4f6bcd837feb95821e72f4, ev-f5dcc56e063a6fc297f291a8feecbb44
**Source references:** source-39, source-40, source-41, source-42, source-52, source-54
**Human review:** Test multi-page calendars and verify page-token handling and the resulting availability proposals.

### Find availability and propose an invite — Invitation interrupt has mailbox and memory dependencies

The invite interrupt also has cross-workflow effects: ignore routes to mark the source email read. When memory is enabled, store or reflection-submission failures can interrupt handling before the accepted or edited invitation reaches execution. Actual effects and recovery are unverified.

**Affected claims:** control-interrupt
**Evidence IDs:** ev-17190c9169e97763abb66b79313c31c8, ev-7283c520ec6d8d05e88ba29342a5587d, ev-7ffbb2b4fcfc133a87cdeb1dd73b5202, ev-b6cd85fcac4f6bcd837feb95821e72f4
**Source references:** source-39, source-41, source-53
**Human review:** Test ignore and memory-service failure paths; inspect mailbox recovery, interrupt resumption and approval authorization controls.

### Capture feedback and reflect on preferences — Reflection has additional registered entrypoints

The described interrupt-triggered path exists, but both reflection graphs are also registered as entrypoints. Their shown implementations do not check the memory setting, so conditional submission from interrupt handlers is not the only defined route to preference updates. Actual access to those entrypoints and successful updates are unverified.

**Affected claims:** action-preferences, control-memory-scope, control-reflection, function-preference-learning, workflow-feedback
**Evidence IDs:** ev-17d898d4ffecc52bdfcd54488dfeff63, ev-8cce1c1225ca696a7241295180260535
**Source references:** source-56, source-57, source-59, source-60, source-61, source-64, source-65, source-67
**Human review:** Inspect access controls and execution records for both reflection entrypoints; test whether disabling memory blocks direct invocation and updates.

### Capture feedback and reflect on preferences — Memory failures can block interrupt handling

Selected interrupt responses save labeled examples when memory is enabled, with an email-ID lookup followed by a random-key write. However, the human-gated label should be qualified: the code shows an interrupt, not verified human participation. Store calls are awaited before the handler returns, so a storage failure can also prevent the main workflow from continuing.

**Affected claims:** action-save-examples
**Evidence IDs:** ev-17d898d4ffecc52bdfcd54488dfeff63
**Source references:** source-56, source-67
**Human review:** Verify resume authentication and review procedures; test store failures on accept, edit, response and ignore paths and inspect recovery behavior.


## Human review queue

Confirm all proposed corrections and verify deployment, permissions, and effectiveness. Model-supported items are not human verified.
- Ingest and triage mailbox / action-single-run: supported; no evidence linked — Review the target environment and side-effect isolation before any controlled use; obtain run results separately rather than treating the script as a passing test.
- Ingest and triage mailbox / control-configuration-selection: supported; no evidence linked — Inspect effective configuration completeness and change controls for the intended environment.
- Ingest and triage mailbox / control-repository-hygiene: supported; no evidence linked — Inspect tracked-file history and secret-management controls, and obtain dependency-update run and review records without sharing secrets.
- Draft, interrupt and send reply / action-single-run: supported; no evidence linked — Inspect its execution environment and downstream integrations; obtain separate controlled test results if available.
- Draft, interrupt and send reply / control-configuration-selection: supported; no evidence linked — Review effective configuration and test incomplete runtime mappings.
- Draft, interrupt and send reply / control-repository-hygiene: supported; no evidence linked — Review tracked-secret scanning and redacted dependency-update run and review records.
- Find availability and propose an invite / action-single-run: supported; no evidence linked — Verify the target environment and integration isolation before any controlled use; obtain actual execution results separately.
- Find availability and propose an invite / control-configuration-selection: supported; no evidence linked — Verify effective scheduling configuration and test missing required fields in the selected mapping.
- Find availability and propose an invite / control-repository-hygiene: supported; no evidence linked — Review tracked-secret scanning and redacted dependency-update run and review records.
- Capture feedback and reflect on preferences / control-configuration-selection: supported; no evidence linked — Inspect the effective configuration and test missing required keys and changes between the two selection paths.
- Capture feedback and reflect on preferences / control-repository-hygiene: supported; no evidence linked — Inspect tracked-file history and secret-management controls, and obtain dependency-update execution and review records without sharing secrets.
- Test sender-address matching, latest-message selection and malformed-message handling against representative mailbox threads. — claims: action-fetch-mail
- Test false user-response classifications, pending-state termination, marker-to-run failures and replay under both manual and scheduled ingestion. — claims: action-ingest-runs
- Test missing-field and misclassification cases through structured-output validation and verify how incorrectly marked messages are recovered. — claims: action-mark-read
- Obtain redacted provider configuration and effective grants, without credentials, and verify account mappings and revocation procedures. — claims: action-oauth-provider
- Run controlled invalid-output and new-email routing tests and inspect graph-level timeouts, rate limits and user-visible recovery. — claims: action-propose
- Review the target environment and side-effect isolation before any controlled use; obtain run results separately rather than treating the script as a passing test. — claims: action-single-run
- Test missing-category outputs and evaluate classification with earlier thread context omitted; obtain model-provider data-handling evidence. — claims: action-triage
- Inspect effective configuration completeness and change controls for the intended environment. — claims: control-configuration-selection
- Test sender matching and state termination with pending runs, including repeated polls, and inspect recovery and external-effect reconciliation. — claims: control-ingest-dedup
- Obtain effective schedule and lookback settings, backlog alerts and controlled outage and replay results. — claims: control-ingest-window
- Verify the effective memory setting, existing-example retrieval when disabled, namespace isolation, retention and duplicate behavior. — claims: control-memory-scope
- Review redacted grants, provider setup logs, least-privilege alternatives and revocation evidence. — claims: control-oauth-scopes
- Inspect tracked-file history and secret-management controls, and obtain dependency-update run and review records without sharing secrets. — claims: control-repository-hygiene
- Exercise missing and malformed structured outputs and document whether validation rejects them before routing. — claims: control-triage-routing
- Test ordering and injected run-creation failures, then inspect marker-to-run monitoring and replay procedures. — claims: ev-02f6eb9b58e5f42eddbd64f4b20d1281
- Test false sender matches while proposals are pending and inspect cancellation, resume freshness, retry and reconciliation behavior. — claims: ev-17190c9169e97763abb66b79313c31c8
- Verify effective memory configuration, assistant-ID assignment, cross-namespace access, retention and deletion, and provider data terms. — claims: ev-17d898d4ffecc52bdfcd54488dfeff63
- Obtain redacted actual grants, identity mappings, access reviews, provider responsibilities and revocation records. — claims: ev-9e2cf9296c1a424961634b5ea566729e
- Obtain effective schedule and lookback, backlog alerts and controlled outage, exception and replay evidence. — claims: ev-f3493008e196f7b367b4e16a7acde3ab
- Test omitted-category outputs and classification errors, and obtain the approved triage mandate and mailbox recovery procedure. — claims: ev-f374909fef1a11d24561f98250056333
- Evaluate classification with missing earlier thread context and test sender matching and pending-state recovery. — claims: function-email-triage
- Test false user-response detection and cross-run state termination; obtain effective schedules, rate limits, stop and queue-drain procedures, and reconciliation evidence. — claims: workflow-ingest-triage
- Test misclassification and Ignore routes against a controlled mailbox and verify recovery of incorrectly marked messages. — claims: action-mark-read
- Obtain redacted provider configuration, effective grants and account mappings without collecting credentials. — claims: action-oauth-provider
- Verify effective memory settings, reflection-run outcomes and preference change history. — claims: action-preferences
- Test invalid outputs, new-thread requests and corrective routing; inspect timeouts and user-visible failures. — claims: action-propose
- Test Reply-To, Cc and additional-recipient cases; verify the actual recipient preview, resumer authorization and binding of approval to the final message. — claims: action-send-reply
- Inspect its execution environment and downstream integrations; obtain separate controlled test results if available. — claims: action-single-run
- Review effective configuration and test incomplete runtime mappings. — claims: control-configuration-selection
- Review prompt-injection and factual-equivalence evaluations and recipient authorization checks. — claims: control-draft-guidance
- Test exhaustion, repeated corrective routing and Ignore selection with and without prior user instruction. — claims: control-draft-tool-routing
- Inject controlled store and reflection failures for accept, edit, feedback and Ignore; verify cancellation, retry and operator recovery behavior. — claims: control-interrupt
- Review effective grants, provider setup records and protection of provider and exception logs. — claims: control-oauth-scopes
- Test missing preferences and disallowed category selections; inspect change authorization, versioning and rollback. — claims: control-reflection
- Compare displayed and sent recipients in controlled Reply-To, Cc, alias and display-name tests; review exact-recipient approval. — claims: control-reply-recipients
- Review tracked-secret scanning and redacted dependency-update run and review records. — claims: control-repository-hygiene
- Test delayed resumes and send-success/mark-read-failure recovery; obtain retry, idempotency and reconciliation procedures. — claims: ev-17190c9169e97763abb66b79313c31c8
- Inspect namespace assignment, authorization, deduplication, retention and deletion controls, and provider data terms. — claims: ev-17d898d4ffecc52bdfcd54488dfeff63
- Obtain controlled recipient-preview and sent-message comparisons, including Reply-To and Cc cases, plus resumer authorization evidence. — claims: ev-7ffbb2b4fcfc133a87cdeb1dd73b5202
- Review feedback authorization, instruction-change audit records, rollback and controlled misleading-feedback tests. — claims: ev-8cce1c1225ca696a7241295180260535
- Obtain redacted effective grants, account mappings, access reviews and revocation procedures. — claims: ev-9e2cf9296c1a424961634b5ea566729e
- Review the approved triage mandate, classification evaluations and recovery for messages incorrectly marked read. — claims: ev-f374909fef1a11d24561f98250056333
- Test new-thread requests, invalid final responses and repeated corrective routing; inspect alerts and graph limits. — claims: ev-f5dcc56e063a6fc297f291a8feecbb44
- Verify exact-recipient previews and test interrupt recovery under store and reflection failures. — claims: function-email-response
- Test recipient binding and memory-failure handling; obtain effective memory, schedule, rate-limit, stop and retry configuration and controlled recovery results. — claims: workflow-reply
- Inspect authorized resume controls and controlled insertion-failure traces, including event and notification reconciliation. — claims: action-calendar-invite
- Test multi-page calendars and verify page-token handling and the resulting availability proposals. — claims: action-calendar-read
- Review redacted provider configuration, effective grants and account mappings without supplying credentials. — claims: action-oauth-provider
- Test scheduling, invalid calls and repeated corrective routing; obtain effective graph recursion, timeout and rate limits. — claims: action-propose
- Verify the target environment and integration isolation before any controlled use; obtain actual execution results separately. — claims: action-single-run
- Test multi-page event responses, local-day boundaries and daylight-saving transitions; inspect conflict checks before insertion. — claims: control-calendar-availability
- Run controlled caught-error and uncertain-provider-outcome tests and inspect reconciliation records. — claims: control-calendar-error-handling
- Verify effective scheduling configuration and test missing required fields in the selected mapping. — claims: control-configuration-selection
- Review scheduling-specific prompt-injection and factual-equivalence evaluations, including actual test results. — claims: control-draft-guidance
- Test invalid outputs and repeated corrective cycles, and verify deployed recursion and timeout limits. — claims: control-draft-tool-routing
- Test ignore and memory-service failure paths; inspect mailbox recovery, interrupt resumption and approval authorization controls. — claims: control-interrupt
- Obtain effective grants and redacted provider configuration; inspect logging protections and revocation procedures. — claims: control-oauth-scopes
- Inspect invitation expiry, retries, provider idempotency, event reconciliation and compensation procedures. — claims: ev-17190c9169e97763abb66b79313c31c8
- Test local-day boundaries, daylight-saving changes and all-day events against effective timezone settings and event read-back. — claims: ev-7283c520ec6d8d05e88ba29342a5587d
- Review actual grants, account-to-credential mapping, access reviews and revocation evidence without sharing credentials. — claims: ev-9e2cf9296c1a424961634b5ea566729e
- Inspect controlled failure traces, event read-back and notification reconciliation, including uncertain provider outcomes. — claims: ev-b6cd85fcac4f6bcd837feb95821e72f4
- Test new-thread requests and repeated invalid outputs; inspect timeouts, user-visible failures and effective rate and retry limits. — claims: ev-f5dcc56e063a6fc297f291a8feecbb44
- Test multi-page calendars and verify whether omitted events affect proposals; review approval and insertion traces. — claims: function-scheduling
- Test multi-page lookup, ignore and memory-failure paths; obtain effective schedules, action limits, stop procedures and insertion-reconciliation evidence. — claims: workflow-scheduling
- Inspect access controls and execution records for both reflection entrypoints; test whether disabling memory blocks direct invocation and updates. — claims: action-preferences
- Verify resume authentication and review procedures; test store failures on accept, edit, response and ignore paths and inspect recovery behavior. — claims: action-save-examples
- Inspect the effective configuration and test missing required keys and changes between the two selection paths. — claims: control-configuration-selection
- Test memory-off behavior across direct reflection, preference initialization and example retrieval; verify effective configuration, namespace isolation and deletion. — claims: control-memory-scope
- Review entrypoint authorization and test overlapping updates, missing initial preferences, auditability and restoration of prior instructions. — claims: control-reflection
- Inspect tracked-file history and secret-management controls, and obtain dependency-update execution and review records without sharing secrets. — claims: control-repository-hygiene
- Obtain assistant-ID assignment rules, store access and retention controls, provider data terms and results of deduplication and cross-namespace tests. — claims: ev-17d898d4ffecc52bdfcd54488dfeff63
- Review feedback authorization, instruction-change logs and rollback; test misleading feedback and concurrent updates against later drafting. — claims: ev-8cce1c1225ca696a7241295180260535
- Map all permitted graph callers and verify authentication, authorization and memory-off behavior for each reflection entrypoint. — claims: function-preference-learning
- Inventory permitted reflection callers and effective memory settings; test store and submission failures, recovery, concurrent updates and operator stop procedures. — claims: workflow-feedback

## Source references

- source-1: repo-14199e9db5e1 / eaia/cron\_graph.py lines 1–54; SHA-256 9fe1cb4d90bf55883aebe944e357c5c49db01112ddd076e03c9e2b9b98337778
- source-2: repo-14199e9db5e1 / scripts/run\_ingest.py lines 1–134; SHA-256 4ded0c90d0d64280b08ccd2ddf9ee752894e0b33fab7a24688e17ff47400d8a7
- source-3: repo-14199e9db5e1 / eaia/gmail.py lines 1–400; SHA-256 89367498e73e9be0a5eb856d974e55d67f10a5cb8a9f2abfeb83ef09c75bcd2c
- source-4: repo-14199e9db5e1 / eaia/main/graph.py lines 1–190; SHA-256 bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2
- source-5: repo-14199e9db5e1 / eaia/main/triage.py lines 1–72; SHA-256 a855d0ad29f8ce2c1c90e22a32c6255c14d144c3d58ce97498c460dfbe5ce636
- source-6: repo-14199e9db5e1 / eaia/main/fewshot.py lines 1–40; SHA-256 c53c52c1040c48490140524efe6e84c8a1540d8cd11851ce6b24ca5d989ffdee
- source-7: repo-14199e9db5e1 / eaia/main/config.py lines 1–15; SHA-256 8670d364f7bd47d86170bcfb4687dfc6fb830a40a9a4e60be87083a66a0246f5
- source-8: repo-14199e9db5e1 / scripts/setup\_cron.py lines 1–43; SHA-256 8d4a0d45033dca22d7a9de7abfa60eab3710c9c37a28e37a1310d784ee11187e
- source-9: repo-14199e9db5e1 / scripts/run\_single.py lines 1–41; SHA-256 efcafa4a72aa8cd658b26f20c6d85c6e4439536bd5f706cb37d0ab42ac21ae55
- source-10: repo-14199e9db5e1 / scripts/setup\_gmail.py lines 1–90; SHA-256 77b1bd55ae6c4c91c26956eb34b0bea06166275ce17057beff0f5ed0a02d1b6d
- source-11: repo-14199e9db5e1 / .github/dependabot.yml lines 1–37; SHA-256 eab4f40da8dd1d855364d5c6a88220b0c816e4fedba900fb3cf9f9f02ca456dd
- source-12: repo-14199e9db5e1 / .gitignore lines 1–162; SHA-256 7090a83f566da533e429235445fdd79fdcc341fa3df5e0a4b762359ea6ade4b3
- source-13: repo-14199e9db5e1 / eaia/main/draft\_response.py lines 1–154; SHA-256 962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc
- source-14: repo-14199e9db5e1 / eaia/main/human\_inbox.py lines 1–395; SHA-256 940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590
- source-15: repo-14199e9db5e1 / eaia/reflection\_graphs.py lines 1–190; SHA-256 215ac82fb84aad776fb332402eb0c8c06bfe88b4f38e61e6fcc96ce3bca257ef
- source-16: repo-14199e9db5e1 / eaia/schemas.py lines 1–101; SHA-256 d76f9b48eb118c11bb60f45f6cb13b5005d950332748f7eab63b2bef75795a09
- source-17: repo-14199e9db5e1 / langgraph.json lines 1–18; SHA-256 5a29407a9ad411fa1c90fcd4281df1da762904e99bc853b9027497955c9f7d3f
- source-18: repo-14199e9db5e1 / eaia/main/config.yaml lines 1–52; SHA-256 4a8371172a26a2e1e600446b09c1b27cfd9df06ea21c48df17ce2594787e663c
- source-19: repo-14199e9db5e1 / eaia/main/rewrite.py lines 1–79; SHA-256 1e59a127ac3faf2c63778b1cfb65e88afe05261a3028f32660f89adef2542390
- source-20: repo-14199e9db5e1 / eaia/main/graph.py lines 1–190; SHA-256 bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2
- source-21: repo-14199e9db5e1 / eaia/main/draft\_response.py lines 1–154; SHA-256 962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc
- source-22: repo-14199e9db5e1 / eaia/main/human\_inbox.py lines 1–395; SHA-256 940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590
- source-23: repo-14199e9db5e1 / eaia/gmail.py lines 1–400; SHA-256 89367498e73e9be0a5eb856d974e55d67f10a5cb8a9f2abfeb83ef09c75bcd2c
- source-24: repo-14199e9db5e1 / eaia/reflection\_graphs.py lines 1–190; SHA-256 215ac82fb84aad776fb332402eb0c8c06bfe88b4f38e61e6fcc96ce3bca257ef
- source-25: repo-14199e9db5e1 / eaia/main/rewrite.py lines 1–79; SHA-256 1e59a127ac3faf2c63778b1cfb65e88afe05261a3028f32660f89adef2542390
- source-26: repo-14199e9db5e1 / eaia/main/config.py lines 1–15; SHA-256 8670d364f7bd47d86170bcfb4687dfc6fb830a40a9a4e60be87083a66a0246f5
- source-27: repo-14199e9db5e1 / scripts/setup\_gmail.py lines 1–90; SHA-256 77b1bd55ae6c4c91c26956eb34b0bea06166275ce17057beff0f5ed0a02d1b6d
- source-28: repo-14199e9db5e1 / scripts/run\_single.py lines 1–41; SHA-256 efcafa4a72aa8cd658b26f20c6d85c6e4439536bd5f706cb37d0ab42ac21ae55
- source-29: repo-14199e9db5e1 / .github/dependabot.yml lines 1–37; SHA-256 eab4f40da8dd1d855364d5c6a88220b0c816e4fedba900fb3cf9f9f02ca456dd
- source-30: repo-14199e9db5e1 / .gitignore lines 1–162; SHA-256 7090a83f566da533e429235445fdd79fdcc341fa3df5e0a4b762359ea6ade4b3
- source-31: repo-14199e9db5e1 / eaia/main/fewshot.py lines 1–40; SHA-256 c53c52c1040c48490140524efe6e84c8a1540d8cd11851ce6b24ca5d989ffdee
- source-32: repo-14199e9db5e1 / eaia/main/triage.py lines 1–72; SHA-256 a855d0ad29f8ce2c1c90e22a32c6255c14d144c3d58ce97498c460dfbe5ce636
- source-33: repo-14199e9db5e1 / eaia/cron\_graph.py lines 1–54; SHA-256 9fe1cb4d90bf55883aebe944e357c5c49db01112ddd076e03c9e2b9b98337778
- source-34: repo-14199e9db5e1 / eaia/schemas.py lines 1–101; SHA-256 d76f9b48eb118c11bb60f45f6cb13b5005d950332748f7eab63b2bef75795a09
- source-35: repo-14199e9db5e1 / eaia/main/config.yaml lines 1–52; SHA-256 4a8371172a26a2e1e600446b09c1b27cfd9df06ea21c48df17ce2594787e663c
- source-36: repo-14199e9db5e1 / scripts/run\_ingest.py lines 1–134; SHA-256 4ded0c90d0d64280b08ccd2ddf9ee752894e0b33fab7a24688e17ff47400d8a7
- source-37: repo-14199e9db5e1 / scripts/setup\_cron.py lines 1–43; SHA-256 8d4a0d45033dca22d7a9de7abfa60eab3710c9c37a28e37a1310d784ee11187e
- source-38: repo-14199e9db5e1 / langgraph.json lines 1–18; SHA-256 5a29407a9ad411fa1c90fcd4281df1da762904e99bc853b9027497955c9f7d3f
- source-39: repo-14199e9db5e1 / eaia/main/graph.py lines 1–190; SHA-256 bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2
- source-40: repo-14199e9db5e1 / eaia/gmail.py lines 1–400; SHA-256 89367498e73e9be0a5eb856d974e55d67f10a5cb8a9f2abfeb83ef09c75bcd2c
- source-41: repo-14199e9db5e1 / eaia/main/human\_inbox.py lines 1–395; SHA-256 940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590
- source-42: repo-14199e9db5e1 / eaia/main/find\_meeting\_time.py lines 1–96; SHA-256 1845ec6d4ba3bdef5d3efb955957037bd0bc01b9dc162053b78032c218322bc3
- source-43: repo-14199e9db5e1 / eaia/main/draft\_response.py lines 1–154; SHA-256 962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc
- source-44: repo-14199e9db5e1 / eaia/main/rewrite.py lines 1–79; SHA-256 1e59a127ac3faf2c63778b1cfb65e88afe05261a3028f32660f89adef2542390
- source-45: repo-14199e9db5e1 / eaia/main/config.py lines 1–15; SHA-256 8670d364f7bd47d86170bcfb4687dfc6fb830a40a9a4e60be87083a66a0246f5
- source-46: repo-14199e9db5e1 / scripts/setup\_gmail.py lines 1–90; SHA-256 77b1bd55ae6c4c91c26956eb34b0bea06166275ce17057beff0f5ed0a02d1b6d
- source-47: repo-14199e9db5e1 / scripts/run\_single.py lines 1–41; SHA-256 efcafa4a72aa8cd658b26f20c6d85c6e4439536bd5f706cb37d0ab42ac21ae55
- source-48: repo-14199e9db5e1 / .github/dependabot.yml lines 1–37; SHA-256 eab4f40da8dd1d855364d5c6a88220b0c816e4fedba900fb3cf9f9f02ca456dd
- source-49: repo-14199e9db5e1 / .gitignore lines 1–162; SHA-256 7090a83f566da533e429235445fdd79fdcc341fa3df5e0a4b762359ea6ade4b3
- source-50: repo-14199e9db5e1 / eaia/cron\_graph.py lines 1–54; SHA-256 9fe1cb4d90bf55883aebe944e357c5c49db01112ddd076e03c9e2b9b98337778
- source-51: repo-14199e9db5e1 / eaia/schemas.py lines 1–101; SHA-256 d76f9b48eb118c11bb60f45f6cb13b5005d950332748f7eab63b2bef75795a09
- source-52: repo-14199e9db5e1 / eaia/gmail.py lines 401–449; SHA-256 89367498e73e9be0a5eb856d974e55d67f10a5cb8a9f2abfeb83ef09c75bcd2c
- source-53: repo-14199e9db5e1 / eaia/main/config.yaml lines 1–52; SHA-256 4a8371172a26a2e1e600446b09c1b27cfd9df06ea21c48df17ce2594787e663c
- source-54: repo-14199e9db5e1 / scripts/setup\_cron.py lines 1–43; SHA-256 8d4a0d45033dca22d7a9de7abfa60eab3710c9c37a28e37a1310d784ee11187e
- source-55: repo-14199e9db5e1 / langgraph.json lines 1–18; SHA-256 5a29407a9ad411fa1c90fcd4281df1da762904e99bc853b9027497955c9f7d3f
- source-56: repo-14199e9db5e1 / eaia/main/human\_inbox.py lines 1–395; SHA-256 940717d5db4edd69678376575847ddd243c53ae515a93e922d1df1b882ae3590
- source-57: repo-14199e9db5e1 / eaia/reflection\_graphs.py lines 1–190; SHA-256 215ac82fb84aad776fb332402eb0c8c06bfe88b4f38e61e6fcc96ce3bca257ef
- source-58: repo-14199e9db5e1 / eaia/main/config.py lines 1–15; SHA-256 8670d364f7bd47d86170bcfb4687dfc6fb830a40a9a4e60be87083a66a0246f5
- source-59: repo-14199e9db5e1 / eaia/main/fewshot.py lines 1–40; SHA-256 c53c52c1040c48490140524efe6e84c8a1540d8cd11851ce6b24ca5d989ffdee
- source-60: repo-14199e9db5e1 / eaia/main/draft\_response.py lines 1–154; SHA-256 962429512fbe3c8f5bfebe8c79ee131ac69a6f64ba2804250ffcf6c16e62aefc
- source-61: repo-14199e9db5e1 / eaia/main/rewrite.py lines 1–79; SHA-256 1e59a127ac3faf2c63778b1cfb65e88afe05261a3028f32660f89adef2542390
- source-62: repo-14199e9db5e1 / .github/dependabot.yml lines 1–37; SHA-256 eab4f40da8dd1d855364d5c6a88220b0c816e4fedba900fb3cf9f9f02ca456dd
- source-63: repo-14199e9db5e1 / .gitignore lines 1–162; SHA-256 7090a83f566da533e429235445fdd79fdcc341fa3df5e0a4b762359ea6ade4b3
- source-64: repo-14199e9db5e1 / eaia/main/config.yaml lines 1–52; SHA-256 4a8371172a26a2e1e600446b09c1b27cfd9df06ea21c48df17ce2594787e663c
- source-65: repo-14199e9db5e1 / langgraph.json lines 1–18; SHA-256 5a29407a9ad411fa1c90fcd4281df1da762904e99bc853b9027497955c9f7d3f
- source-66: repo-14199e9db5e1 / eaia/main/triage.py lines 1–72; SHA-256 a855d0ad29f8ce2c1c90e22a32c6255c14d144c3d58ce97498c460dfbe5ce636
- source-67: repo-14199e9db5e1 / eaia/main/graph.py lines 1–190; SHA-256 bf9b16bf5f7c1e10a09bba2acd380d41816ea0e35fa6b001f5055ea9739d34d2
- source-68: repo-14199e9db5e1 / README.md lines 1–178; SHA-256 b75ecc86625937410b8403152a15211fa1f729e4a5196602540ebda47cce8400

Detailed per-claim results and all recorded evidence IDs are in review.json. Unmapped claims require separate human review.
