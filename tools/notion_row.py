#!/usr/bin/env python3
"""Format a post.json into the Notion content-log row properties (JSON) so the logging step
is a single cheap MCP call with no LLM formatting. Usage: notion_row.py post.json
Property names follow the content log; adjust PROPS if the database columns change."""
import json, sys

def row(p):
    return {
        "Post": p["title"],
        "Date": p["post_date"],
        "Tag": p["tag"],                       # BUILT | LEARNING | OBSERVING
        "Format": p.get("format", "single image"),
        "Hook": p["caption"].strip().split("\n")[0][:200],
        "Sources": "\n".join(s["url"] for s in p.get("sources", [])),
        "Buffer ID": p.get("buffer_id", ""),
        "Asset": p.get("asset", ""),
        "Pal notes": p.get("pal_notes", ""),
    }

if __name__ == "__main__":
    print(json.dumps(row(json.load(open(sys.argv[1]))), indent=2))
