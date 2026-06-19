# ADR-002: Ingestion Pipeline Workflow

## Context & Problem Statement
Every new document added to the Second Brain must be processed without corrupting the historical record or causing data drift. We need a strict process to ingest raw documents, assign cryptographic provenance hashes, draft synthetic wiki pages, and update the global index.

## Proposed Solution: The Ingestion Engine
We will implement an automated pipeline, run via a Python script (`ingest.py`), which executes the following steps:

```mermaid
sequenceDiagram
    participant User
    participant CLI as Ingest CLI (ingest.py)
    participant Raw as /sources/
    participant Wiki as /wiki/
    participant Log as log.md
    participant Index as index.md

    User->>CLI: ingest <file_path> [--title <title>]
    CLI->>CLI: Calculate SHA-256 Hash
    CLI->>Raw: Copy file to /sources/ and lock permission (read-only)
    CLI->>CLI: Call LLM (Model A) to extract claims & draft wiki page
    CLI->>CLI: Call LLM (Model B) to audit and approve proposed write
    CLI->>Wiki: Write wiki markdown with YAML frontmatter (SHA-256 reference, draft state)
    CLI->>Log: Append log line "## [YYYY-MM-DD] ingest | [[Page Title]]"
    CLI->>Index: Insert wiki reference under appropriate category
    CLI-->>User: Ingestion complete!
```

### 1. Cryptographic Provenance
Every file in `/sources/` is immutable. If a file is modified, its SHA-256 hash changes. During ingestion, we calculate the hash and record it in the wiki page's frontmatter:
```yaml
---
title: "Sublease Agreement Analysis"
state: draft
sources:
  - path: "sources/sublease_final.pdf"
    hash: "a18b9c..."
---
```
If a background linter detects a SHA-256 mismatch between the recorded hash and the actual file in `/sources/`, the page state is automatically changed to `stale` for user resolution.

### 2. Double-Pass (Four-Eyes) Audit
To prevent prompt injections embedded in raw sources, the pipeline separates the extraction agent from the auditor agent.
- **Pass 1 (Extractor)**: Extracts structured claims and drafts markdown content.
- **Pass 2 (Auditor)**: Evaluates the draft content to confirm it does not violate folder routing rules, contain executable system commands, or contain malicious instructions.

### 3. Automatic Indexing & Logging
- **Log Entry**: Appends `## [YYYY-MM-DD] ingest | [[Page Title]]` to `log.md`.
- **Index Entry**: Parses `index.md` and appends the wiki page link and a one-line summary to the corresponding category (🏢 Entities, 🧠 Concepts, or 🧪 Synthesis).

## Consequences
- **Positive**:
  - Clear provenance and data tracking.
  - Mitigates security risks of raw source poisoning.
  - Vault index remains automatically updated and clean.
- **Negative**:
  - The double-pass LLM pipeline requires additional API calls (can be mitigated by running the audit selectively or using local lightweight models).
