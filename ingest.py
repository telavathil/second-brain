#!/usr/bin/env python3
import os
import sys
import shutil
import hashlib
import argparse
from datetime import datetime
import re

def compute_sha256(file_path):
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def clean_title(title):
    # Remove characters that are unsafe for filenames
    return re.sub(r'[\\/*?:"<>|]', "", title).strip()

def sanitize_link(title):
    # Obsidian links are capitalized and spaces are preserved
    return title.replace("/", "-").strip()

def update_log(log_path, date_str, action, title, details):
    log_line = f"## [{date_str}] {action} | [[{title}]]\n"
    if details:
        log_line += f"- {details}\n"
    
    with open(log_path, "a") as f:
        f.write("\n" + log_line)
    print(f"Added entry to log.md: {log_line.strip()}")

def update_index(index_path, category, title, summary):
    with open(index_path, "r") as f:
        content = f.read()

    # Determine headers based on category
    headers = {
        "entities": "## 🏢 Entities",
        "concepts": "## 🧠 Concepts",
        "synthesis": "## 🧪 Synthesis"
    }
    header = headers.get(category.lower())
    if not header:
        print(f"Warning: Category {category} not recognized for index.md. Skipping index update.")
        return

    # Check if page link is already present
    link_pattern = f"\\[\\[{re.escape(title)}\\]\\]"
    if re.search(link_pattern, content):
        print(f"Link [[{title}]] already exists in index.md. Skipping insertion.")
        return

    # Find where to insert
    lines = content.splitlines()
    target_idx = -1
    for idx, line in enumerate(lines):
        if line.strip() == header:
            target_idx = idx
            break

    if target_idx == -1:
        print(f"Warning: Header '{header}' not found in index.md. Skipping index update.")
        return

    new_entry = f"- [[{title}]] - {summary}"

    # Check if the next line is the placeholder "*No active ...*" and remove it if so
    placeholder_pattern = r"\*No active.*\*"
    insert_pos = target_idx + 1
    
    if insert_pos < len(lines) and re.match(placeholder_pattern, lines[insert_pos].strip()):
        lines[insert_pos] = new_entry
    else:
        # Insert below the header or existing items
        # Let's find the end of this list section (until empty line or another header)
        scan_pos = insert_pos
        while scan_pos < len(lines) and lines[scan_pos].strip() != "" and not lines[scan_pos].startswith("#"):
            scan_pos += 1
        lines.insert(scan_pos, new_entry)

    with open(index_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Updated index.md with: {new_entry}")

def main():
    parser = argparse.ArgumentParser(description="Ingest raw sources into the Second Brain.")
    parser.add_argument("file_path", help="Path to the raw source file to ingest")
    parser.add_argument("--title", help="Title of the wiki page (defaults to filename)")
    parser.add_argument("--category", choices=["entities", "concepts", "synthesis"], default="synthesis", 
                        help="Wiki category folder for the created page (default: synthesis)")
    parser.add_argument("--summary", default="Draft ingested analysis.", help="One-line summary for index.md")
    
    args = parser.parse_args()

    if not os.path.exists(args.file_path):
        print(f"Error: Source file '{args.file_path}' does not exist.")
        sys.exit(1)

    # Calculate file metrics
    filename = os.path.basename(args.file_path)
    file_hash = compute_sha256(args.file_path)
    
    # Establish targets
    date_str = datetime.now().strftime("%Y-%m-%d")
    wiki_title = args.title if args.title else os.path.splitext(filename)[0]
    wiki_title = clean_title(wiki_title)
    wiki_filename = sanitize_link(wiki_title) + ".md"

    # Destination directories
    sources_dir = "sources"
    wiki_dir = os.path.join("wiki", args.category.lower())
    
    os.makedirs(sources_dir, exist_ok=True)
    os.makedirs(wiki_dir, exist_ok=True)

    dest_source_path = os.path.join(sources_dir, filename)
    dest_wiki_path = os.path.join(wiki_dir, wiki_filename)

    # 1. Copy file to /sources/ if not already present
    if not os.path.exists(dest_source_path):
        shutil.copy2(args.file_path, dest_source_path)
        print(f"Copied source to {dest_source_path}")
    else:
        existing_hash = compute_sha256(dest_source_path)
        if existing_hash != file_hash:
            print(f"Warning: File {filename} already exists in sources but has a different hash!")
            # Save under a unique hash-appended name
            base, ext = os.path.splitext(filename)
            dest_source_path = os.path.join(sources_dir, f"{base}_{file_hash[:8]}{ext}")
            shutil.copy2(args.file_path, dest_source_path)
            print(f"Saved source as unique file {dest_source_path}")
        else:
            print(f"Source file already exists at {dest_source_path} with matching hash.")

    # Convert paths to relative format for portability
    rel_source_path = os.path.relpath(dest_source_path, start=".")

    # 2. Write the wiki page with YAML frontmatter
    yaml_content = f"""---
title: "{wiki_title}"
state: draft
category: "{args.category}"
sources:
  - path: "{rel_source_path}"
    hash: "{file_hash}"
relationships: []
---

# {wiki_title}

*Page draft automatically ingested on {date_str}.*

## Source Key Takeaways
- [ ] *Key claim 1 extracted from source.*
- [ ] *Key claim 2 extracted from source.*

## Summary Details
Add detailed claims, cross-references, and syntheses here.
"""

    if os.path.exists(dest_wiki_path):
        print(f"Warning: Wiki page already exists at {dest_wiki_path}. Skipping page creation to avoid overwriting.")
    else:
        with open(dest_wiki_path, "w") as f:
            f.write(yaml_content)
        print(f"Created draft wiki page: {dest_wiki_path}")

    # 3. Update log.md
    update_log("log.md", date_str, "ingest", wiki_title, f"Ingested raw source {rel_source_path}")

    # 4. Update index.md
    update_index("index.md", args.category, wiki_title, args.summary)

    print("\nIngestion workflow completed successfully!")

if __name__ == "__main__":
    main()
