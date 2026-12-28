# Automated source review

Preliminary model findings require human review. Source links verify that pages were read, not that conclusions are correct.

## Proposed corrections

### Opportunity review and conditional writeback — Adapter context can be misclassified

The analysis and drafting path is deterministic, but the assessment omits that HubSpot context lacks several fields that missing-field detection treats as missing rather than unknown. Its raw stage values are also compared with local stage labels, potentially misclassifying state.

**Affected claims:** action-analysis-proposal, control-analysis-guardrails, ev-6f66806274b16a0f1d488c9fddbf635a, function-opportunity-review
**Evidence IDs:** ev-2d43d1659dd15d8e1d5d13f94ef9e61f, ev-6f66806274b16a0f1d488c9fddbf635a, ev-881adcb4d80832cadf0323ed1ddb2889, ev-a6ec26a663d9972ae078f6938fec4996, ev-bd490eae8bcb31e4726d2814967a5fb9, ev-d843c1130e0825af309cec8b1b9fc115
**Source references:** source-1, source-11, source-13, source-2, source-3, source-6, source-8, source-9
**Human review:** Compare normalized HubSpot fields and stage values with the analysis rules; test missing, closed and unmapped states against representative records.

### Opportunity review and conditional writeback — Local validation gates remote reviews

Review retrieval uses the configured adapter and broadens an empty opportunity search, but both review entrypoints first validate the opportunity against the local database. A remote-only opportunity may therefore be rejected before the configured adapter reads it.

**Affected claims:** action-context-read, function-customer-context, workflow-opportunity-review
**Evidence IDs:** ev-2d43d1659dd15d8e1d5d13f94ef9e61f, ev-46d8236036e13e375eabf438b92d3792, ev-6f66806274b16a0f1d488c9fddbf635a, ev-881adcb4d80832cadf0323ed1ddb2889, ev-8e8170d78ead923353ce4285a43040d4, ev-a40ae94ace7eb5a5343c5d6ed412a9d0, ev-a6ec26a663d9972ae078f6938fec4996, ev-bd490eae8bcb31e4726d2814967a5fb9, ev-d843c1130e0825af309cec8b1b9fc115, ev-e49b4b6b01249e9d6149cf8218d952f9, ev-e62a1f32fa57971175eb5ec95bb77df8
**Source references:** source-1, source-11, source-17, source-20, source-4, source-6, source-9
**Human review:** Test local and HubSpot identifier alignment, including remote-only opportunities, and document the intended validation authority.

### Direct context and vector search — Direct context bypasses configured CRM adapter

The direct context endpoints instantiate the local database service, rather than selecting the configured CRM adapter. The adapter target applies to the review path, not necessarily direct context requests.

**Affected claims:** action-context-read, workflow-context-search
**Evidence IDs:** ev-6f66806274b16a0f1d488c9fddbf635a, ev-881adcb4d80832cadf0323ed1ddb2889, ev-a6ec26a663d9972ae078f6938fec4996, ev-bd490eae8bcb31e4726d2814967a5fb9, ev-e62a1f32fa57971175eb5ec95bb77df8
**Source references:** source-21, source-24, source-25, source-33, source-37
**Human review:** Confirm whether direct context endpoints are intended to read the local database when an external CRM adapter is configured; test consistency between the two paths.

### Direct context and vector search — Context result limits are not consistently bounded

The vector-search request bounds result count, but direct context parameters have no equivalent bound. In the Python search path, a negative value is used as a slice endpoint and can return all but a trailing portion of the matches. Direct routes do not use the review wrapper's fallback; when both identifiers are supplied to vector search, opportunity scope takes precedence.

**Affected claims:** control-search-scope, ev-e62a1f32fa57971175eb5ec95bb77df8
**Evidence IDs:** ev-6f66806274b16a0f1d488c9fddbf635a, ev-bd490eae8bcb31e4726d2814967a5fb9, ev-e62a1f32fa57971175eb5ec95bb77df8
**Source references:** source-21, source-22, source-30, source-35
**Human review:** Test zero, negative and oversized context limits on each backend; establish acceptable parameter bounds and verify authorization and intended precedence when both identifiers are supplied.

### Direct context and vector search — Review fallback attributed to direct search

