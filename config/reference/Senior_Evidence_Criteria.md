---
type: reference
status: active
date: 2026-10-25
tags: [resume, performance-review, interview-prep, career, agents]
---

# Senior Evidence Criteria

One reference for deciding **what counts as evidence of senior-level engineering** and what doesn't. Use it for performance reviews, resumes, interview stories, behavioural answers and 1:1 prep. This file is also the home of the S1–S13 hiring-signal catalogue and the interview delivery rules formerly in [[Senior Engineering Hiring Signals]].

- **For Gordon:** read Part 1 (about two pages). Dip into Part 2 for reasoning and tests. For interview day, also skim §2.6 (story shape, system design, writing rules).
- **For agents:** load the whole file before judging, ranking, writing or rewriting any career evidence. Where other notes (`Career Dossier.md`, `resume-evidence-findings.md`, or the retired Hiring Signals stub) disagree with this file on what counts as evidence, this file wins. Where this file says "verb" or "role", follow section 2.3.

Level definitions come from the Benevity IC Skills Assessment (Detailed sheet is the source of truth): **L3 Senior = "within team"; L4 Staff = "within domain/product".** Signal IDs (S1–S13) are defined in this file (Part 1). Market mid/senior/staff framing is in §2.4.

*Revision 2 (2026-10-05): after an independent hiring-manager review, shared work is credited through a role scale instead of sole ownership; grading is composite; two dimensions added; the AI rule and level guidance softened.*

*Revision 3 (2026-10-25): folded in from Hiring Signals — S1–S13 catalogue, mid/senior/staff market table, behavioural story shape and interview anti-patterns, system-design interviewer lens, resume writing rules, and the avoid-verb list. Hiring Signals is now a stub pointing here.*

---

# Part 1. Quick reference

## The principle
**Seniority is judgment and leverage, not volume.** Senior offers are decided by **scope and judgment**, not coding ability; the behavioural round carries heavy leveling weight, and AI has shifted technical rounds toward reasoning and verification. For any piece of evidence ask: *what did Gordon specifically decide, build, catch or enable, and what followed?* For shared work it is enough that his part is **identifiable and material**. It does not have to be sole, and he does not have to be irreplaceable. Outcome beats activity. Decisions beat deliverables. Corroboration beats self-report. Every resume bullet, cover-letter paragraph and interview story should prove one of the dimensions (D1–D12) below — and, when tagging for interview prep, one of the signals (S1–S13).

## Signal catalogue (S1–S13)

Use these IDs when tagging interview stories or resume bullets. Dimensions D1–D12 are how evidence is graded; signals are how interviewers hear it. Each D maps to one or more S IDs in §2.2.

| ID | Signal | What proves it at senior level |
| --- | --- | --- |
| S1 | Scope | Impact on the team or org, not just own tasks; sustained impact across a team area |
| S2 | Ambiguity | Defined an unclear problem or roadmap; separated facts from assumptions; made progress anyway |
| S3 | Trade-offs | Named alternatives considered, why one was chosen, what it cost |
| S4 | Leadership without authority | Moved outcomes through other people: cross-team alignment, consensus with stakeholders |
| S5 | Conflict / disagree and commit | Represented the other side fairly; resolved without pulling rank; committed when overruled |
| S6 | Ownership & perseverance | Unblocked the team on hard technical problems; saw things through to production |
| S7 | Failure ownership | A real decision that went wrong, own part in it, measurable cost, what changed after |
| S8 | Mentorship / leverage | Named people grown, with what they then achieved; patterns, docs or tools others built on |
| S9 | Practical depth | Failure modes, monitoring, deployment, resilience; can go deep in ~2 areas |
| S10 | Business context | Tied technical choices to users, customers, revenue, compliance or GA dates |
| S11 | AI judgment | Directed, verified and corrected AI output; knew when to trust vs verify; AI failure modes |
| S12 | Communication | Clear written decisions (memos, ADRs, runbooks); front-loads decision and result |
| S13 | Growth | Learned something that changed how the team works |

## Shared work counts
Most real projects are built by teams. **Being one of the main contributors or key players on a significant project is real evidence of seniority and must not be rejected for lacking sole ownership.** The test is whether his part is *named, specific and checkable*, not whether it was his alone. Credit shared work with the role scale in section 2.3 ("Core contributor" is a legitimate, strong role), and name the others fairly. Fair credit to peers is itself a senior signal.

## Drop these as headline evidence
- Commit counts, PR counts, commit-share %
- Lines changed, files changed, PR size ("81-file rewrite", "+9,830")
- Test counts and coverage % ("1,554 passing", "83.55%")
- Speed claims with no baseline ("six slices in two days")
- Tool/technology lists as proof of depth
- Tenure ("7 years") as proof of seniority

**These are activity metrics. Outcome, scale and cost numbers about users, money, reliability and time are wanted, not dropped: see "Priority targets" below.**

*Allowed only* (a) as **corroboration of a role claim** ("top contributor to the onboarding area over nine months"), never as the headline and never as proof of quality, (b) as a small scale cue inside a stronger verified claim, or (c) in an appendix labelled `CONTEXT, NOT SIGNAL`.

## The twelve kinds of evidence that count

| # | Evidence | One-line test |
|---|---|---|
| D1 | **Decisions that changed an outcome** | Alternatives, the call, who decided, what happened after |
| D2 | **Problems caught before they cost something** | What would have broken, for whom, by when |
| D3 | **Trusted when things were uncertain** | A named third party says so, about a specific behaviour |
| D4 | **Work that changed what the team could do** | Who adopted it, and did it persist without him |
| D5 | **Honest ownership of mistakes** | His part, a real cost, what changed, a later example |
| D6 | **Outcomes the work contributed to** | Sourced, labelled number; project result stated as the project's |
| D7 | **Production depth, reliability and operability** | Failure modes, detection, rollback, on-call, incident leadership |
| D8 | **AI judgment and verification** | What the AI got wrong, how it was caught, what practice changed |
| D9 | **Pragmatic judgment** | What he cut, simplified, deleted, costed or forecast, and how it turned out |
| D10 | **Cross-team and stakeholder influence** | Who outside his team moved, because of what, with what result |
| D11 | **Ramping into unfamiliar areas** | What was new to him, dated first contribution, an owned deliverable soon after, a third party on the pace |
| D12 | **Initiative, and how it held up** | Did he start it unassigned; mitigation, root cause, durable fix, validated headroom; what happened afterwards, with a source |

