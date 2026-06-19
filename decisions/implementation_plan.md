# Implementation Plan: LLM-Powered Second Brain (LLM Wiki)

This plan maps out the step-by-step phased development of the Second Brain system based directly on the finalized Architecture Decision Records (ADRs 000 through 005).

---

## Phased Development Timeline

```mermaid
gantt
    title Second Brain Implementation Roadmap
    dateFormat  YYYY-MM-DD
    section Phase 1: Core Storage
    Directory Setup & Schema Contract :active, 2026-06-19, 2d
    section Phase 2: Search & Memory
    SQLite DB & Configurable Embeddings : 2026-06-21, 3d
    Matryca Plumber Block-AST Parser  : 2026-06-23, 4d
    section Phase 3: Ingestion
    Two-Pass CLI Ingestion & UX       : 2026-06-27, 4d
    section Phase 4: Linting & Git
    Conflict Lint & GitHub Issue Sync  : 2026-07-01, 4d
    Agent-Assisted Resolvers          : 2026-07-03, 3d
    section Phase 5: Recaps
    MCP Log Fetching & Focus Score    : 2026-07-06, 4d
```

---

## Detailed Task Breakdown

### Phase 1: Storage Layer & Schema Setup (ADR-000)
- [ ] **Task 1.1**: Finalize vault folder initialization (`/pages/`, `/journals/`, `/sources/`, `/decisions/`, `/context/`).
- [ ] **Task 1.2**: Write the master `CLAUDE.md` routing contract.
- [ ] **Task 1.3**: Initialize starting `index.md` (Content Map) and `log.md` (Audit Log) skeletons.

### Phase 2: Search, Memory & Block Parsing (ADR-004 & ADR-001)
- [ ] **Task 2.1**: Implement `db_manager.py` to create and interface with the local SQLite database (`context/brain_db.sqlite`).
- [ ] **Task 2.2**: Build `embeddings.py` supporting:
  - Local Ollama embeddings (`nomic-embed-text`).
  - Cloud Gemini/OpenAI embedding fallback.
  - Vector cosine similarity in pure Python.
- [ ] **Task 2.3**: Build the **Matryca Plumber block parser** (`parser.py`):
  - Read Logseq outline markdown files.
  - Parse blocks based on bullet structures (`- ` indentations).
  - Auto-generate and write `id:: <uuid>` properties for untagged blocks.
  - Update targeted blocks by ID without rewriting or corrupting adjacent blocks.

### Phase 3: Ingestion Pipeline (ADR-002)
- [ ] **Task 3.1**: Build `ingest.py` utility to:
  - Calculate SHA-256 hashes of incoming documents.
  - Copy files into `/sources/` and lock metadata.
- [ ] **Task 3.2**: Implement the **Two-Pass Ingest Pipeline**:
  - **Pass 1 (Extractor)**: Read source, extract claims, draft properties, and generate `[[links]]`.
  - **Pass 2 (Auditor)**: Run prompt-injection audit checks on raw source text.
- [ ] **Task 3.3**: Create the interactive terminal UX (Linking Plan):
  - Print the proposed changes (additions/updates) to the terminal.
  - Wait for user `yes/no` response before writing to Logseq files.
- [ ] **Task 3.4**: Link ingestion commits to Git version history automatically.

### Phase 4: Linting & GitHub Conflict Resolution (ADR-003)
- [ ] **Task 4.1**: Build `lint.py` to check vault health:
  - Detect dead wikilinks.
  - Detect stale claims (re-calculate source hashes and check against recorded properties).
  - Detect logical contradictions (compare new data with existing pages using local LLM scan).
- [ ] **Task 4.2**: Integrate **GitHub API/MCP client**:
  - When a contradiction is flagged, open a GitHub Issue with contradiction labels, raw source hashes, and the current vs. new claims.
- [ ] **Task 4.3**: Implement **Agent-Assisted Resolvers**:
  - Write scripts to execute Option 1 (Overwrite), Option 2 (Reject), and Option 3 (Side-by-Side bullets).
  - Automatically reset status to `active` and close the corresponding GitHub Issue.

### Phase 5: Performance Recaps & Focus Score (ADR-005)
- [ ] **Task 5.1**: Integrate with MCP servers to fetch weekly activity logs:
  - Todoist (completed tasks).
  - GitHub (commits).
  - Linear (completed/in-progress tickets).
- [ ] **Task 5.2**: Build weekly planning parser (scans active target lists and weekly planning notes).
- [ ] **Task 5.3**: Implement LLM semantic classification to map raw logs to target priorities.
- [ ] **Task 5.4**: Generate weekly recap drafts in `/journals/` for user review, and script the `--lock` score finalize command.