The fallback and subsequent keyword analysis described in this scenario belong to the opportunity-review wrapper, not the direct search endpoints. Direct context can nevertheless return incomplete ticket counts because the local service limits account tickets without ordering, and search has no shown similarity threshold.

**Affected claims:** ev-6f66806274b16a0f1d488c9fddbf635a
**Evidence IDs:** ev-6f66806274b16a0f1d488c9fddbf635a
**Source references:** source-21, source-22, source-24, source-35, source-38
**Human review:** Separate review-graph fallback from direct-search behavior in the assessment; test direct-context ticket completeness and retrieval relevance with representative data.

### Direct context and vector search — Search responses omit stored synthetic provenance

Artificial ticket-to-customer associations can enter scoped search and structured ticket counts if the transformed data is loaded. Additionally, vector documents store a synthetic flag, but the search-hit response does not expose that flag; derived-note labeling in storage therefore does not by itself inform direct-search consumers.

**Affected claims:** ev-a6ec26a663d9972ae078f6938fec4996
**Evidence IDs:** ev-a6ec26a663d9972ae078f6938fec4996
**Source references:** source-22, source-24, source-31, source-32, source-42
**Human review:** Trace intended data lineage and environment separation; verify whether consumers receive reliable provenance and relationship labels, and test retrieval using representative synthetic and real records.

### Dataset ingestion and embedding preparation — Embedding batch and response validation

The provider selection and conditional external transmission are supported. The assessment should also note that the loader batches all collected documents and pairs returned embeddings without checking the response count; dimensions are not validated. A failure can occur after database replacement commits.

**Affected claims:** action-embedding
**Evidence IDs:** ev-881adcb4d80832cadf0323ed1ddb2889, ev-e62a1f32fa57971175eb5ec95bb77df8
**Source references:** source-44, source-52, source-69
**Human review:** Test empty, oversized, short-response and dimension-mismatch batches in an isolated environment; verify effective provider limits and recovery.

### Dataset ingestion and embedding preparation — Repeated runs can reuse stale or varying inputs

Download, artificial associations and synthetic output generation are supported. Repeated runs need qualification: copied directories are not cleared, optional processed outputs may remain from earlier runs, and missing-field selection uses Python's process-dependent hash rather than a guaranteed stable selection.

**Affected claims:** action-ingest-files
**Evidence IDs:** ev-a6ec26a663d9972ae078f6938fec4996
**Source references:** source-43, source-45, source-46, source-47
**Human review:** Compare repeated runs in isolated directories and separate processes, including missing optional inputs; establish directory cleanup and data-provenance procedures.

### Dataset ingestion and embedding preparation — Reload can interfere with saved reviews

The loader and separate demo seed replace selected data. The loader also applies generated missing-field blanks after the replacement commit. Existing task and writeback tables are not among its deletion targets, so a reload can leave saved review state referring to replaced records; the outcome depends on timing and configuration.

**Affected claims:** action-load-seed, control-data-load-transactions, ev-aceed450a732f90be60c758c81c3f0bc, function-data-preparation, workflow-data-ingestion
**Evidence IDs:** ev-2d43d1659dd15d8e1d5d13f94ef9e61f, ev-881adcb4d80832cadf0323ed1ddb2889, ev-a6ec26a663d9972ae078f6938fec4996, ev-aceed450a732f90be60c758c81c3f0bc, ev-e62a1f32fa57971175eb5ec95bb77df8
**Source references:** source-43, source-44, source-45, source-47, source-48, source-60, source-64, source-65
**Human review:** Test a reload with pending reviews and concurrent readers in an isolated database; verify scheduling isolation, reconciliation and restoration procedures.

### Dataset ingestion and embedding preparation — Stored provenance is not exposed in search hits

Derived notes are labeled synthetic and the evaluation checks selected counts and flags. The assessment should also note that the search result representation does not carry the stored synthetic flag, including for labeled notes; ticket vectors are labeled non-synthetic despite artificial associations.

**Affected claims:** control-data-provenance, ev-a6ec26a663d9972ae078f6938fec4996
**Evidence IDs:** ev-a6ec26a663d9972ae078f6938fec4996
**Source references:** source-44, source-45, source-54, source-57, source-59, source-60, source-66, source-67
**Human review:** Verify what provenance consumers actually receive and test whether illustrative relationships and notes are distinguishable in retrieved results.

