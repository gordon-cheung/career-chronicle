---
name: cc-weekly-rollup
description: Update brag-doc.md from the daily work logs and confirmed initiative evidence. Use when the user runs /cc-weekly-rollup, or when an initiative completes.
---

# /cc-weekly-rollup

Updates `brag-doc.md`. Never run daily. Read `config/criteria.md` and both reference files first
(`config/reference/Work_Log_Guide_for_AI.md`, `config/reference/Senior_Evidence_Criteria.md`).

1. Refresh the skeleton from recent logs:

   ```bash
   .venv/bin/python -m scripts weekly-rollup
   ```

2. Curate it by hand (LLM step), organized as in the Work Log Guide's "Using the Log": results delivered (the What) by
   initiative, the How, goals and outcomes, peer feedback and praise, helping others, stretch items, gaps.
3. Admission bar, from the Evidence Criteria:
   - Every item links to evidence and states the user's honest role (sole owner, lead, core contributor, contributor,
     reviewer). Verbs must not exceed the role.
   - Outcome numbers need a label, source and baseline. Unconfirmed findings (`[found, please confirm]`) stay out.
   - Activity counts (commits, PRs, lines, tests) are context, never headlines.
   - If a role or outcome is unproven, include the item with its gap noted instead of inflating it.
4. Run `/cc-research-gaps` first if completed initiatives lack impact numbers.
5. Commit: `git add brag-doc.md memory && git commit -m "weekly-rollup <date>"`.