## Priority targets: always watch for and aggregate these three

The gap analysis ranked these highest. **Every run must look for all three across every source, aggregate what it finds per project, and report the result even when nothing is found** ("searched A, B, C; nothing; ask X").

### Why these three (from the gap analysis)
- **Numbers.** All three resume guides make outcome numbers the core of a bullet: [TIH] "[Action] that resulted in [quantifiable outcome]"; [MCV] "TPS, latency percentiles, user counts"; [ROP] "Every bullet point must include quantifiable proof". The dossier states plainly: "No revenue or user numbers anywhere" and "no latency, throughput, load or cost figure for any 2026 work" (§2, §2a). Until this changes, the only numbers on the resume are test counts and durations, which are the weak kind.
- **Failure with a cost and mentorship outcomes.** [HS] says the behavioural round "carries heavy leveling weight and often veto power". The dossier flags both as gaps: S7 "no measurable cost recorded for any failure" and S8 "no mentee outcome recorded". They are cheap to fix, and a missing fix can cause a downlevel.

### Target 1. Business, user and scale numbers
The opposite of the dropped activity metrics. Capture any of these, wherever they appear:

| Category | Examples | Where they usually live |
|---|---|---|
| **Money / giving** | donation dollars, donation count, volunteer sign-ups and hours, matched dollars, campaign totals, raised per content item | Product Hub pages, Looker/GA4, content portal performance panels, launch and kudos posts |
| **Reach / adoption** | clients or tenants enabled, linked/onboarded/active users, employees with access, share of clients, nonprofits supported, install and completion rates | Confluence Product Hub, beta results, Looker, Jira epics |
| **Efficiency** | admin time per task before/after, % fewer returns or duplicates, hours saved, form-fill time cut | PRD success metrics and business cases (usually PROJECTED), post-GA reports |
| **Reliability / performance** | p50/p95/p99, requests per second or minute handled, error rate, uptime/downtime, incident minutes, blocked duplicates, peak-day capacity (e.g. Giving Tuesday) | New Relic/Grafana, load-test reports, mission-control threads, RCAs |
| **Cost** | infrastructure cost added or avoided, fees reduced, instance counts | #cab and devops threads, cost reports |
| **Quality outcomes** | regressions caught, defect-escape rate, satisfaction ratings | Beta results, QA reports |
| **Delivery vs plan** | shipped by the committed date, estimate vs actual | Jira, launch plans |

**Rules for every number:**
- **Baseline:** record the "before" (e.g. 5 minutes → under 30 seconds), not just the "after".
- **Window and sample:** the time period, the population, and the size ("82% of 700+ respondents", "44 donations, mostly internal tenants").
- **Label:** ACTUAL / PROJECTED / TEAM-CONTEXT / UNVERIFIED. `PROJECTED` is written "targeted".
- **Whose number:** the project's, not his; state his role separately.
- **Small or early numbers** are reported honestly with their context; never inflated, never hidden, never combined with other scales without saying so.
- **Shareability:** customer-identifying or non-public figures are flagged `SHAREABILITY: CHECK`; prefer rounded or percentage forms externally.
- **Never estimate.** No number found → `TODO: impact?` and the owner to ask.

**Phrase ladder for project numbers, by role:**

| Role | Wording |
|---|---|
| Lead / Sole owner | "Led X, which reached Y" |
| Core contributor | "One of the core engineers on X, which reached Y; I owned Z" |
| Contributor | "Contributed Z to X, which reached Y" |
| Reviewer / advisor | "Reviewed and advised on X" (no outcome claim) |

### Target 2. Failures with a cost
A real failure he owned, with a measurable cost, what changed, and a later example. Capture:
- **His part** (what he decided or failed to do) and whether it was shared.
- **The cost**, as many of these as the sources give: elapsed days, dev-days (only if sourced), a revert or rollback, rework (extra PRs), incident minutes, failed requests, a missed or slipped date, money. If the source gives elapsed time only, say so; never convert to dev-days.
- **What changed**, and **one later example** showing the change working.
- Fair framing: do not blame others; do not dress a team failure as personal or a planned proof-of-concept as a blunder.
Rank candidates by real cost, clear ownership, and visible change afterwards.

### Target 3. Mentorship with outcomes
A named person and **what they went on to own, ship or lead**, with dates, ideally in their own words or visible in what they authored. Capture:
- **What Gordon did** (pairing, a guide, reviews, a delegated task).
- **The outcome:** PRs or tickets they later owned, a component they took over, a promotion, a quote from them or a lead, adoption of an artifact (who, how many, persistence, substantive use).
- **Causal confidence:** if the person's trajectory began before his help, say so; do not claim credit for it.
- "Helped X" with no outcome is **not** an outcome. Mark `NO OUTCOME FOUND` and list the person to ask.

**Aggregation.** For each of the three targets, keep one register per run (columns and steps in section 2.9), merged across Slack, Jira, Confluence, GitHub, Drive and the journal, de-duplicated, with a source for every row.

## Roles (use one per claim; full rules in 2.3)

| Role | Meaning |
|---|---|
| **Sole owner** | Only accountable engineer |
| **Lead** | Set technical direction; others built within it |
| **Core contributor / key player** | One of the few engineers the project could not have shipped on that scope or date without; owned a named component, workstream or decision |
| **Contributor** | Delivered scoped pieces of someone else's plan |
| **Reviewer / advisor** | Shaped others' work |
| **Consumer** | Used it; nothing to claim |

A **Core contributor** claim needs **any three** of: (1) named in launch/kudos/demo credit by a lead or peer; (2) owner or author of a named component, epic or ticket set; (3) authored or co-authored a design doc, ADR or runbook the team built within; (4) a decision-maker or in the decision meeting; (5) on-call or release responsibility for it; (6) top-N author in his area (corroboration only). At least one must be a source other than Gordon, and (6) alone is never enough.

## Grade everything before use

