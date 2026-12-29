# AI risk evidence — insurer review package

System: crm-risk
Run: 20261229T103536Z-064ed05c8735
Assessment: baseline
Prepared for: Insurance firm
Assessment date (UTC): 2026-12-29T10:47:19.212326+00:00
Snapshot: provisional

This is a machine-generated, source-scoped preliminary assessment. It is not an underwriting decision, a production audit, or a human-verified statement of control effectiveness.

## Start here

- [Underwriting brief](brief.md): business functions, workflows, capabilities, controls, selected observations, confidence and limitations.
- [Information requests](information-request.md): targeted deployment and business-context questions for follow-up.
- [Structured assessment](assessment.json) and [its JSON Schema](underwriting-brief.schema.json): selected machine-readable claims and relationships.
- [Structured requests](information-request.json) and [their JSON Schema](information-request.schema.json): follow-up requests linked to functions and observations.
- [Package manifest](manifest.json) and [its JSON Schema](manifest.schema.json): provenance, scan methods, revision/coverage information and SHA-256 checksums of accompanying files.
- [Test objectives](test-objectives.json) and [schema](test-objectives.schema.json): review candidates for Testgap; not test results.


## Domain ontology

Version 3 · in review at scan time · 62 concepts · 87 relationships

Arrows show containment from domain to business function to workflow. A standalone node has no direct parent shown here.

```mermaid
flowchart TD
    n0["Domain · Sales operations"]
    n1["Business Function · Sales opportunity review"]
    n2["Workflow · Approval and resume workflow"]
    n3["Workflow · Customer data preparation workflow"]
    n4["Workflow · Opportunity review workflow"]
    n0 --> n1
    n1 --> n2
    n1 --> n4
```

[Definitions and review questions](ontology.md) · [Graph](ontology.json) · [Schema](ontology.schema.json)

## Source scope

- repo-0fa716592a36 — https://github.com/bobaoxu2001/dealflow-ai-agent.git: commit 08d73b26bc71b33561c76451b7758c7ce1d3059f; indexed worktree matches commit; 93 indexed files.

The source inventory is not evidence of production deployment. Only selected findings and information requests are included; missing findings do not establish absence of risk.
No source excerpts, full repository index, credentials, private execution logs, prompts or raw contextual attachments are deliberately included. Repository URLs and relative source locations are included only when requested; free text may still contain sensitive information.

## Integrity

The manifest lists SHA-256 hashes of every accompanying file except itself. The export command prints the ZIP SHA-256 separately. These hashes detect changes relative to a trusted copy; they are not a digital signature or independent attestation.