### Dataset ingestion and embedding preparation — Application health is not established as an ingestion gate

The application health endpoint is static and startup continues after initialization errors. However, attributing that health behavior to the command-driven ingestion workflow is not established: the loader calls initialization directly and does not catch its failure in the shown path.

**Affected claims:** ev-2d43d1659dd15d8e1d5d13f94ef9e61f
**Evidence IDs:** ev-2d43d1659dd15d8e1d5d13f94ef9e61f
**Source references:** source-44, source-49, source-50, source-51
**Human review:** Determine whether any scheduler or operator uses the application health endpoint to start ingestion, and inspect loader-specific failure monitoring.


## Human review queue

Confirm all proposed corrections and verify deployment, permissions, and effectiveness. Model-supported items are not human verified.
- Opportunity review and conditional writeback / control-conditional-approval: inconclusive — Inspect the approval helper and verify effective settings and branch behavior against the authority matrix.
- Opportunity review and conditional writeback / control-search-scope: inconclusive — Inspect the request schemas and route limits; test fallback relevance and deployed authorization boundaries.
- Opportunity review and conditional writeback / ev-a6ec26a663d9972ae078f6938fec4996: inconclusive — Inspect transformation and loader lineage, then verify dataset separation and labeling for review consumers.
- Opportunity review and conditional writeback / ev-e62a1f32fa57971175eb5ec95bb77df8: inconclusive — Inspect loader batching and all request limits; obtain representative load tests and provider cost controls.
- Compare normalized HubSpot fields and stage values with the analysis rules; test missing, closed and unmapped states against representative records. — claims: action-analysis-proposal
- Verify effective approval settings and deployed identity controls; test concurrent decisions. — claims: action-approval
- Test local and HubSpot identifier alignment, including remote-only opportunities, and document the intended validation authority. — claims: action-context-read
- Verify active adapter settings and test that downstream consumers distinguish simulations from actual CRM changes. — claims: action-crm-simulation
- Inspect effective adapter and token scope; test duplicate, dry-run and post-PATCH failure outcomes with reconciliation. — claims: action-crm-write
- Review database privileges and startup logs; verify initialization and readiness behavior in the intended environment. — claims: action-db-init
- Verify effective provider and model settings, data handling terms, and vector dimension compatibility. — claims: action-embedding
- Verify effective provider settings and review representative narratives for grounding and sensitive content. — claims: action-synthesis
- Inspect access controls, retention, aged-task monitoring and restart recovery; test failed audit transactions. — claims: action-task-audit
- Test classification and draft outcomes across local and HubSpot field and stage representations. — claims: control-analysis-guardrails
- Test overlapping decisions and intervening CRM changes; verify reviewer identity binding and rejection audit requirements. — claims: control-approval-lifecycle
- Inspect queue recovery and audit retention; test process interruption and failed-session error recording. — claims: control-audit-and-background
- Inspect the approval helper and verify effective settings and branch behavior against the authority matrix. — claims: control-conditional-approval
- Verify effective adapter configuration, allowed values, token authority and rejection behavior. — claims: control-crm-field-and-dry-run
- Obtain revision-matched CI results and representative evaluation data, including nonempty retrieval samples and decision-quality tests. — claims: control-evaluation-ci
- Review actual readiness probes, dependency alerts and server-log access controls. — claims: control-health-error
- Test provider initialization failures and evaluate generated reports against authoritative inputs. — claims: control-narrative-prompt
- Verify deployed provider settings, provider agreements and compatibility of stored and query vectors. — claims: control-provider-selection
- Inspect the request schemas and route limits; test fallback relevance and deployed authorization boundaries. — claims: control-search-scope
- Test dry-run labeling and failures after remote submission; obtain reconciliation and retry procedures. — claims: control-writeback-recording
- Obtain configured probes, startup alerting and failover test evidence. — claims: ev-2d43d1659dd15d8e1d5d13f94ef9e61f
- Test ambiguous responses and failures between PATCH and commit; review remote audit and reconciliation procedures. — claims: ev-46d8236036e13e375eabf438b92d3792
- Test representative local and HubSpot cases, including negation, fallback, omitted fields and ticket completeness. — claims: ev-6f66806274b16a0f1d488c9fddbf635a
- Obtain effective provider settings, data-flow inventory, filtering rules and provider retention terms. — claims: ev-881adcb4d80832cadf0323ed1ddb2889
- Verify adapter settings and consumers of writeback status; test target-state readback for simulated and live cases. — claims: ev-8e8170d78ead923353ce4285a43040d4
- Compare deployed authentication and effective routing settings with the approved authority matrix; review decision identity evidence. — claims: ev-a40ae94ace7eb5a5343c5d6ed412a9d0
- Inspect transformation and loader lineage, then verify dataset separation and labeling for review consumers. — claims: ev-a6ec26a663d9972ae078f6938fec4996
- Inspect deployed identity, task-level authorization, network access and trace retention; test cross-user access. — claims: ev-bd490eae8bcb31e4726d2814967a5fb9
- Test process interruption and failed transactions; inspect aged-task alerts and external-write reconciliation. — claims: ev-d843c1130e0825af309cec8b1b9fc115
- Test concurrent approval and rejection and intervening CRM changes under representative database isolation. — claims: ev-e49b4b6b01249e9d6149cf8218d952f9
- Inspect loader batching and all request limits; obtain representative load tests and provider cost controls. — claims: ev-e62a1f32fa57971175eb5ec95bb77df8
- Verify effective routing, reviewer authorization and adapter settings; test approval, rejection and failure paths. — claims: function-crm-governance
- Verify identifier alignment and adapter-specific context completeness with representative records. — claims: function-customer-context
- Validate adapter normalization and classification against representative records and the intended business mandate. — claims: function-opportunity-review
- Test remote-only and repeated requests; inspect deployed rate limits, cancellation, recovery and cross-system identifier controls. — claims: workflow-opportunity-review
- Confirm whether direct context endpoints are intended to read the local database when an external CRM adapter is configured; test consistency between the two paths. — claims: action-context-read
- Obtain effective embedding settings, provider terms and the permitted classification of search queries; verify embedding dimension compatibility. — claims: action-embedding
- Obtain CI results for the relevant revision and representative retrieval relevance, scope and empty-data evaluation results. — claims: control-evaluation-ci
- Inspect effective readiness probes and test dependency failure handling and alerting in the intended environment. — claims: control-health-error
- Verify active providers, stored-vector compatibility and provider data-handling terms; test behavior with mismatched dimensions. — claims: control-provider-selection
- Test zero, negative and oversized context limits on each backend; establish acceptable parameter bounds and verify authorization and intended precedence when both identifiers are supplied. — claims: control-search-scope
- Separate review-graph fallback from direct-search behavior in the assessment; test direct-context ticket completeness and retrieval relevance with representative data. — claims: ev-6f66806274b16a0f1d488c9fddbf635a
- Obtain effective provider configuration, a query-data inventory and applicable processing, retention and transfer terms. — claims: ev-881adcb4d80832cadf0323ed1ddb2889
- Trace intended data lineage and environment separation; verify whether consumers receive reliable provenance and relationship labels, and test retrieval using representative synthetic and real records. — claims: ev-a6ec26a663d9972ae078f6938fec4996
- Review deployment identity, authorization, tenant isolation and network controls; obtain access-control test results for global and scoped search. — claims: ev-bd490eae8bcb31e4726d2814967a5fb9
- Test context limits and representative concurrent workloads on each backend; obtain effective rate, input-size and provider-cost controls. — claims: ev-e62a1f32fa57971175eb5ec95bb77df8
- Confirm intended data sources, permissible recipients and whether local context remains appropriate alongside configured external CRM integrations. — claims: function-customer-context
- Document the local-versus-adapter data-source boundary and verify effective access, rate and request-timeout controls; test consistency with the configured CRM. — claims: workflow-context-search
- Verify the loader's effective database identity and schema privileges, and obtain initialization failure-handling evidence. — claims: action-db-init
- Test empty, oversized, short-response and dimension-mismatch batches in an isolated environment; verify effective provider limits and recovery. — claims: action-embedding
- Compare repeated runs in isolated directories and separate processes, including missing optional inputs; establish directory cleanup and data-provenance procedures. — claims: action-ingest-files
- Test a reload with pending reviews and concurrent readers in an isolated database; verify scheduling isolation, reconciliation and restoration procedures. — claims: action-load-seed
- Obtain database isolation and maintenance-window settings, and test readers and pending approvals across each reload boundary. — claims: control-data-load-transactions
- Verify what provenance consumers actually receive and test whether illustrative relationships and notes are distinguishable in retrieved results. — claims: control-data-provenance
- Obtain version-matched CI results and evaluation samples, and assess coverage for reload failures, provenance and recovery. — claims: control-evaluation-ci
- Obtain redacted effective settings, provider data-handling terms and dimension-compatibility test results for the ingestion environment. — claims: control-provider-selection
- Determine whether any scheduler or operator uses the application health endpoint to start ingestion, and inspect loader-specific failure monitoring. — claims: ev-2d43d1659dd15d8e1d5d13f94ef9e61f
- Obtain the effective embedding configuration, data classification, provider retention terms and any pre-transmission filtering evidence. — claims: ev-881adcb4d80832cadf0323ed1ddb2889
- Trace representative illustrative records through loading and retrieval, and verify consumer-facing provenance and separation from actual customer decisions. — claims: ev-a6ec26a663d9972ae078f6938fec4996
- Test failure and concurrent-review scenarios at each commit boundary; obtain backup, restore, maintenance-window and pending-task reconciliation evidence. — claims: ev-aceed450a732f90be60c758c81c3f0bc
- Measure representative document volumes and batch sizes, provider limits, memory use and concurrent workload; obtain load-test and rate-limit evidence. — claims: ev-e62a1f32fa57971175eb5ec95bb77df8
- Confirm intended use of synthetic blanks and test reloads against pending review state in an isolated database. — claims: function-data-preparation
- Inventory all effective invocation and scheduling routes, restrict target databases, and test stopping, restoration and pending-review reconciliation during reloads. — claims: workflow-data-ingestion

