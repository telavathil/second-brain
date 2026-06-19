# ADR-000: Refined Functional Specification: LLM-Powered Second Brain (LLM Wiki)

This document represents the finalized specification for the LLM Second Brain, refined through Socratic dialogue. It establishes the folder layout, metadata lifecycle, and automation contracts.

---

## 1. Project Philosophy & IDE Alignment
The Second Brain treats structured knowledge as a compiled codebase:
* **IDE**: [Logseq](https://logseq.com) (Local-first outliner).
* **Codebase Format**: Logseq Native Outliner Markdown, where every paragraph or bullet point is a block, natively identified using block properties (e.g. `id:: <uuid>`).
* **Version Control**: Git. All modifications are committed to track lineage and prevent silent regression.

---

## 2. Directory Layout & Routing Contracts
The vault follows Logseq’s directory structure combined with system schemas:
```
second-brain/
├── CLAUDE.md              # AI system routing instructions & agent contract
├── index.md               # Dynamic map of wiki content (Entities, Concepts, Synthesis)
├── log.md                 # Append-only audit log of ingestion/mutations
├── pages/                 # Logseq Wiki Pages
│   ├── concepts/          # General knowledge and domain ontology
│   ├── entities/          # dossiers for organizations and tools
│   ├── people/            # dossiers for people
│   └── synthesis/         # High-level cross-references and reviews
├── journals/              # Daily journal notes (e.g. 2026_06_18.md)
├── decisions/             # Architecture Decision Records (ADRs)
└── sources/               # Immutable read-only raw sources
```

---

## 3. Operational Workflows

### A. Ingestion Pipeline (The Compiler)
1. **Extraction (Model A)**: Calculates source file SHA-256, copies it to `/sources/`, and drafts the page layout.
2. **Auditing (Model B)**: Scans the raw text for prompt injections and ensures no system constraints are breached.
3. **Interactive Plan Approval**: The agent prints a structured "Linking Plan" in the chat showing proposed page additions, updates, or link changes. The user must approve or modify the plan before the agent applies writes.
4. **Execution**: The agent writes the blocks, updates `index.md`, and appends the action to `log.md`.

```mermaid
sequenceDiagram
    participant User
    participant Extractor as Model A (Extractor)
    participant Auditor as Model B (Auditor)
    participant Chat as Chat Interface
    participant Vault as Logseq Vault

    User->>Extractor: Ingest source document
    Extractor->>Extractor: Compute hash & copy to /sources/
    Extractor->>Extractor: Draft linking proposal
    Extractor->>Auditor: Send raw content & proposed writes
    Auditor->>Auditor: Scan for prompt injections & audit rules
    Auditor-->>Extractor: Audit approved / rejected
    Extractor->>Chat: Present Ingestion Plan
    User->>Chat: Approve / Modify
    Chat->>Vault: Write approved blocks & update logs/index
```

### B. Linting & Self-Healing (Unit Testing)
1. **Contradictions (Failing Tests)**: If a new claim contradicts an existing wiki entry, the agent does **not** overwrite the note. It flags the page property (`status:: contradicted`), generates a **GitHub Issue** detailing the conflict, and presents proposed resolution options.
2. **Resolution (Agent-Assisted)**: The user comments on the issue or instructs the agent in chat (e.g., *"Resolve issue #12 by keeping the new numbers"*). The agent updates the markdown block, resets the page status to `status:: active`, and closes the GitHub issue.
3. **Staleness (Confidence Tiers)**:
   - *High-Confidence Updates (Auto-Apply)*: Minor or highly structured updates to raw sources are auto-synchronized.
   - *Ambiguous Updates (Flag & Wait)*: Updates containing significant manual text or structural ambiguities are flagged as `status:: stale` and require human confirmation.

---

## 4. Lifecycle & Metadata Specifications

### A. Page Properties Schema
Page properties are declared at the page level in the top block:
```yaml
title:: Sublease Agreement Analysis
type:: synthesis
status:: draft
sources:: [[sources/sublease_final.pdf]]
source-hash:: a18b9c...
contradicts:: [[Lease Agreement 2025]]
```
*Note: Relationships are mapped at the Page Level to maintain a simple, manageable graph.*

### B. Block Mutations (`Matryca Plumber`)
* Every outline bullet is addressable via its native Logseq ID:
  ```markdown
  - Key milestone for Q2 project release
    id:: 60a4f32e-503c-41c3-8f0a-a5c9f5d1a2cb
  ```
* The background agent matches the target `id:: UUID` to inject semantic properties or append sub-bullets, ensuring zero flat-file overwrite conflicts.

---

## 5. Technical Components

| Component | Architecture | Justification |
| :--- | :--- | :--- |
| **Search (`qmd`)** | Hybrid BM25 & Vector Search | Runs locally using a zero-dependency Python script storing embeddings in a local SQLite file. |
| **Memory (`Dense-Mem`)** | Durable Typed Memory | Implemented as a local SQLite key-value and fact store within the `/context/` space. |
| **Context Threshold** | Dynamic Scale | *Under 100k tokens*: Load entire vault context.<br>*Over 100k tokens*: Query SQLite for seed pages (BM25 + Vector) and traverse 1-hop and 2-hop graph neighbors. |
| **SOP Templates** | Structured Outlines | SOP steps contain annotated properties (`ai-leverage:: auto-executable`) paired with actionable code blocks or scripts for agents. |
| **People dossiers** | Meeting Synthesis | Triggered on-demand (`prepare [[Name]]`). The agent prints the briefing in chat and injects it as a structured log block in today's daily journal. |
| **Selective Export** | Privacy Filter | Downstream `llms.txt` and `llms-full.txt` bundles are filtered using an exclusion list (e.g. ignoring `people/` or pages with `private:: true`). |
