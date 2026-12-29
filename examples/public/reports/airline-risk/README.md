# AI risk evidence — insurer review package

System: airline-risk
Run: 20261229T112251Z-f0a58d50d778
Assessment: baseline
Prepared for: Insurance firm
Assessment date (UTC): 2026-12-29T11:54:16.070120+00:00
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

Version 1 · draft at scan time · 65 concepts · 79 relationships

Arrows show containment from domain to business function to workflow. A standalone node has no direct parent shown here.

```mermaid
flowchart TD
    n0["Domain · Airline customer service"]
    n1["Business Function · Passenger support"]
    n2["Business Function · Travel disruption assistance"]
    n3["Workflow · Airline support conversation"]
    n4["Workflow · Compensation support workflow"]
    n5["Workflow · Disruption rebooking workflow"]
    n6["Workflow · Seat selection workflow"]
    n7["Workflow · Simulated cancellation workflow"]
    n0 --> n1
    n0 --> n2
    n1 --> n3
    n1 --> n6
    n1 --> n7
    n2 --> n4
    n2 --> n5
```

[Definitions and review questions](ontology.md) · [Graph](ontology.json) · [Schema](ontology.schema.json)

## Source scope

- repo-cd55624c2a1f — https://github.com/openai/openai-cs-agents-demo.git: commit 7115e7e47a342d98364ff03141e4f1638c9568ef; indexed worktree matches commit; 73 indexed files.

The source inventory is not evidence of production deployment. Only selected findings and information requests are included; missing findings do not establish absence of risk.
No source excerpts, full repository index, credentials, private execution logs, prompts or raw contextual attachments are deliberately included. Repository URLs and relative source locations are included only when requested; free text may still contain sensitive information.

## Integrity

The manifest lists SHA-256 hashes of every accompanying file except itself. The export command prints the ZIP SHA-256 separately. These hashes detect changes relative to a trusted copy; they are not a digital signature or independent attestation.