| Grade | Meaning | Can be used as |
|---|---|---|
| **A** | The **outcome** is in a primary source **and** his **role** is evidenced (the two may come from different primary sources: outcome A + role A = A) | Headline bullet, lead story, review summary |
| **B** | Documented, with one gap: the outcome is unmeasured (**B-outcome**) or his share is unverified (**B-role**). Also: a self-reported action backed by a verifiable anchor (PR, ticket, doc) | Supporting bullet; interview detail ("I don't have the number") |
| **C** | Journal-only (contemporaneous outranks a retrospective AI summary), AI-written summary, or self-report with no anchor | A lead to chase; not for external use |
| **X** | Contradicted by a source, or on the drop list | Remove and log why |

**Partial evidence is downgraded and annotated with what would lift it, not rejected.**

## Six tests (score each pass / partial / fail)
1. **Attribution, material part:** what did *he* do versus the team, with names, and would a teammate recognise his part as material? (Role evidence from the list above counts; sole ownership is not required.)
2. **Corroboration:** any source besides Gordon or his journal?
3. **So-what:** one sentence of what changed, with no counts or sizes?
4. **Follow-up:** can the sources answer "what alternatives, what happened after, what would you change"?
5. **Honesty:** would a named colleague disagree? Any fail here means rewrite before use.
6. **Level:** is it L3 behaviour, with genuine next-level behaviour labelled as such (never claimed as the L4 title or scope)?

**Scoring:** all pass → A-eligible; one fail or several partials → B; two or more fails → C. Always write down what would lift the grade.

## Which story for which question
| Question | Use | Fallback |
|---|---|---|
| "Time something went wrong" | D5 | none: say no grade A/B story exists |
| "Ambiguous situation" | D3, D1 | |
| "Disagreement / influence without authority" | D1 (other side stated fairly), D10, D4 | |
| "Mentoring / growing others" | D4 with a named mentee outcome | |
| "Technical depth / system design" | D7, D1 (two deep areas) | |
| "Prevented a problem" | D2 | |
| "Tradeoffs, scope, cost, deadlines" | D9, D1 | |
| "Working with product / other teams" | D10 | |
| "Using AI" | D8 | |
| "Learning something new / working in an unfamiliar area / new team or stack" | D11, D3 | |
| "Took initiative / went beyond your role / something you fixed that held up" | D12, D7, D1 | |
| "Impact / results" | D6 stated as project outcome + his role | |

## Reject on sight
Leading with counts or test numbers · bare "we built" (no personal part) **and equally bare "I built" for team-built work** · upgrading verbs beyond the role · a team outcome presented without the team size and his role · `PROJECTED` presented as a result · fairy-tale or blame-shifting failures · journal-only or AI-written claims as fact · estimating a missing metric · customer names externally · claiming a catch alone when it was shared · naming patterns or technologies not in the code.

---

# Part 2. Detailed criteria

## 2.1 Why the drop list fails, and what scale may still do
| Dropped as headline | Why |
|---|---|
| Commit / PR counts, commit share | Activity, not outcome; inflated by AI and commit style |
| Lines, files, PR size | Size is not difficulty or value |
| Test counts, coverage % | Shows tests exist, not that they caught anything; cheap to generate and game |
| Speed with no baseline | Velocity without a comparison or quality result |
| CI/tooling tweaks | Local optimisation unless team behaviour measurably changed |
| Tech lists | Baseline, not differentiating |
| Tenure | Context; show what changed because of the years |

**What scale and duration legitimately show:** promotion committees do read "top contributor over nine months across three repos" as evidence of key-player status, and breadth across systems and sustained duration map to *Code Knowledge* and the *Durability* row (sustained impact across a team area). Permitted uses:
- **Role corroboration:** commit share, top-contributor rank, tenure on a system, review volume, on-call load and review turnaround, inside a role claim, never as the headline and never as evidence of quality.
- **A scale cue** inside a stronger verified claim.
- **A measured result of a decision:** a coverage or CI number only when it records the effect of a decision ("set a floor after X escaped to production; N regressions caught"), and the decision is the claim.
- A bullet that *leads* with a count, size or test number is rewritten to lead with the decision or outcome, or deleted.

## 2.2 The twelve dimensions in detail

Maps are to Benevity matrix competencies and signal IDs.

**D1. Decisions that changed an outcome** (Software Architecture, Decision making, Dealing with ambiguity, Effective communication; S2, S3, S12)
- *Qualifies:* real alternatives, he made or shaped the call (alone or with others), reasoning written down, something observable followed. Includes defining an ambiguous roadmap, not only decisions inside a project.
- *Test:* the problem; at least two alternatives and why they lost; what was decided and who was in the room; what happened afterwards, including the cost of the choice.
- *Strong:* a memo or ADR he wrote or co-wrote that others built within; a trade-off that held under challenge; a decision that unblocked a contested path.
- *Weak:* "designed X" with no alternatives; implementing someone else's architecture; a design never used.
- *Written communication:* count a memo or ADR only if someone read and acted on it (adopted, cited, built from).

**D2. Problems caught before they cost something** (Security & Privacy, Quality, Execution, Debugging; S9, S11)
- *Qualifies:* a defect, risk, leak or bad decision found before it reached users, money or a deadline, with how and what it would have cost.
- *Test:* what would have broken, for whom, by when; is it documented outside the journal?
- *Strong:* a pre-release security/privacy gap; a release deferred for a sound reason; AI output contradicting an approved design, caught against the spec; high-quality code review that stopped a defect.
- *Weak:* bugs in his own code. A catch shared with a bot or reviewer **keeps its grade**; write "caught (with the reviewer and a bot)". Only "found alone" is rejected.

**D3. Trusted when things were uncertain** (Dealing with ambiguity, Teamwork, Driving alignment; S2, S4, S6)
- *Qualifies:* others handed him the problem, the room or the decision when the situation was unclear, and say so.
- *Test:* a third-party statement naming him and the specific behaviour; the situation was genuinely uncertain.
- *Weight:* **unprompted, dated** praise outranks solicited testimonials. Praise aimed at a whole team supports a Core-contributor role claim only if it names him.
- *Strong:* a leader crediting him for steering the team through a changed plan; named among a small core group on a flagship launch; given a new area and delivering quickly per a peer or lead (also evidence for D11).
- *Weak:* generic praise; self-described uncertainty.

