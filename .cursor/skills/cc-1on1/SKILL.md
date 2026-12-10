---
name: cc-1on1
description: Generate a 1:1 prep view for the user's manager from the recent work log, brag doc and initiative gaps. Use when the user runs /cc-1on1 or asks for 1:1 prep.
---

# /cc-1on1

Produces `views/1on1-<date>.md`. It is a generated view: regenerate instead of hand-editing.

1. Create the skeleton:

   ```bash
   .venv/bin/python -m scripts one-on-one --date <YYYY-MM-DD>
   ```

2. Fill it from the last one to two weeks of `logs/daily/*.md`, `brag-doc.md` and `memory/initiatives/*.md` (LLM step):
   - **Recent wins**: result first, with the metric or `[metric not available]`, and a link to evidence.
   - **Challenges**: blockers and risks recorded in the logs.
   - **Help needed**: asks that came up. Do not invent any; if none are recorded, ask the user.
   - **Praise and feedback**: exact words, who said it, when.
   - **Items to raise**: next-level evidence worth surfacing, open gaps, pending decisions.
   - **Open gaps**: `[needs metric]` and `[follow up]` items with the person or system to ask.
3. Use only facts from those files. Mark anything unconfirmed. The manager will read this: keep it short and plain.
