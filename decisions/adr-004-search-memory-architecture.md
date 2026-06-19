# ADR-004: Hybrid Search (qmd) & Memory (Dense-Mem) SQLite Architecture

## Context & Problem Statement
To keep the Second Brain local-first, low-latency, and zero-dependency, we need a lightweight search and memory store. Rather than requiring Docker containers for vector databases (like Qdrant or Chroma) and key-value stores (like Redis), we will implement a zero-dependency Python wrapper backed by a local **SQLite** database.

## Proposed Solution: SQLite Engine
We will create a SQLite database file at `context/brain_db.sqlite`. It will store text blocks, link records, computed embeddings, and persistent agent memories.

### 1. Database Schema
```sql
-- Table: blocks (stores parsed Logseq AST nodes)
CREATE TABLE IF NOT EXISTS blocks (
    id TEXT PRIMARY KEY,          -- Block UUID or Page Name
    file_path TEXT NOT NULL,      -- Relative file path
    page_name TEXT NOT NULL,      -- Clean Logseq page name
    content TEXT NOT NULL,        -- Markdown text
    last_modified INTEGER NOT NULL, -- Unix epoch timestamp
    embedding BLOB                -- Binary float array (vector representation)
);

-- Table: links (stores graph edges for relationship traversal)
CREATE TABLE IF NOT EXISTS links (
    source TEXT NOT NULL,         -- Source Page or Block ID
    target TEXT NOT NULL,         -- Target Page or Block ID
    relationship_type TEXT NOT NULL, -- 'link', 'supersedes', 'contradicts', etc.
    PRIMARY KEY (source, target, relationship_type)
);

-- Table: dense_mem (stores durable, persistent agent state & facts)
CREATE TABLE IF NOT EXISTS dense_mem (
    key TEXT PRIMARY KEY,         -- Unique fact/preference identifier
    value TEXT NOT NULL,          -- Text content
    category TEXT NOT NULL,       -- 'user_preference', 'identity', 'rules'
    updated_at INTEGER NOT NULL   -- Unix epoch timestamp
);
```

### 2. Configurable Embedding Provider
The system will run a Python wrapper (`embeddings.py`) that reads configuration from the Schema Layer (e.g. `CLAUDE.md` / `pages/matryca-config.md`) to generate vectors:
- **Local Provider**: Calls a local **Ollama** endpoint (`http://localhost:11434/api/embeddings`) using a fast model (e.g. `nomic-embed-text`).
- **Cloud Provider**: Calls external APIs (like **Gemini Embeddings** or **OpenAI Embeddings**) if an API key is present.
- Vectors are stored in the `blocks` table as binary BLOBs (`float32` array). Similarity search is computed using a lightweight, vector-matrix dot product in Python.

### 3. Hybrid Retrieval Algorithm
When a user queries the Second Brain, the retrieval pipeline runs the following steps:
1. **Size Verification**:
   - If the total tokens in `blocks` is **< 100k tokens**: Load the entire wiki contents directly into the LLM's system prompt (Index/Summary method).
   - If **>= 100k tokens**: Transition to the Hybrid (Semantic + Graph) retrieval pipeline.
2. **Hybrid Retrieval Pipeline**:
   - **BM25 Search**: Calculate keyword matches on the `content` column using a simple, native Python BM25 indexer.
   - **Vector Similarity**: Compute embedding for the query and run cosine similarity against the `embedding` BLOBs in the database.
   - **Seed Selection**: Combine BM25 and Vector scores using Reciprocal Rank Fusion (RRF) to select the top $N$ seed pages/blocks.
   - **Graph-Adjacent Expansion**: Query the `links` table to load all 1-hop and 2-hop neighbor pages connected to the seed pages, building the final "hot" context window.

## Consequences
- **Positive**:
  - Extremely lightweight, fast startup, and zero setup for the user (SQLite is built into Python's standard library).
  - Configurable providers let the user swap between cloud APIs and 100% offline local endpoints.
  - Hybrid search combines lexical keyword precision (essential for names/links) with semantic conceptual matching.
- **Negative**:
  - Python-based cosine similarity on raw arrays is slower than dedicated C++ vector indexers (e.g. Faiss) for millions of records, but highly efficient for wiki vaults up to tens of thousands of pages.