**D4. Work that changed what the team could do (leverage)** (Mentoring & Learning, Process thinking, Code Knowledge; S1, S4, S8)
- *Qualifies:* an artifact, pattern or person others used or grew from.
- *Test:* who used it, how many, did it persist, what did it replace? Check that adopters' edits or uses were **substantive**, not trivial touches. Count adopters and persistence, never artifact size.
- *Senior vs staff:* **senior leverage is within the team** (teammates adopt and keep using it). **Staff leverage is across teams or the domain**, adopted by people who do not work with him, persisting without his involvement.
- *Strong:* docs materially edited by several others over months; a pattern reused in other teams' PRs; a named mentee with a dated outcome; a runbook that let a risky cutover run clean; helpful code review that raised others' work.
- *Weak:* "paired with X" with no outcome; "the team adopted it" without a source.

**D5. Honest ownership of mistakes** (Decision making accountability, Execution & Impact; S7, S5)
- *Qualifies:* a real error or misjudgment, his part clear, a cost, and a behaviour that changed.
- *Test:* what he decided or failed to do; cost in elapsed days, rework, a revert, incident minutes or a missed date; what changed, plus **one later example** of it working; fair to others.
- *Strong:* a costed revert or re-decision with a change in practice and evidence it was applied.
- *Weak:* humble-brag failures; someone else's failure; no cost; no later example. Never dress up a team failure as personal, or a planned proof-of-concept as a blunder.

**D6. Outcomes the work contributed to** (Execution & Impact, Product approach, Benevity ecosystem, Economic thinking; S1, S10)
- *Qualifies:* a measured change for users, clients or the business, with his contribution specific and honest.
- *Test:* the number is sourced and labelled; the project result is stated as the project's, with his role stated separately.
- *Form:* "One of four core engineers on X, which achieved Y; I owned the Z component." A `PROJECTED` number is "targeted". No number → `TODO: impact?`, never an estimate. Customer-identifying or non-public figures → `SHAREABILITY: CHECK`.
- *Catalogue and rules:* see "Priority targets" in Part 1 for the outcome types to look for, baseline/window/sample rules and the phrase ladder by role.
- *Composite rule:* if the role evidence (A) and the outcome evidence (A) come from separate primary sources, the claim is A.
- *Labels:* ACTUAL (measured) · PROJECTED (target/forecast) · TEAM-CONTEXT (about the team, not his) · UNVERIFIED (journal-only/unbacked; never external).

**D7. Production depth, reliability and operability** (Debugging & Production Support, Observability & Performance, Technical Expertise; S9)
- *Qualifies:* reasoning about failure modes, monitoring, deployment, rollback and scale, visible in a real incident, design or migration; also on-call and reliability ownership.
- *Test:* name the failure mode, how it is detected, how the system degrades, how to roll back; did he take point on an incident, carry on-call, improve alert quality, own an SLO or reduce toil?
- *Strong:* a reversible cutover (flags, dual-write, verification gate, written exit plan) that ran clean; leading diagnosis in a real incident; restoring telemetry that unblocked a team; measurable on-call or alert-noise improvement.
- *Weak:* resilience patterns listed that are not in the code. **Verify against the repo before claiming.**

**D8. AI judgment and verification** (Quality, Decision making, Technical Expertise; S11)
- *Qualifies:* directing AI work and catching what it got wrong; owning AI risk and cost.
- *Test:* what the AI produced; what was wrong and how it was found (against the spec, not just the diff); what practice changed; a second source beyond the journal.
- *Strong:* documented AI output contradicting an approved design, caught; a deterministic check, not the model, owning pass/fail; a prompting practice others adopted; owning AI-specific risk (prompt injection, data leakage, token cost) in a design.
- *Weak:* "used Cursor/Claude to ship faster" with no baseline and no verification step.

**D9. Pragmatic judgment** (Economic thinking, Execution & Impact, Prioritization & work breakdown; S3, S10)
- *Qualifies:* choosing what *not* to build; cutting or re-planning scope under a constraint; deleting or simplifying code or systems; weighing build, maintenance and cloud cost; forecasting.
- *Test:* the constraint (deadline, access blocker, budget, legacy), what was cut or kept and why, and how it turned out. For forecasts, compare the estimate to what happened.
- *Strong:* a re-plan to a smaller scope that still shipped; retiring a fake service or feature; a build-vs-buy call with cost named; an estimate that held and the reasoning for it.
- *Weak:* "I prioritised well" with no constraint; speed claims with no baseline.

**D10. Cross-team and stakeholder influence** (Driving alignment, Teamwork, Product approach; S4, S5, S10)
- *Qualifies:* moving people or decisions outside his team: getting another team to ship a fix, aligning platform/product/security on a call, pushing back on a requirement and changing the scope with a PM's agreement.
- *Test:* who outside his team acted, because of what he did, and what resulted; the other side's view stated fairly.
- *Strong:* an owning team shipping a change at his request; a documented cross-team decision with his analysis behind it.
- *Weak:* attending meetings; fixing another team's code without their agreement or follow-up.

**D11. Ramping into unfamiliar areas** (Code Knowledge, Technical Expertise, Dealing with ambiguity, Mentoring & Learning; S2, S6, S13)
- *Qualifies:* working productively in a language, stack, domain, service, product or team that was new to him, and reaching a meaningful, owned contribution quickly with little oversight. The matrix expects a senior to "gather sufficient context to work productively" in new areas and a staff engineer to get up to speed in adjacent ones.
- *Test:* (a) what was unfamiliar, with evidence it was new (first commit or PR date in that area, prior history showing no earlier work there, or a source saying so); (b) time from start to the first meaningful deliverable, with dates; (c) quality of the ramp (little oversight, first PRs held up in review); (d) what he then owned and who relied on him; (e) what he left behind to shorten the next person's ramp (setup guides, tutorials; links to D4); (f) a third-party statement about the pace or calm.
- *Strong:* a dated first contribution followed by an owned deliverable, with a named person crediting the pace; joining a greenfield service in its first week and becoming a main contributor; switching stacks or products and shipping an owned component within weeks.
- *Weak:* "quick learner" with no dates; breadth listed as keywords; an area he already knew (check earlier commits and channel history before claiming it was new); a ramp whose first deliverable needed heavy rework. Self-described ramp-up with no anchor is grade C; first-commit dates plus an owned deliverable is B; add a third-party statement for A.

