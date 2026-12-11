# Daily run tools (deterministic, zero LLM tokens)

| Script | Replaces |
|---|---|
| `lint.py` | em/en dash, banned AI words, apologetic lines, bait, hashtag count, hedges, length (the mechanical half of the review) |
| `freshness.py` | "sources must be D-1 or newer" check |
| `slots.py` | Buffer slot / date math (IST), skips already-queued times |
| `render.py` + `templates/themes.json` | carousel / single card rendering per theme |
| `notion_row.py` | Notion content-log row formatting |
| `metrics_summary.py` | turns the metrics log into an 8-line "what's working" note |
| `run.py` | runs lint, freshness, render, slot, Notion row in one call |

Flow: LLM drafts and reviews, writes `post.json` (see `tests/example-post.json`), then `python3 tools/run.py post.json --taken <queued ISO times>`. Fix whatever it reports, then the cheap model does Buffer and Notion with the printed JSON. Tests: `python3 -m unittest discover -s tests`.

The judgment checks stay with the strongest model: sounds like Pal, specificity, POV, fact check.
