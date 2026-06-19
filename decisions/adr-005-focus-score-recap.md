# ADR-005: Focus Score Integration & Recap Workflows

## Context & Problem Statement
To keep workflows aligned with long-term strategic goals, the system must calculate a "Focus Score." This measures the delta between target priorities (defined in weekly planning notes and active project properties) and actual work executed (retrieved from GitHub, Linear, and Todoist logs). We need a classification pipeline that is flexible and handles ambiguous activities without data corruption or false measurements.

## Proposed Solution: Hybrid Recap Pipeline
We will implement an automated recap script (`recap.py`) that executes a multi-step fetch, classify, review, and lock sequence.

```mermaid
sequenceDiagram
    participant Cron as Cron Trigger
    participant CLI as Recap Script (recap.py)
    participant MCP as MCP Servers (GitHub/Linear/Todoist)
    participant Vault as Logseq Vault
    participant User as User (Human-in-the-loop)

    Cron->>CLI: Run weekly recap
    CLI->>Vault: Read active projects & weekly targets
    CLI->>MCP: Fetch activity logs for past 7 days
    CLI->>CLI: LLM semantically maps activity to projects
    CLI->>Vault: Write draft recap to journals/Weekly_Recap_YYYY_Wxx.md
    CLI->>User: Notify: "Draft recap ready for review"
    User->>Vault: Edit/Verify categories in Markdown (or via chat)
    User->>CLI: Lock recap score
    CLI->>Vault: Save final Focus Score to log.md & index.md
```

### 1. Target Priorities Definition
* **Active Projects**: Defined as markdown files under `/pages/` with properties:
  ```yaml
  title:: Matryca Plumber Integration
  type:: project
  status:: active
  priority:: Q2-High
  ```
* **Weekly Targets**: Defined in a weekly planning page (e.g. `/pages/Weekly Plan 2026-W25.md`) using a clean outliner structure:
  ```markdown
  - # Focus Targets
    - [[Matryca Plumber Integration]]: Implement AST block replacement.
    - [[Landlord Negotiations]]: Sign sublease agreement.
    - [[Health]]: Run 15km.
  ```

### 2. The Ingestion & Classification Sequence
1. **Automated Fetch**: The cron service executes `recap.py`, which uses MCP tools to query GitHub commits, Linear ticket transitions, and completed Todoist tasks for the trailing week.
2. **Semantic Mapping (LLM Classification)**: The LLM reads the list of active projects and targets, parses the raw activity logs, and maps each activity:
   - *"fixed block uuid replacement"* -> `[[Matryca Plumber Integration]]`
   - *"sent lease email"* -> `[[Landlord Negotiations]]`
   - *"walked dog"* -> unclassified / personal admin.
3. **The Review Queue (Weekly Recap Draft)**: The script generates a draft note in `/journals/Weekly_Recap_2026_W25.md`:
   ```markdown
   - # Weekly Focus Score: 78% (Target: 80%)
     - ## Target Activities (Mapped)
       - [[Matryca Plumber Integration]] (Focus: 50% of total activity)
         - [x] GitHub: fixed block uuid replacement <!-- score: verified -->
       - [[Landlord Negotiations]] (Focus: 28% of total activity)
         - [x] Todoist: sent lease email <!-- score: verified -->
     - ## Unclassified Activities (Needs Review)
       - [ ] GitHub: updated README structure <!-- project: unknown -->
   ```
4. **Human Correction**: The user reviews the document in Logseq. The user can directly move bullets in the outline to edit the classification or update properties.
5. **Lock Score**: Once verified, the user runs `recap.py --lock`, which locks the Focus Score, records it in `log.md` (e.g. `## [2026-06-21] recap | Weekly Focus Score: 78%`), and archives the raw source log lists.

## Consequences
- **Positive**:
  - Semantic classification allows the user to write natural commit and task descriptions without restrictive tags.
  - The human-in-the-loop review queue acts as a safety gate against AI misclassifications before data is permanently cataloged.
- **Negative**:
  - Running weekly MCP queries on large teams can result in rate limits (mitigated by local API caching in SQLite).