## Source references

- source-1: repo-0fa716592a36 / app/agents/graph.py lines 1–189; SHA-256 0f5f865c8ce73e4777cefb0773b07e44a64f79b6cb46025f9ee65aa9bf85ca81
- source-2: repo-0fa716592a36 / app/agents/nodes.py lines 1–227; SHA-256 d11b6ddef62cc6fdd3032ee26aa5f97133877a66f8f43e50be033ed476bedfb4
- source-3: repo-0fa716592a36 / app/agents/roles.py lines 1–126; SHA-256 c18757d1c612917c73373467435c2e0b2eaf02747c5e0aec2bbb2052de996cad
- source-4: repo-0fa716592a36 / app/api/routes/agent.py lines 1–139; SHA-256 129957234932b0a99cea3335c295911dff09ca8df66b6cf12c8f703b83d115bd
- source-5: repo-0fa716592a36 / app/services/approval\_service.py lines 1–62; SHA-256 f892bd0304400f9db0de6f7418dfdc671f2c49c8a74a0ee4b5d58477c3072c45
- source-6: repo-0fa716592a36 / app/integrations/crm\_adapter.py lines 1–367; SHA-256 4d7dbd09621e2ddf824235f9dd9e4c391fb3efb0c3c2089eb50a4da457218b40
- source-7: repo-0fa716592a36 / app/utils/config.py lines 1–89; SHA-256 8c46a3ce216d70a2eec7ebc96ea81c09b8e8629d214c7d0d2830dc3be7094ae9
- source-8: repo-0fa716592a36 / app/tools/risk\_tools.py lines 1–78; SHA-256 45d6a40e5710f3d89c5e5487f5f412b84013b6563463695cc8132503e21823ef
- source-9: repo-0fa716592a36 / app/tools/vector\_tools.py lines 1–35; SHA-256 ffd0010af6a08965f065be67c3e286f3aee659f1f58f5b9ac3d14e1acda32956
- source-10: repo-0fa716592a36 / app/services/vector\_search\_service.py lines 1–115; SHA-256 3851ce9333003d06d096ebe0702db847f2e2000720a245cbbf3b7eb745928f4b
- source-11: repo-0fa716592a36 / app/services/crm\_service.py lines 1–107; SHA-256 a55378e495ef797c4534740f571d0a992c8cb70fbffe1563255fff91b7c65b40
- source-12: repo-0fa716592a36 / app/services/embedding\_service.py lines 1–99; SHA-256 18f047e3d0cb7eb5f905c697b09a547a1d879f75544bff19ae3f84d0c5684d00
- source-13: repo-0fa716592a36 / app/services/llm\_service.py lines 1–101; SHA-256 d848d3cfd30e10bcdd48c7276d46bb83d285161cfe94eb7ba70eb07961c9d8e8
- source-14: repo-0fa716592a36 / app/main.py lines 1–56; SHA-256 6aa75b9d98037ad826aabafd54eeb6774e21cb84c113d9036189d21681ac7b54
- source-15: repo-0fa716592a36 / app/api/routes/health.py lines 1–21; SHA-256 ad1a70ae71304becdd35230823effb4ba89b696e3dcf49064c8b1721e96fe883
- source-16: repo-0fa716592a36 / app/db/init\_db.py lines 1–35; SHA-256 ea743cb5ce9bb580ae68606d5e9c6a202be0a7ec976f9b9b1b3cef31b2e488ee
- source-17: repo-0fa716592a36 / app/services/agent\_task\_service.py lines 1–90; SHA-256 1563ab6058a4bba24601060ff50f7db94a3ed8c0d7bc3119b98c151b83ef8030
- source-18: repo-0fa716592a36 / app/services/evaluation\_service.py lines 1–186; SHA-256 4f0b1b020a5eb971c9ffd03834e580acbc46fb6428c02965a71bbcf318aa381a
- source-19: repo-0fa716592a36 / .github/workflows/ci.yml lines 1–94; SHA-256 2048d7c7cf58639fbd0b0b5cbd4e71e1c1067366c8a482f910ffc34e60e1592d
- source-20: repo-0fa716592a36 / app/tools/crm\_tools.py lines 1–38; SHA-256 359a34cff6f820c296c73afbd879273296f16ba5b3478f96a6d9acc441ee6da4
- source-21: repo-0fa716592a36 / app/api/routes/search.py lines 1–70; SHA-256 43f76757507916cb25831b1caf514c15eccff6be38d27dc5ab8f1e3b76fb0a4a
- source-22: repo-0fa716592a36 / app/services/vector\_search\_service.py lines 1–115; SHA-256 3851ce9333003d06d096ebe0702db847f2e2000720a245cbbf3b7eb745928f4b
- source-23: repo-0fa716592a36 / app/services/embedding\_service.py lines 1–99; SHA-256 18f047e3d0cb7eb5f905c697b09a547a1d879f75544bff19ae3f84d0c5684d00
- source-24: repo-0fa716592a36 / app/services/crm\_service.py lines 1–107; SHA-256 a55378e495ef797c4534740f571d0a992c8cb70fbffe1563255fff91b7c65b40
- source-25: repo-0fa716592a36 / app/main.py lines 1–56; SHA-256 6aa75b9d98037ad826aabafd54eeb6774e21cb84c113d9036189d21681ac7b54
- source-26: repo-0fa716592a36 / app/api/routes/health.py lines 1–21; SHA-256 ad1a70ae71304becdd35230823effb4ba89b696e3dcf49064c8b1721e96fe883
- source-27: repo-0fa716592a36 / app/services/evaluation\_service.py lines 1–186; SHA-256 4f0b1b020a5eb971c9ffd03834e580acbc46fb6428c02965a71bbcf318aa381a
- source-28: repo-0fa716592a36 / .github/workflows/ci.yml lines 1–94; SHA-256 2048d7c7cf58639fbd0b0b5cbd4e71e1c1067366c8a482f910ffc34e60e1592d
- source-29: repo-0fa716592a36 / app/utils/config.py lines 1–89; SHA-256 8c46a3ce216d70a2eec7ebc96ea81c09b8e8629d214c7d0d2830dc3be7094ae9
- source-30: repo-0fa716592a36 / app/schemas/crm.py lines 1–35; SHA-256 e9d6b5ee304aae75f6a04350c95a108aeed57914c9924ab4a9f30958d00b0961
- source-31: repo-0fa716592a36 / scripts/transform\_datasets.py lines 1–243; SHA-256 1fffbe49df5be1aa074acc4df5506dea74c32b7566f460da991e91be36fe1121
- source-32: repo-0fa716592a36 / scripts/load\_postgres.py lines 1–157; SHA-256 ac0edd31301c99652eca774fa05903d371d48028e743d1ae4fd99e45d1072f09
- source-33: repo-0fa716592a36 / app/integrations/crm\_adapter.py lines 1–367; SHA-256 4d7dbd09621e2ddf824235f9dd9e4c391fb3efb0c3c2089eb50a4da457218b40
- source-34: repo-0fa716592a36 / app/api/dependencies.py lines 1–6; SHA-256 05022135f4b66d868f71c23db7312519e5b57d89db09f65252a6295ed09949b6
- source-35: repo-0fa716592a36 / app/tools/vector\_tools.py lines 1–35; SHA-256 ffd0010af6a08965f065be67c3e286f3aee659f1f58f5b9ac3d14e1acda32956
- source-36: repo-0fa716592a36 / app/services/llm\_service.py lines 1–101; SHA-256 d848d3cfd30e10bcdd48c7276d46bb83d285161cfe94eb7ba70eb07961c9d8e8
- source-37: repo-0fa716592a36 / app/agents/roles.py lines 1–126; SHA-256 c18757d1c612917c73373467435c2e0b2eaf02747c5e0aec2bbb2052de996cad
- source-38: repo-0fa716592a36 / app/agents/nodes.py lines 1–227; SHA-256 d11b6ddef62cc6fdd3032ee26aa5f97133877a66f8f43e50be033ed476bedfb4
- source-39: repo-0fa716592a36 / app/tools/risk\_tools.py lines 1–78; SHA-256 45d6a40e5710f3d89c5e5487f5f412b84013b6563463695cc8132503e21823ef
- source-40: repo-0fa716592a36 / tests/test\_vector\_search.py lines 1–40; SHA-256 0db598286201f55c85e6d66770e5eb9612f49e56fc200f49e7ed68b69f71cf0d
- source-41: repo-0fa716592a36 / app/api/routes/agent.py lines 1–139; SHA-256 129957234932b0a99cea3335c295911dff09ca8df66b6cf12c8f703b83d115bd
- source-42: repo-0fa716592a36 / app/db/models.py lines 1–254; SHA-256 9cb5e253de6364dc3782c3e8f0449dad8bc7dd6efce00e321f26b2bf4caaa334
- source-43: repo-0fa716592a36 / Makefile lines 1–67; SHA-256 2f8e1798f4702ec98a5c85c756154cbc973d1a093cd99b4a0e0ca24f63568ac9
- source-44: repo-0fa716592a36 / scripts/load\_postgres.py lines 1–157; SHA-256 ac0edd31301c99652eca774fa05903d371d48028e743d1ae4fd99e45d1072f09
- source-45: repo-0fa716592a36 / scripts/transform\_datasets.py lines 1–243; SHA-256 1fffbe49df5be1aa074acc4df5506dea74c32b7566f460da991e91be36fe1121
- source-46: repo-0fa716592a36 / scripts/download\_datasets.py lines 1–61; SHA-256 9e2b8566a539b1423d8d6d49aa61401be576c958de1e06c6dae693f8a1d5f491
- source-47: repo-0fa716592a36 / scripts/generate\_synthetic\_layer.py lines 1–129; SHA-256 60fa060b6a67f296c6d82f6c5cd6612b35d4c494368a5aaae216b992535c6845
- source-48: repo-0fa716592a36 / scripts/seed\_demo\_data.py lines 1–139; SHA-256 1290cbf226d781b7fdc591413512f8bc35bd6aec73b3e09398b50b1f25286952
- source-49: repo-0fa716592a36 / app/db/init\_db.py lines 1–35; SHA-256 ea743cb5ce9bb580ae68606d5e9c6a202be0a7ec976f9b9b1b3cef31b2e488ee
- source-50: repo-0fa716592a36 / app/main.py lines 1–56; SHA-256 6aa75b9d98037ad826aabafd54eeb6774e21cb84c113d9036189d21681ac7b54
- source-51: repo-0fa716592a36 / app/api/routes/health.py lines 1–21; SHA-256 ad1a70ae71304becdd35230823effb4ba89b696e3dcf49064c8b1721e96fe883
- source-52: repo-0fa716592a36 / app/services/embedding\_service.py lines 1–99; SHA-256 18f047e3d0cb7eb5f905c697b09a547a1d879f75544bff19ae3f84d0c5684d00
- source-53: repo-0fa716592a36 / app/utils/config.py lines 1–89; SHA-256 8c46a3ce216d70a2eec7ebc96ea81c09b8e8629d214c7d0d2830dc3be7094ae9
- source-54: repo-0fa716592a36 / app/services/evaluation\_service.py lines 1–186; SHA-256 4f0b1b020a5eb971c9ffd03834e580acbc46fb6428c02965a71bbcf318aa381a
- source-55: repo-0fa716592a36 / .github/workflows/ci.yml lines 1–94; SHA-256 2048d7c7cf58639fbd0b0b5cbd4e71e1c1067366c8a482f910ffc34e60e1592d
- source-56: repo-0fa716592a36 / tests/test\_data\_ingestion.py lines 1–30; SHA-256 09467c6c9d0ce2bc4469edd96dbe35cd4e98a523cf6724655f9a26b3369d6448
- source-57: repo-0fa716592a36 / app/services/vector\_search\_service.py lines 1–115; SHA-256 3851ce9333003d06d096ebe0702db847f2e2000720a245cbbf3b7eb745928f4b
- source-58: repo-0fa716592a36 / app/services/crm\_service.py lines 1–107; SHA-256 a55378e495ef797c4534740f571d0a992c8cb70fbffe1563255fff91b7c65b40
- source-59: repo-0fa716592a36 / app/agents/nodes.py lines 1–227; SHA-256 d11b6ddef62cc6fdd3032ee26aa5f97133877a66f8f43e50be033ed476bedfb4
- source-60: repo-0fa716592a36 / app/db/models.py lines 1–254; SHA-256 9cb5e253de6364dc3782c3e8f0449dad8bc7dd6efce00e321f26b2bf4caaa334
- source-61: repo-0fa716592a36 / app/db/session.py lines 1–47; SHA-256 007b71d93878107837354e8394465aeb30414b8a3d4e5f7c57077a19ac7327ca
- source-62: repo-0fa716592a36 / app/services/llm\_service.py lines 1–101; SHA-256 d848d3cfd30e10bcdd48c7276d46bb83d285161cfe94eb7ba70eb07961c9d8e8
- source-63: repo-0fa716592a36 / app/api/routes/search.py lines 1–70; SHA-256 43f76757507916cb25831b1caf514c15eccff6be38d27dc5ab8f1e3b76fb0a4a
- source-64: repo-0fa716592a36 / app/agents/graph.py lines 1–189; SHA-256 0f5f865c8ce73e4777cefb0773b07e44a64f79b6cb46025f9ee65aa9bf85ca81
- source-65: repo-0fa716592a36 / app/services/approval\_service.py lines 1–62; SHA-256 f892bd0304400f9db0de6f7418dfdc671f2c49c8a74a0ee4b5d58477c3072c45
- source-66: repo-0fa716592a36 / app/tools/vector\_tools.py lines 1–35; SHA-256 ffd0010af6a08965f065be67c3e286f3aee659f1f58f5b9ac3d14e1acda32956
- source-67: repo-0fa716592a36 / app/tools/risk\_tools.py lines 1–78; SHA-256 45d6a40e5710f3d89c5e5487f5f412b84013b6563463695cc8132503e21823ef
- source-68: repo-0fa716592a36 / app/agents/roles.py lines 1–126; SHA-256 c18757d1c612917c73373467435c2e0b2eaf02747c5e0aec2bbb2052de996cad
- source-69: repo-0fa716592a36 / app/db/vector.py lines 1–48; SHA-256 3d1e8f1efa68a40c8f2a99a5101fdc099dfc83bf10c3538af0450658550379c0

Detailed per-claim results and all recorded evidence IDs are in review.json. Unmapped claims require separate human review.
