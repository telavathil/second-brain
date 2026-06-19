# ADR-003: GitHub Issues Integration & Conflict Resolution Loop

## Context & Problem Statement
When a contradiction is detected during the Ingest or Lint phases, the system must not block execution or perform silent overwrites. We decided on a "soft-failure" model where the system flags the affected page as `status:: contradicted` and logs a manual resolution ticket. Since the repository is backed by GitHub, we will use GitHub Issues to manage these tickets.

## Proposed Solution
We will integrate a GitHub API/MCP client into the background daemon. When a contradiction is flagged, the linter opens a GitHub Issue with structured metadata and proposed resolution actions.

### 1. GitHub Issue Schema
* **Title**: `Contradiction: [[Page Title]]`
* **Labels**: `type:contradiction`, `status:open`
* **Body Structure**:
  ```markdown
  ### 📝 Page Details
  - **Wiki Page**: [[Page Title]] (File: `pages/Page_Title.md`)
  - **Current Block ID**: `60a4f32e-503c-41c3-8f0a-a5c9f5d1a2cb`
  
  ### 🔍 Conflict Details
  - **Current Claim in Vault**:
    > "Q2 Rent is defined as $5,000 per month."
  - **New Claim from Source**:
    > "Q2 Rent is updated to $5,500 per month."
  - **New Source**: `sources/lease_2026.pdf` (SHA-256: `a18b9c...`)
  
  ### 🛠️ Proposed Resolutions
  Reply to this issue or tell the LLM agent in chat:
  - **Option 1: Overwrite** (Replace the current claim with the new claim)
  - **Option 2: Reject** (Keep the current claim, reject the new claim)
  - **Option 3: Synthesize** (Keep both claims side-by-side)
  ```

### 2. Resolution Execution Mechanics
When the user selects an option via the chat interface (e.g., *"Resolve issue #12 using Option 3"*), the agent performs the following AST changes:

#### Option 1: Overwrite
* Replaces the target block text with the new claim.
* Updates the page property `source-hash::` to the new source hash.
* Resets page status to `status:: active`.
* Commits the changes to Git and closes the GitHub Issue.

#### Option 2: Reject
* Leaves the target block text unchanged.
* Appends the new source to the `ignored-sources::` page property list.
* Resets page status to `status:: active`.
* Commits the changes to Git and closes the GitHub Issue.

#### Option 3: Synthesize (Side-by-Side Bullets)
* Modifies the target block and creates side-by-side bullet outlines referencing both sources:
  ```markdown
  - Source A states that Q2 rent is $5,000. [[sources/lease_2025.pdf]]
  - Source B states that Q2 rent is $5,500. [[sources/lease_2026.pdf]]
  ```
* Registers both source hashes in the page properties.
* Resets page status to `status:: active`.
* Commits the changes to Git and closes the GitHub Issue.

## Consequences
* **Positive**:
  - Leverages GitHub's robust ticketing interface for manual review.
  - Side-by-side formatting maintains clear provenance and captures nuance without losing historical context.
* **Negative**:
  - Requires active internet connection and valid GitHub API tokens to open/close issues (fallback to a local `/context/issues.md` log if offline).
