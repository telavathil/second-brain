# CLAUDE.md (AI Agent System Contract)

This file defines the routing, architectural policies, and behavioral contract for interacting with this Second Brain vault.

---

## 1. Directory Structure & Routing

To minimize token usage and maintain organization, use the following directory mapping:

- **`/context/`**: Deep context and logs.
  - `about_me.md`: User details, preferences, workflows, and goals.
  - `conversations.md`: Summaries of key strategy discussions.
- **`/decisions/`**: Architecture Decision Records (ADRs) and strategic choices.
- **`/projects/`**: Active operational projects and files.
- **`/sources/`**: Immutable read-only raw sources (PDFs, transcripts, JSON files).
- **`/wiki/`**: The persistent, compounding knowledge vault.
  - `entities/`: Structured dossiers for people, organizations, and tools.
  - `concepts/`: General knowledge and domain ontology pages.
  - `synthesis/`: Dynamic synthesis summaries compiling multiple sources.

---

## 2. Ingestion & Mutation Rules

1. **Read-Only Sources**: Never edit files in `/sources/`. Keep them as ground truth.
2. **Metadata Integrity**: Every wiki page must include YAML frontmatter mapping its state using the Synshadoc Model:
   - States: `draft` | `active` | `stale` | `contradicted` | `archived`
3. **Audit Log**: Every ingestion or file update must append a log entry to `log.md` in the format:
   `## [YYYY-MM-DD] [action] | [Title]`
4. **Content Map**: Update `index.md` whenever a new wiki page is created or removed.
5. **Typed Links**: Use `[[wikilinks]]` for internal linking. In YAML, define relationships explicitly.
