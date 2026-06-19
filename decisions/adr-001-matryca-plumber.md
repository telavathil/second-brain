# ADR-001: Block-Level Markdown Mutation Protocol (Matryca Plumber)

## Context & Problem Statement
Modifying flat Markdown files using standard LLM file write tools can result in context bloup (sending full files repeatedly), merge conflicts, and formatting corruption (accidental deletion of headers or other sections). We need a way to perform precise, transaction-based block-level updates to wiki pages.

## Proposed Solution: Matryca Plumber
We will segment Markdown files into a list of discrete blocks. Each block is assigned a unique, stable ID. The LLM agent can target these IDs to mutate the document safely.

### 1. Block Representation
A **block** is a contiguous chunk of markdown. We identify block boundaries based on double newlines (`\n\n`) and special block boundaries (like code blocks, headers, list items, and tables).

Every block is assigned an ID of the form: `<!-- id: <type>-<hash> -->` (e.g. `<!-- id: p-8a2b1c -->`), where `<type>` represents the block type:
- `h`: Headers
- `p`: Paragraphs
- `l`: List items
- `c`: Code blocks
- `t`: Tables/other structures

### 2. Example Markdown File
```markdown
# Project Overview <!-- id: h-f9a8c2 -->

This is the project overview description. <!-- id: p-7e21a0 -->

- Key point 1. <!-- id: l-b5c921 -->
- Key point 2. <!-- id: l-d4a118 -->
```

### 3. Mutation Operations
Mutations are specified as a list of operations:
- `REPLACE <id> WITH <new_content>`
- `INSERT_BEFORE <id> WITH <new_content>`
- `INSERT_AFTER <id> WITH <new_content>`
- `DELETE <id>`

### 4. Implementation Design in Python
We will build a parser that:
1. Reads the Markdown file.
2. Splits the file into lines.
3. Groups lines into blocks (maintaining state for lists and code blocks).
4. Assigns IDs to blocks that lack them (generating a short SHA-256 slice of the block's initial content or a random hex tag, inserting the ID comment, and saving the file back).
5. Applies the transaction mutations on the list of blocks.
6. Re-serializes the blocks back to markdown.

## Consequences
- **Positive**:
  - LLM mutations are atomic, predictable, and clean.
  - Less token overhead, since only changed blocks need validation.
- **Negative**:
  - HTML comments are visible in raw markdown editors (though invisible in rendered Obsidian view mode).
  - List items must be parsed individually to allow granular todo-list checks.