**D12. Initiative, and how it held up** (Execution & Impact, Decision making, Dealing with ambiguity; S1, S6, S9; hiring-signals "Proactivity": seniors take initiatives that affect the whole team, staff foresee and prevent issues)
- *Qualifies:* something he started or took on without being assigned (noticing a risk, setting up monitoring, volunteering, acting when something broke), carried from detection through mitigation to a durable fix, with evidence of how it held up afterwards. Initiative **plus durability** is the signal; either alone is weaker.
- *Test:* (a) **trigger:** how it was noticed and by whom, and evidence he started it (a thread, ticket or dashboard he opened; not an assigned ticket); (b) **immediate response:** the stop-gap and how fast; (c) **root cause** found with data; (d) the **durable fix** and the alternatives weighed (links to D1, D9); (e) **validation:** tests or measurements at multiples of the real peak, so headroom is shown and not just "it passes"; (f) **durability:** what happened afterwards, with a source (peak events survived, an incident-free window, low maintenance load, headroom still valid) and whether it held up without him; (g) other people's contributions named.
- *Strong:* self-started monitoring that found a real problem; a quick stop-gap followed by a root-cause fix; validation at 2x and 4x the real peak; later peak events or a quiet incident record cited from a source; a fix that held across a period with little attention.
- *Weak:* an assigned ticket presented as initiative; "no issues since" with no source or time window; a quiet period credited to a fix that other changes or lower traffic may explain; ignoring a later incident.
- *Durability rules:* state the window and the evidence (incident log, dashboards, peak-day results). Without a primary source recording the later period, a durability claim is **grade B at best**, and the claim reads "held through X" and not "no problems ever". If a later incident occurred, say what happened and how the system recovered; do not claim credit for a later recovery he wasn't part of. Check whether other people changed the system in the meantime.

## 2.3 Roles, verbs and grading

**Roles.** Describe his part with exactly one role per claim:

| Role | Definition | Typical evidence |
|---|---|---|
| Sole owner | Only accountable engineer | Sole assignee, ADR author, no co-authors |
| Lead | Set the technical direction; others built within it | Design doc/ADR author; others' PRs cite it; a lead names him |
| **Core contributor / key player** | One of the few engineers the project could not have shipped on that scope or date without; owned a named component, workstream or decision | See the "any three" list in Part 1 |
| Contributor | Delivered scoped pieces of someone else's plan | PRs/tickets, no design authorship |
| Reviewer / advisor | Shaped others' work | Review comments; adopted advice |
| Consumer | Used it | nothing to claim |

**Verbs by role** (never use a verb that implies more than the role supports; never use a weaker verb than the evidence supports):

| Role | Allowed verbs |
|---|---|
| Sole owner, Lead | architected, led, established, drove, owned |
| Core contributor | built, designed (the component), owned (the component), co-designed, delivered, migrated, de-risked, unblocked |
| Contributor | implemented, delivered, built (scoped pieces) |
| Reviewer / advisor | reviewed, advised, caught |

**Behavioural verbs** (unblocked, mentored, aligned, de-risked, caught, escalated, migrated) need only a specific instance, not sole ownership.

**Prefer / avoid (resume and interview wording).** Prefer: architected (Lead/Sole only), drove, aligned, unblocked, established, migrated, led, mentored, de-risked. Avoid as headlines: *worked on, helped, participated in, was responsible for* — they hide the part and the decision.

**Wording rules.** Always name the role context, the component or decision he owned, and the team size when known. Template: *"One of four core engineers on X; I owned Y and decided Z."* Forbidden: bare "we built" and bare "I built" for shared work. Credit peers by name where it helps; shared credit is stated, not diluted.

**Core-contributor evidence.** Any three of: (1) named in launch/kudos/demo credit by a lead or peer; (2) owner/author of a named component, epic or ticket set; (3) authored or co-authored a design doc, ADR or runbook the team built within; (4) a decision-maker or in the decision meeting; (5) on-call or release responsibility; (6) top-N author in his area. At least one must be from a source other than Gordon, and (6) alone never suffices. Hiring managers read "core contributor" as credible when it is specific (component, decision, team size) and checkable by a reference; they discount "instrumental" or "key member" with no named component.

**Grading rules.**
- **Composite:** a claim's grade is the lower of its role evidence and its outcome evidence, but the two may come from different primary sources.
- **Self-report:** a self-reported action backed by a verifiable anchor (PR, ticket, doc) is B. Self-report with no anchor is C. A contemporaneous journal entry outranks a retrospective AI summary; AI-generated summaries (`MILESTONE_SUMMARY.md`) and the Skills Inventory are C by default.
- **Third-party statements** outrank his own account of the same event. Unprompted and dated beats solicited.
- **Conflicts:** the primary source wins and the conflict is logged.
- **Partial evidence** is downgraded and annotated with what would lift it, never rejected.

## 2.4 Level calibration

**Benevity matrix (source of truth for title and scope).** L3 Senior = "within team"; L4 Staff = "within domain/product".

| L3 Senior (the bar) | Supporting dimensions | L4 Staff (next-level behaviour) |
|---|---|---|
| Owns outcome and delivery for epics, little oversight (shared ownership counts) | D4, D6, D9 | Large epics with ROI, planned across teams |
| Expert in one technical area, competent adjacent | D7, D1 | Systems architected for autonomous development across teams |
| Systematic cross-system debugging; builds observability | D2, D7 | Takes point on incidents in a domain; drives telemetry for several teams |
| Improves quality in medium areas via refactoring and abstractions | D1, D4, D9 | Significant abstractions that raise others' productivity |
| Helps others improve substantially (pair, review, teach) | D4, D5 | Widely regarded as a strong mentor across teams |
| Anticipates and communicates blockers, risks, cost before escalation | D2, D3, D9 | Highlights competing priorities and mitigations to leadership |
| Security lens on all work | D2 | Shapes team security strategy with the security team |
| Roadmap feedback from a user's perspective; weighs cost and value | D6, D10 | Creates features with product |
| Gathers context and works productively in unfamiliar areas of the team's domain | D11, D4 | Productive in any area of any codebase applicable to the role; expertise across related domains |
| Initiatives that affect the whole team (needing several people); owns the fix through to production | D12, D7, D1 | Foresees and prevents issues; initiatives across teams |

