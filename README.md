# LLM-Powered Second Brain (LLM Wiki)

A local-first, compounding knowledge vault integrated with agentic automation, built on Logseq's native block-based outliner markdown AST.

Inspired by Andrej Karpathy's vision: **"Obsidian/Logseq is the IDE; the LLM is the programmer; the wiki is the codebase."**

---

## 📖 Foundational Philosophy

Standard RAG (Retrieval-Augmented Generation) is a "one-shot" approach where the LLM is forced to rediscover knowledge from scratch by retrieving isolated, disconnected chunks at query time. 

In contrast, this system compiles raw sources (meeting notes, transcripts, PDFs, articles) once into an active, structured Logseq wiki. The knowledge compounds over time, maintaining explicit relations, lifecycle states, and structural cleanliness. The LLM performs the high-friction bookkeeping, cross-referencing, and indexing, allowing the human curator to focus on direction and high-level inquiry.

---

## 📂 Vault Directory Layout

This repository enforces a strict three-layer architecture:
1. **Raw Sources (Immutable)**: `/sources/` (Read-only, hash-verified ground-truth documents).
2. **Wiki Layer (Mutable)**: `/pages/` and `/journals/` (Logseq Outliner Markdown files with stable block UUIDs).
3. **Schema Layer (Behavioral)**: `CLAUDE.md` (AI routing directives and ontological contracts).

```
second-brain/
├── CLAUDE.md              # AI agent system contract and folder routing rules
├── index.md               # Dynamic map of entities, concepts, and synthesis pages
├── log.md                 # Chronological append-only record of vault mutations
├── pages/                 # Logseq Wiki pages
│   ├── concepts/          # General knowledge and domain ontology
│   ├── entities/          # dossiers for organizations and tools
│   ├── people/            # dossiers for people
│   └── synthesis/         # High-level compound summaries and reviews
├── journals/              # Daily journal logs (e.g., 2026_06_18.md)
├── decisions/             # Architecture Decision Records (ADRs)
└── sources/               # Raw immutable sources (PDFs, transcripts)
```

---

## 🛠️ Architecture & Specifications (ADRs)

We have mapped the system design into five core Architecture Decision Records. Refer to these files for detailed mechanics:

*   **[ADR-000: Refined Specification](file:///Users/tobinelavathil/dev/second-brain/decisions/adr-000-specification.md)**: Master functional specification outlining the three-layer architecture and operational workflows.
*   **[ADR-001: Matryca Plumber Mutation Protocol](file:///Users/tobinelavathil/dev/second-brain/decisions/adr-001-matryca-plumber.md)**: Block-level outliner AST mutations using Logseq's native `id:: <uuid>` syntax to prevent file corruption.
*   **[ADR-002: Ingestion Pipeline Workflow](file:///Users/tobinelavathil/dev/second-brain/decisions/adr-002-ingestion-pipeline.md)**: The cryptographic hash-verification and two-pass (Extractor + Auditor) ingestion logic.
*   **[ADR-003: GitHub Issues Integration & Conflict Resolutions](file:///Users/tobinelavathil/dev/second-brain/decisions/adr-003-github-issues-conflict-resolution.md)**: Managing contradictions as soft-failures using GitHub Issues, with side-by-side synthesis formatting.
*   **[ADR-004: SQLite Search & Memory Architecture](file:///Users/tobinelavathil/dev/second-brain/decisions/adr-004-search-memory-architecture.md)**: Zero-dependency local BM25/Vector search (`qmd`) and fact store (`Dense-Mem`) using SQLite.
*   **[ADR-005: Focus Score Integration & Recaps](file:///Users/tobinelavathil/dev/second-brain/decisions/adr-005-focus-score-recap.md)**: Performance recaps classifying GitHub/Linear/Todoist logs against active targets.

---

## 📅 Roadmap

To follow our implementation targets, view the **[Implementation Plan](file:///Users/tobinelavathil/dev/second-brain/decisions/implementation_plan.md)**.

*   **Phase 1**: Core Layout & Routing (Done)
*   **Phase 2**: SQLite Database, Embeddings Wrapper & Matryca Plumber block parser
*   **Phase 3**: Two-Pass Ingestion CLI (`ingest.py`) with Interactive Plan Confirmation
*   **Phase 4**: Health Linting (`lint.py`) and GitHub Issues sync integration
*   **Phase 5**: Recap calculations (`recap.py`) and MCP activity log fetching