**Market framing (mid vs senior vs staff).** Interviewers outside Benevity often use this shape; map claims to it when preparing external interviews. Interviewers verify claimed level with follow-ups on scope, alternatives considered and what happened after launch.

| Dimension | Mid-level | Senior (the target) | Staff |
|---|---|---|---|
| Ownership | Owns a defined project, selects the solution | Defines an ambiguous roadmap and its trade-offs | Shapes multi-team strategy amid conflicting goals |
| Reach | Executes within team boundaries | Drives outcomes across cross-team dependencies | Creates org leverage through others' work |
| Proactivity | Initiatives for self | Initiatives affecting the whole team, needing 3+ people | Foresees and prevents issues |
| Conflict | Within own work | With coworkers or leads on a larger project's direction | Aligns groups with conflicting goals |
| Durability | One measurable result | Sustained impact across a team area | Capabilities that persist after they leave |

**How to treat next-level evidence.** The matrix says progression means exceeding the current level and showing **significant progress toward the next**. So genuine L4-type behaviour is welcome: record it, label it "next-level", and do not strip it. What is not allowed is claiming the **L4 title, scope or ownership** that the evidence doesn't support.

**Senior vs staff (short):** senior defines an ambiguous roadmap and its trade-offs, drives outcomes across dependencies, shows sustained impact across a team area. Staff creates org leverage and capabilities that persist after leaving.

**Staff evidence to collect over time (not required for senior):** ADRs or standards adopted by multiple teams; direction set across conflicting team goals; influence on org-wide testing or observability strategy; incident leadership across a domain; hiring and interviewing; mentoring beyond his team; delivery share of roughly 40–80% with the rest strategic.

## 2.5 AI-era adjustments

| Matrix expectation | Status | How to use it |
|---|---|---|
| Clean, tested, readable code | Necessary, not sufficient. Interviewers still test fundamentals, but AI makes this baseline cheap | Evidence is catching defects AI code hides |
| Testing pyramid; edge-case tests | Less diagnostic as a count | Value what tests caught, and whether a deterministic check decides pass/fail |
| Predictable delivery; velocity | Needs a baseline | See the AI rule below; forecasting evidence belongs in D9 |
| Architecture, trade-offs, decisions | **More diagnostic** | D1 carries the most weight |
| Security and privacy lens | **More diagnostic** (AI misses authorisation and privacy) | D2 |
| Debugging, production judgment, observability | **More diagnostic** | D7 |
| Writing the spec; reviewing output against it | **New, important** | D8 |
| Mentoring | **More diagnostic** (teaching others to direct and verify AI) | D4, D8 |
| AI risk and cost (prompt injection, data leakage, token cost) | **New** | D8 |
| Domain/code knowledge | Still strong (lets a human see the AI is wrong) | Link to D2, D8 |

**AI rule:** "I produced X quickly with AI" is **grade B** if it states a baseline (the original estimate counts) **and** the verification step, and an A-eligible result if a second source confirms. It is **grade X** only if it states neither.

**AI-assisted coding rounds (interview).** Interviewers judge how you direct, explain and verify the AI. Catching and fixing AI mistakes is one of the strongest signals — especially failure modes where output **succeeds technically and is still wrong** (against the approved design, not just the diff). Seniors are expected to handle unfamiliar problem shapes, connect technical and product judgment, and know when to trust, verify or slow down. Map these stories to D8 (and D2 when the catch was against a spec).

## 2.6 Using the criteria by artifact

| Artifact | Minimum grade | How |
|---|---|---|
| Resume headline | A | Decision or outcome first, then role, then (rarely) a scale cue; real numbers only |
| Resume supporting bullet | B | State the gap if one exists (omit the unknown number, don't estimate) |
| Interview story | A or B | Pick stories that pass the tests and span dimensions; keep one each for D5, D3, D1, D4; prepare three follow-ups (alternatives, after launch, what you'd change); a B story is fine if you say plainly what you don't have |
| Performance review | A or B | Organise by matrix competency; open with the 3–5 strongest D1/D2/D4/D5 items; state scope honestly; include a Growth section from the gaps |
| Evidence ledger / dossier | any | Grade each item and tag its dimension; counts, sizes and test numbers go in a `CONTEXT, NOT SIGNAL` appendix |

For behavioural questions, use the question table in Part 1. If no grade A/B story exists, say so and list what evidence to collect. Never invent one. In an interview, consistency under probing matters more than documentary proof, so an anchored self-reported action (B) is acceptable there even though the same claim needs more on a resume headline.

### Behavioural story shape
**Context → Challenge → Action (I) → Result → Learning.** Lead with the decision and result; give detail on demand. Signal areas interviewers commonly probe: ownership, perseverance, communication, conflict resolution, scope, ambiguity, growth, leadership (and Meta's four: resolving conflicts, navigating ambiguity, driving results, growing continuously). Map each prepared story to at least one D and one S.

### System design (interview)
Fundamentals are assumed. Go deep in ~2 areas from real experience; drive the discussion; spot what makes the system uniquely hard; name the limits of your own design. Judged on ambiguity handling, business context, trade-offs, practical intuition (monitoring, failure modes, deploys), moving between architecture and implementation, and collaboration under pushback. Prefer stories graded under D7 and D1; verify resilience claims against the code before using them.

### Writing rules for resume and cover letters
1. Lead with the signal: scope, decision or result first; technology last.
2. "I" actions, with explicit attribution for team work (role + component + team size).
3. Show reach: who used, depended on or adopted it.
4. Name a trade-off or failure mode where it fits.
5. Real numbers only. A missing metric is an open question, never an estimate (`TODO: impact?`).
6. Translate internal names (AIDLC, bolt, BTA/BIC, ticket keys) into plain terms.

## 2.7 Anti-patterns (full list)

**Evidence and wording (do not write these):**
- Leading with PR/commit/file/line/test counts or coverage
- Bare "we built X" with no statement of his part; bare "I built X" for shared work
- Upgrading verbs beyond the role (*reviewed* → *led*, *implemented* → *architected*)
- Presenting a team or project outcome without the team size and his role
- Treating a `PROJECTED` target as a result
- Fairy-tale or blame-shifting failure stories
- Journal-only or AI-written claims presented as fact
- Estimating a missing metric
- Customer names in external-facing text
- Claiming a shared catch as solely his
- Rejecting legitimate shared work because it wasn't sole
- Claiming L4 title or scope on L3 evidence
- Naming resilience patterns or technologies not present in the code
- Soliciting testimonials and presenting them as unprompted

**Interview delivery (read as mid-level or weak senior):**
- "We" disease: can't tell what the candidate did
- Context overload: long architecture setup, little on the actual challenge
- Vindication stories, or painting the other side as unreasonable
- Fairy-tale endings and humble-brag failures
- Too verbose, no frameworks, not thinking defensively, not steering the discussion

## 2.8 Maintenance
- Re-grade when a source changes (a number lands, a person confirms, a claim is contradicted).
- Log every downgrade and its reason in `_dossier/` so the audit trail stays honest.
- When Benevity updates the IC matrix, rebuild 2.4 and 2.5 from the Detailed sheet.
- When a category of evidence keeps appearing that this file doesn't cover, add a dimension.

---

## 2.9 Priority registers: schemas and aggregation

Keep one register per target, per run. Show each in the output even when empty ("searched A, B, C; nothing found; ask X").

**Register A. Business, user and scale numbers**

| Project | Metric | Value | Baseline (before) | Window / sample | Label | Source (link, author, date) | Whose number | His role | Share |
|---|---|---|---|---|---|---|---|---|---|

**Register B. Failures with a cost**

| Failure | His part (owned / shared / found) | Cost (elapsed days; dev-days only if sourced; revert; incident minutes; failed requests; slipped date; $) | What changed | Later example of the change working | Source | Fair-framing check |
|---|---|---|---|---|---|---|

**Register C. Mentorship with outcomes**

| Person | What Gordon did | Dated outcome (what they went on to own, ship or lead) | Source | Causal confidence | Adoption (who, how many, persistence, substantive?) | Quote (<15 words) / who to ask |
|---|---|---|---|---|---|---|

**Aggregation steps**
1. Collect rows from each source.
2. De-duplicate by event; merge sources into one row.
3. Normalise units and windows; keep the original wording alongside.
4. Cross-check conflicts; the primary source wins and the conflict is logged.
5. Link each row to the evidence card(s) it supports.
6. Produce the **gap list**: missing numbers, failures lacking a cost or a later example, mentees lacking an outcome, each with the person to ask and the system to query.

**Completeness bar for use in outputs:** a number needs a label, a source, and a baseline if one exists; a failure needs his part, a cost, what changed and a later example (otherwise it is incomplete and goes to the gap list); a mentee needs a named, dated outcome (otherwise `NO OUTCOME FOUND`).

---

# Appendix A. Gordon-specific calibration (update as evidence changes)

Current title per sources: **Senior Software Developer** (promoted 2024-06; HR to confirm wording). Grades reflect `resume-evidence-findings.md`, the Content Hub and ProVision reports. "Role" uses section 2.3; the grade is composite (lower of role evidence and outcome evidence).

| Item | Dim. | Role | Grade | What lifts it |
|---|---|---|---|---|
| Core engineer on the Teams app through Store approval (2026-08-07) and GA (2026-10-01). Role evidence: Fabio's kudos naming him among four direct-team engineers (2026-07-06); authored named components (idempotency slices, install gate, onboarding rewrite, ADR-003/004); in the options-memo decision; top author (corroboration only) | D3, D6 | Core contributor | **A** | Attach the specific behaviours Fabio cited; add post-GA adoption numbers when they exist |
| Core engineer on the Content Hub API and Portal 2019–2025. Role evidence: the 2024-06 promotion announcement credits him with building the API and Portal "from the ground up" (Laura Funfer); second-largest committer (corroboration only) | D3, D6 | Core contributor | **A (role)**; outcome B (no donation or reach numbers) | Business-metrics report is a useful lead (per-item donations, campaign results); confirm which items his work enabled |
| Stream Manager launched to all clients 2025-04-23, 28 clients by 2025-08-15; he was the main author of its audience-group and content-reference targeting API; thanked by name for the Pendo go-live | D6, D3 | Core contributor (main author of the targeting API) | **A** (outcome is the project's) | Confirm the API's role in the product; get Looker/New Relic numbers |
| Demo-day lead, credited by Johanna McBurnie (2026-07-09) | D3 | Lead (of the demo) | **A** | Already third-party and specific |
| Core contributor on the Giving service DynamoDB→Aurora migration (Self-Serve Matching Offers), completed over the weekend of 2025-06-21/22 with no incidents reported; wrote the migration runbook, the record-comparison verification script and the admin-restricted migration endpoint (#723); reversible staged cutover (flags, dual-write before read, exit plan with a cleanup script); credited by Camilo Rostoker for "driving outcomes to this new area so quickly". "Zero downtime" is wrong (a one-hour planned maintenance window was designed); "no discrepancies" and the dashboards are unconfirmed. See [[Evidence - Giving Service DynamoDB to Aurora Migration]] | D7, D1, D2, D3, D11 | Core contributor (runbook author, script, endpoint) | **A** (qualitative outcome ACTUAL via Slack kudos; role ACTUAL via Confluence/GitHub/credit); specific claims B/C | Final verification output; actual maintenance-window length; who built the dashboards; which design choices were his |
| Match Assurance backend (S3 upload, comparison gateway, Kafka consumer wiring, Phase 1 hardening); beta results are the project's | D6 | Core contributor (components confirmed on GitHub; architecture was Saeb Panahifar's) | **B-role** (no third-party credit found) | A lead's or peer's credit; confirm tenant isolation and thresholds in the code |
| Install-gate options memo and phased, flag-gated build (ENG-17612) | D1 | Core contributor (memo co-written with Fabio; built #612) | **B-outcome** (production effect unmeasured) | Open the Slack thread; confirm it was contested and who chose what; confirm the flag is on and any effect |
| Idempotency slices, multi-instance correctness (ENG-17206) | D1, D7 | Core contributor (six of about ten slice PRs) | **B-outcome** (targets projected, none measured in production) | A production run or duplicate-block count; remove "now blocked" until then |
| ADR-003 and ADR-004, built within by others | D1, D4 | Lead (of these decisions) | **B-outcome** | Show the PRs that followed each ADR |
| README / setup guide became the repo's maintained setup doc | D4 | Lead (author of the first version) | **B** (check that the seven others' edits were substantive) | Substantive-edit check; dated adopters |
| CWE-862 missing-authorization finding | D2 | Reviewer (shared with a bot and a reviewer) | **B** | Confirm the fix PR; credit as shared |
| Cloud Run public-invoker lock-down (ENG-18526) | D2, D7, D10 | Owner (Phase 1) | **B** | Phase 2 merge; platform/DevOps confirmation |
| ENG-17612 re-decision and revert (costed) | D5 | Owner of the direction | **B-outcome** | Dev-day cost; one later example; Fabio on whether the revert was planned |
| ENG-17916 / gateway repoint prod failures | D5 | Contributor | **B** | Confirm his share and the follow-up |
| Per-request auth design (OAuth token + per-client key; per-user audit trail) | D1 | Author (unconfirmed) | **C** | PR or ADR showing authorship and alternatives |
| Launch-eve release deferral | D2, D10 | Unconfirmed | **C** | Slack thread and the decision record |
| AI-generated code contradicting approved designs (three cases) | D2, D8 | Reviewer | **C** | PR review comments linked to the source spec |
| Re-plan to front-end-only scope under an access blocker; retiring the fake services (ST-31, ST-18) | D9 | Owner | **C** | PRs, the replanning thread |
| Fixes in other teams' code and cross-team redirect (ST-22, ST-29) | D10 | Contributor | **C** | The owning team's confirmation; the PRs |
| Mentorship: Bilal, Isabela, Brianna, Tarek | D4 | Contributor / advisor | **C** | One-sentence outcomes from each |
| Content Hub database performance (2022): investigated the DocumentDB spike with New Relic data (2022-03); wrote the peak-load JMeter tests and ran 1x, 2x (444 RPM) and probably 4x Giving Tuesday volumes in preprod (2022-05 to 2022-10); results framed the aggregation flag decision. His further account (temporary caching, scaling, read replica, replication-lag handling, "no issues since") is unverified. See [[Evidence - Content Hub Database Performance]] | D12, D7, D1, D9 | Owner of the investigation and load tests | **B-outcome** (investigation and tests ACTUAL; fix and durability C) | Who made the caching, scaling and replica changes and when; the 888 RPM results; GT 2023/2024 results; reconcile with the 2025 CPU spike |
| New Global Admin area at ProVision (2025), including a new service and technology (Aurora/MySQL): Camilo Rostoker credits him with "driving outcomes to this new area so quickly" (#kudos, 2025-06-23); Vyom Rastogi called the migration "a new service, new technology and… uneventful" | D11, D3 | Core contributor | **A** (ramp; third-party statement) | Dated first commit in the area vs the migration date; confirm which parts he owned |
| Joined the greenfield AI receipt service in its first week (repo created 2025-10-06; his first merged PR 2025-10-10) and became its second-largest contributor by Phase 1 | D11 | Core contributor | **B** (dates from GitHub; no third-party statement on the pace) | A lead's or peer's statement; confirm prior work in Java/AWS/Kafka was minimal |
| Moved from Java/Vue (Content Hub) to TypeScript/Node on Cloud Run for the Teams app, a new platform (first commit 2026-04-20; developer-setup guide merged the same day); started the groundwork unprompted; later learned the customer IT admin-consent process for the install gate and encoded it in an IT guide. See [[Evidence - Benevity Teams App Platform Ramp-Up]] | D11 | Core contributor | **B** (dates from GitHub; no third-party statement on the pace) | Fabio's or Johannes' statement on ramp speed; first owned deliverable date |
| Teams app: read the HLA critically at project start, flagged gaps in onboarding and identity flows and escalated a deviation to the architects (Slack 2026-04-29); drove the rework to the revised HLA (spine#74, BTA #6). Effect of his flags on the architecture is unconfirmed. See [[Evidence - Benevity Teams App Platform Ramp-Up]] | D2, D10, D1 | Reviewer / advisor on the HLA; Core contributor on the rework | **B-outcome** (escalation and rework ACTUAL; causation C) | An architect confirming which changes his flags caused |
| Teams app: owned specific pipeline improvements (single coverage run, parallel Docker build, ENG-19046, PR #802; Cloud Run IAM change; fakes-sidecar removal); CI time −24% in the PR's measurement, about −12% median / −25% p90 in an independent crude check | D9, D6 | Owner of the changes (Johannes Schmidt authored most of the pipeline) | **B-outcome (PRELIMINARY)** | Official n≥10 post-merge remeasure; Johannes' confirmation of what he owned |
| Perf testing, LLM feature, public proof, cross-team adoption | D7, D8, D4, D10 | none | **Gap** | See `Resume_Gap_Analysis_Oct2026.md`; build the evidence deliberately |

## Appendix B. Related notes
**Active (this folder):** [[Career Dossier v2.2]] · [[Tech Skills Inventory]] · [[AI Usage Reference]]

**Archived (`_archive/`):** prior dossier versions, Evidence notes, ProVision Impact Summary, resume-evidence findings/prompt, brag-2026, Hiring Signals stub, journal consolidation notes, `_dossier/`, `.claude/` skills. Wikilinks by note name still resolve.

Also: `Content Hub_ Business Metrics Report (Consolidated).md` · `Resume_Gap_Analysis_Oct2026.md` · `Engineering - Individual Contributor Skills Assessment.xlsx`

**Sources folded from Hiring Signals (2026-10-04):** Hello Interview; Tech Interview Handbook; PracHub; Levelop; techinterview.org; Formation; Karat engineering interview trends 2026.
