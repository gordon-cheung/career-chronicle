---
# Machine-readable settings. Validated by schemas/criteria.schema.json (run: python -m scripts criteria-check).
profile:
  person: Gordon Cheung
  organization: Benevity
  current_level: L3
  next_level: L4
  levels:
    L3: { title: Senior, expected_radius: team }
    L4: { title: Staff, expected_radius: multi_team }

# Entries store the generic id; output shows the label. To move to another company, change the labels.
# The skills matrix says L3 is "within initiative" and L4 "across initiatives"; the evidence criteria say L3 is
# "within team" and L4 "within domain/product". The labels below follow the matrix. Adjust as you iterate.
radius_scale:
  - { id: own, label: "own tasks" }
  - { id: team, label: "work cell / initiative" }
  - { id: multi_team, label: "across initiatives" }
  - { id: org, label: "domain or product (organization)" }
  - { id: company, label: "company-wide" }

# Applied by the Step 2 script before the model sees anything. Every match is listed as discarded with this reason.
noise_rules:
  - id: trivial_ack
    reason: "A short acknowledgement with no content"
    sources: [slack]
    text_regex: "(?i)^\\s*(thanks|thank you|ty|thx|ok|okay|yup|yes|no worries( at all)?|sounds good|\\+1|:[a-z0-9_+-]+:)[\\s!.]*$"
  - id: automated_title
    reason: "Dependency bumps and other automated changes"
    sources: [github]
    title_regex: "(?i)^(chore\\(deps\\)|build\\(deps\\)|bump\\s)"

# Goals that entries link to. status: open | met | missed.
# Example: - { id: G1, text: "Lead one cross-team design to a decision", status: open }
goals: []
---

# Career Chronicle criteria

The one file that decides what counts as relevant and how work is framed. Edit it as you iterate. Scripts and skills
read it; agents never write it. Sections are found by their `##` heading, so keep the headings stable (rename one and
`criteria-check` fails with a clear message).

Consolidated on 2026-12-10 from `config/criteria.md`, `config/reference/Work_Log_Guide_for_AI.md` ("the guide"),
`config/reference/Senior_Evidence_Criteria.md` ("the evidence criteria", revision 3) and the Engineering Skills Matrix
L3 and L4 extracts. The originals are in git history.

## Principles and honesty

**Context.** I am a senior software engineer. Goals: show I'm performing at the senior level and build a case for a
higher senior level or staff. I use the log to prepare for 1:1s, performance reviews, self-reviews, and promotion cases.
What matters most is **impact**, shown as the What (business impact) plus the How (competencies).

**The principle.** Seniority is judgment and leverage, not volume. For any piece of evidence ask: *what did Gordon
specifically decide, build, catch or enable, and what followed?* For shared work it is enough that his part is
**identifiable and material**. It does not have to be sole, and he does not have to be irreplaceable. Outcome beats
activity. Decisions beat deliverables. Corroboration beats self-report.

**Ground rules**
- **Never invent facts, metrics, quotes, names or dates.** If a number, date, name, or outcome isn't given, mark it
  `[needs metric]` (or `TODO: impact?`) and record who to ask. Never estimate.
- Err on the side of **oversharing**: include small wins and context. I can cut later.
- Write for a reader who wasn't there (my manager, a promotion committee). Don't assume they know the project.
- Use my words and first person ("I"). Be specific and plain. No hype or filler.
- Record things **as they happen**. Include the date.
- Keep each entry short, but include enough evidence to be believable.
- Don't claim credit for team work as mine alone.
- Don't leave out small wins or helping-others work.
- Don't use buzzwords or vague claims. A claim I can't back up weakens the whole log.

**Shared work counts.** Most real projects are built by teams. Being one of the main contributors or key players on a
significant project is real evidence of seniority and must not be rejected for lacking sole ownership. The test is
whether his part is *named, specific and checkable*, not whether it was his alone. Credit shared work with the role
scale (see Roles and verbs), and name the others fairly. Fair credit to peers is itself a senior signal.

**Reject on sight**
- Leading with counts or test numbers.
- Bare "we built" (no personal part) **and equally bare "I built" for team-built work**.
- Upgrading verbs beyond the role (*reviewed* → *led*, *implemented* → *architected*).
- A team outcome presented without the team size and his role.
- `PROJECTED` presented as a result.
- Fairy-tale or blame-shifting failures; humble-brag failures.
- Journal-only or AI-written claims presented as fact.
- Estimating a missing metric.
- Customer names in external-facing text.
- Claiming a catch alone when it was shared.
- Naming patterns or technologies not in the code.
- Rejecting legitimate shared work because it wasn't sole.
- Claiming L4 title or scope on L3 evidence.
- Soliciting testimonials and presenting them as unprompted.

## Relevance

Record anything that **takes time and has impact**. Busywork without real value does not belong.

**Work to include**
- **Important code changes**: features, fixes, refactors, migrations, performance improvements, new tooling. Note the
  problem, the approach, and the result. Example: a reliability fix after repeated outages.
- **Code reviews**: notable reviews I gave (caught a serious bug, improved a design, taught a pattern, unblocked
  someone); reviews that shaped how others write code.
- **Design documents**: docs I wrote, reviewed, or drove to a decision (RFCs, architecture proposals, technical specs).
  Who reviewed it, what trade-offs I weighed, what was decided.
- **Discussions**: technical debates, stakeholder conversations, decisions I influenced, disagreements I helped resolve.
- **Planning**: roadmaps, estimates, project breakdowns, prioritization, dependency planning, running planning sessions.
- **Helping out others**: mentoring, onboarding, unblocking a teammate, helping with testing, pairing, answering
  questions, knowledge sharing.
- **Postmortems**: incidents I led or contributed to, the root cause, the follow-up actions I drove, how it prevented a
  repeat.
- **Anything else that takes time and has impact**: on-call work, hiring and interviews, cross-team coordination,
  process improvements, documentation.

Also capture, as separate items: peer feedback and praise; evidence (completed projects, links to docs and pull
requests, screenshots of praise); goals and outcomes; feedback I received, including constructive feedback and what I
did about it; things I stretched myself on.

**For product work, look for**: product ideas I raised and tradeoffs I offered ("Suggested a tradeoff that cut
engineering effort"); edge cases I mapped, especially ones solved without code; early validation I ran (hallway testing,
a work-in-progress demo to the product manager, a team bug bash); user and business results after rollout.

**For platform work, look for**: teams that adopted what I built, and what it saved them; integration and support work I
did with them; the business outcome behind the technical metric (an internal payments SDK means other teams don't
integrate providers themselves).

**Also record**: onboarding improvements; help I gave across teams and relationships I built.

**Noise: not evidence on its own**
- Busy work: work that takes effort but provides no real value.
- Scheduling and logistics chatter, acknowledgements, automated notifications.
- Activity metrics as headline evidence: commit counts, PR counts, commit-share %; lines changed, files changed, PR size;
  test counts and coverage %; speed claims with no baseline; CI or tooling tweaks unless team behaviour measurably
  changed; tool or technology lists as proof of depth; tenure as proof of seniority.

Activity metrics are *allowed only* (a) as corroboration of a role claim ("top contributor to the onboarding area over
nine months"), never as the headline and never as proof of quality; (b) as a small scale cue inside a stronger verified
claim; (c) as the measured result of a decision ("set a floor after X escaped to production; N regressions caught"),
where the decision is the claim; or (d) in an appendix labelled `CONTEXT, NOT SIGNAL`. Outcome, scale and cost numbers
about users, money, reliability and time are wanted, not dropped (see Impact).

## Impact (the What)

Every entry about impactful work should have a number or concrete outcome where possible.

**Kind of impact: product or platform.** Label every impactful entry as one or the other (or both).
- **Product work**: tied to company KPIs like revenue, cost savings, conversion, usage, customers affected.
- **Platform work**: tied to KPIs one level below, such as latency, reliability or uptime, incident count, developer
  productivity (build or deploy time, time saved per engineer). State the business outcome behind the technical metric.

**Priority targets.** Always look for these three across every source, aggregate per project, and report the result
even when nothing is found ("searched A, B, C; nothing; ask X").

1. **Business, user and scale numbers**

| Category | Examples | Where they usually live |
|---|---|---|
| Money / giving | donation dollars and count, volunteer sign-ups and hours, matched dollars, campaign totals | Product Hub pages, Looker/GA4, launch and kudos posts |
| Reach / adoption | clients or tenants enabled, active users, share of clients, nonprofits supported, install and completion rates | Confluence Product Hub, beta results, Looker, Jira epics |
| Efficiency | admin time per task before/after, % fewer returns or duplicates, hours saved | PRD success metrics (usually PROJECTED), post-GA reports |
| Reliability / performance | p50/p95/p99, requests per second, error rate, uptime, incident minutes, peak-day capacity | New Relic/Grafana, load-test reports, RCAs |
| Cost | infrastructure cost added or avoided, fees reduced, instance counts | #cab and devops threads, cost reports |
| Quality outcomes | regressions caught, defect-escape rate, satisfaction ratings | Beta results, QA reports |
| Delivery vs plan | shipped by the committed date, estimate vs actual | Jira, launch plans |

2. **Failures with a cost**: a real failure he owned, with his part (owned or shared), the cost (elapsed days; dev-days
   only if sourced; a revert; rework; incident minutes; failed requests; a slipped date; money), what changed, and one
   later example of the change working. Fair framing: do not blame others; do not dress a team failure as personal or a
   planned proof-of-concept as a blunder.
3. **Mentorship with outcomes**: a named person and what they went on to own, ship or lead, with dates. What Gordon did
   (pairing, a guide, reviews, a delegated task); the outcome; causal confidence (if their trajectory began before his
   help, say so). "Helped X" with no outcome is not an outcome: mark `NO OUTCOME FOUND` and list the person to ask.

**Rules for every number**
- **Baseline**: record the before (5 minutes → under 30 seconds), not just the after.
- **Window and sample**: the period, the population, the size ("82% of 700+ respondents").
- **Label**: `ACTUAL` (measured), `PROJECTED` (target or forecast, written "targeted"), `TEAM-CONTEXT` (about the team,
  not his), `UNVERIFIED` (journal-only or unbacked; never external).
- **Whose number**: the project's, not his; state his role separately.
- **Small or early numbers** are reported honestly with their context; never inflated, hidden, or silently combined.
- **Shareability**: customer-identifying or non-public figures are flagged `SHAREABILITY: CHECK`.
- **Never estimate.** No number found → `TODO: impact?` and the owner to ask.
- **Lagging results**: product results can take weeks. Mark the entry `[follow up]` with a date and ask for the numbers
  then.

If the metric isn't obvious, ask: what was the problem before, and what changed after? Is there a dashboard, report, or
ticket with before/after numbers? How many people or services use this, and how often? How much time or money did it
save, over what period? What would have happened if we hadn't done it? Did a manager, stakeholder, or customer comment
on the outcome? If no metric can be found, record a clear qualitative outcome and mark `[metric not available]`.

**Phrase ladder for project numbers, by role**

| Role | Wording |
|---|---|
| Lead / Sole owner | "Led X, which reached Y" |
| Core contributor | "One of the core engineers on X, which reached Y; I owned Z" |
| Contributor | "Contributed Z to X, which reached Y" |
| Reviewer / advisor | "Reviewed and advised on X" (no outcome claim) |

## Radius and level

**Impact radius: how far did it reach?** Use the ids in `radius_scale` (front matter).
- Expected at the current level (L3, Senior): `team`. The matrix scope for Senior is "within initiative (Simple: within
  work cell)"; the evidence criteria say "within team".
- Expected at the next level (L4, Staff): `multi_team`. The matrix scope for Staff is "across initiatives (Simple:
  within initiative / bolt)", focus "leading & facilitating work"; the evidence criteria say "within domain/product".
- Note how many people, teams, or systems were affected, and how complex the problem was.
- If the radius is bigger than the current level, flag it: that's promotion evidence.
- If the radius is only my own work (`own`), say so honestly. Don't inflate it.

**Next-level evidence.** Progression means exceeding the current level and showing significant progress toward the
next. Genuine L4-type behaviour is welcome: record it and label it "next level" (`next_level: true` on the competency).
What is not allowed is claiming the L4 title, scope or ownership that the evidence doesn't support.

**Senior vs staff (short).** Senior defines an ambiguous roadmap and its trade-offs, drives outcomes across
dependencies, and shows sustained impact across a team area. Staff creates org leverage and capabilities that persist
after they leave.

**Staff evidence to collect over time** (not required for senior): ADRs or standards adopted by multiple teams;
direction set across conflicting team goals; influence on org-wide testing or observability strategy; incident
leadership across a domain; hiring and interviewing; mentoring beyond his team; delivery share of roughly 40–80% with
the rest strategic.

## Competencies (the How)

Show how the work was done, not just what was done. Tag entries with the competency ids below (the id is the heading in
lower case with punctuation replaced by hyphens, for example `human-in-the-loop-judgment`). Each competency gives the
current-level (L3) and next-level (L4) text; use the L4 text to decide `next_level`.

Source: Engineering Skills Matrix – AI-DLC Update, single-level extracts for Senior (L3) and Staff (L4). **Very early
draft.** The full Detailed matrix is the source of truth; performance reviews use Detailed. Licensed under CC BY 4.0
https://creativecommons.org/licenses/by/4.0/

### Technical

#### Technical
- **L3:** Consistently delivers clean, performant, secure production-grade code that is modular, easily testable, and easily understood. Code accounts for edge cases & errors. Improves technical quality in medium sized areas through refactoring and abstractions. Owns all changes (AI included) end to end: only ships what can be explained and defended.
- **L4:** Consistently delivers clean, performant, secure production-grade code and introduces well-designed, significant abstractions and technical improvements to minimize tech debt and make other developers and agents more productive. Sets review standards for AI PRs within teams and portfolios.

#### Quality
- **L3:** Understands the testing pyramid, and writes basic tests as well as higher level tests in accordance with it. Always writes tests to handle expected edge cases and errors gracefully, as well as happy paths, and addresses flaky test issues. Owns the test approach for their teams deliverable: the mix of unit, integration, contract, E2E and exploratory testing, chosen by risk. Owns failures their or their teams changes cause, including flaky tests, and resolves them. Uses bolt QE artifacts (test strategy, catalogs, conformance) when present. Performs helpful code reviews that promote code quality.
- **L4:** Sets the testing approach for the work cell and uses quality metrics (escaped defects, change failure rate, flaky test rate, pipeline stability) to find gaps. Works with the cell to recommend solutions and through code reviews to apply best practices for testing and quality, including pre-PR construction validation. Ensures tests and quality metrics are automatically run via CI. Holds the cell accountable to fixing its own pipeline failures and to exploratory testing where it applies. Coaches engineers to decide what to test themselves, using CoE guidance.

#### Debugging & Application Support
- **L3:** Proficient at using systematic debugging to diagnose all issues located to a single system component. Uses systematic debugging to diagnose cross component issues, sometimes with help from more senior engineers. Proficient in fixing or changing the flow of code to production.
- **L4:** Expert at using systematic debugging to diagnose all issues within the scope of the active bolt's services and is able to take point on incidents for those services. Expert in fixing or changing the flow of code to production. Leaves durable runbooks and handoff notes for BAU and the next work cell.

#### Observability & Performance & Scalability
- **L3:** Is aware of Benevity's monitoring philosophy. Helps tune and change monitoring for the work cell. Works with stakeholders so stories include performance criteria. Uses operational data for the active initiative as a basis for suggesting stability, performance, and scale improvements. Owns performance and scalability for the work cell's units: sets targets from the non-functional requirements, runs the performance libraries and fixes hot spots. Keeps performance checks in the pipeline and fixes regressions they cause. Brings in the performance engineers for problems that need specialist analysis.
- **L4:** Drives telemetry and monitoring work for the work cell based on the organization's monitoring philosophy. Uses operational data for the initiative to drive stability, performance, and scale improvements, and leaves durable dashboards/runbooks for the next cell. Ensures the bolt has performance requirements and they are verified before release. Uses test and production data to find capacity and scaling risks and plans work to address them. Holds the cell to fixing its own performance regressions. Review and validates the performance critieria in PRD, and HLA.

#### Data and Database
- **L3:** Owns the data model, queries and migrations for the work cell's units: suitable data types and constraints, safe online migrations, and query performance at realistic data volumes. Tests with representative data. Brings in the database performance specialists early for risky changes.
- **L4:** Ensures the bolt's data design meets volume, growth and availability requirements and that migrations are safe to deploy. Sets review standards for AI-generated SQL and migrations in the cell. Anticipates database capacity and cost risks.

#### Rapid context acquisition
- **L3:** Productive across the work cell's active units. Surfaces missing context as durable bolt artifacts rather than tribal knowledge. Has depth in a portion of the active initiative.
- **L4:** Quickly ramps a work cell onto brownfield or greyfield systems by modeling components, interactions, and data flows from architecture resources, reverse engineering, and code. Leaves portable context for the next cell.

#### Software Architecture
- **L3:** Consistently designs or refactors code to be aligned with the overall architectural strategy and decisions. Utilizes abstractions and code isolation effectively and participates in architectural decisions, including approving AI-proposed designs during Inception/Construction.
- **L4:** Architects systems using well accepted design patterns to allow for iterative, autonomous development and non-functional requirements. Anticipates future use cases and makes design decisions that minimize the cost of future changes. Facilitates HLA/unit decomposition and ADRs at bolt pace.

#### Technical Expertise
- **L3:** Expert in at least one technical area (infra, data, server, async, UI/UX, security, streaming, orchestration, etc) with competency in adjacent areas and experience in others.
- **L4:** Expert in at least one technical area (infra, data, server, async, UI/UX, security, streaming, orchestration, etc) with proficiency in adjacent areas and experience in others.

#### Security & Privacy
- **L3:** Consistently applies a security-first lens to work cell delivery. Champions "fix by default" by addressing root causes instead of surface-level patches. Catches security flaws in peer reviews and coaches peers on preferred remediations.
- **L4:** Acts as a security ally on the work cell, upholding Product Security and InfoSec policies. Directs the cell toward preferred remediations that eliminate vulnerability classes at design and code boundaries. Leaves durable security context for future cells.

#### Agent orchestration & tooling
- **L3:** Fluent with spine-local and plugin skills across Inception and Construction. Unblocks common tooling failures for the work cell. Keeps local environment consistent with the developer setup checklist.
- **L4:** Improves work cell effectiveness with tooling: documents playbooks, coaches others on skills/MCP usage, and escalates systemic tooling gaps. Avoids hand-rolled flows that bypass skills.

#### Human-in-the-loop judgment
- **L3:** Consistently applies human-in-the-loop gates at design and code boundaries. Detects common failure modes (hallucinated requirements, mockup drift, over-scope). Holds the work cell accountable for explainable AI-assisted changes.
- **L4:** Sets review standards for AI-assisted work on the work cell. Coaches others on when to approve, revise, or regenerate. Escalates responsible-AI concerns appropriately.

#### Contract-first & QE gates
- **L3:** Owns contract and QE gate hygiene for units they deliver: keeps specs/tests aligned, uses Prism/mocks when applicable, and blocks merge when gates fail without a clear waiver.
- **L4:** Drives contract-first and QE practice on the work cell. Ensures Inception outputs include needed QE/contract artifacts and Construction honors them. Coaches others on gate failures.

### Collaboration, Influence & Leadership

#### Teamwork
- **L3:** Understands and exhibits Benevity core values. Consistently helps work cell members overcome obstacles, resolve blockers, and complete work. Gives or shares credit where due. Approaches disagreement non-defensively with inquisitiveness, utilizing the merits of opinions and experiences from all parties for constructive conversations. Is open to changing their perspective and plans based on others' input.
- **L4:** Understands and exhibits Benevity core values. Consistently helps work cell members overcome obstacles, resolve blockers, and complete work. Sometimes does the same for other work cells. Gives or shares credit where due. Approaches disagreement non-defensively with inquisitiveness, utilizing the merits of opinions and experiences from all parties for constructive conversations. Is open to changing their perspective and plans based on others' input.

#### Driving alignment
- **L3:** Has conversations based on organizational strategy and technical goals with work cell members when appropriate to ensure cell alignment and improve skills. Strongly oriented towards goals and ensures the work cell is continuously working towards shared initiative goals. Provides a balance of technical and business context.
- **L4:** Fosters a culture within the work cell of having conversations based on organizational strategy and technical goals to ensure alignment and improve skills. Strongly oriented towards goals and ensures the cell is continuously working towards initiative goals. Works to provide stakeholders a balance of technical and business context.

#### Effective communication
- **L3:** Communicates effectively, clearly, concisely in written and verbal form on both technical and non technical subjects, and in an audience-oriented way through appropriate channels; documents technical decisions in ADRs and durable bolt artifacts. Actively listens to others and ensures they are understood. Pays attention to nonverbal communication. *(The source cell says "no change" from L2, so the L2 text applies.)*
- **L4:** Is able to communicate effectively with a diverse work cell. Fosters a culture of clear, concise, effective, audience-oriented communication on their cell, ensuring members actively listen to others and are understood by all parties; documents technical decisions in ADRs and bolt SSOT artifacts within the cell and across the organization. Actively demonstrates these behaviours. Pays attention to nonverbal communication.

#### Feedback
- **L3:** Delivers praise and constructive feedback to their team, teammates, and manager in a useful and respectful manner. Accepts feedback graciously and acts on it to improve. Delivers feedback to their team's business stakeholders when opportunities arise.
- **L4:** Fosters a culture of delivering praise and constructive feedback respectfully within their team(s) and respective business stakeholders. Actively demonstrates these behaviours and acts graciously on any provided feedback to improve.

#### Decision making
- **L3:** Takes ownership of decisions along with work cell members; accountable for making clear pragmatic decisions in alignment with organizational goals, backing decisions made, and taking responsibility for their success. Participates in organization-wide decisions affecting their cell via the architecture program. Practices human-in-the-loop gates on AI design and code.
- **L4:** Takes ownership of decisions made on their work cell by helping members make clear pragmatic decisions in alignment with organizational goals, backing decisions made, and taking responsibility for their success. Reviews organization-wide decisions affecting their initiatives via the architecture program. Raises awareness for how biases (including AI over-trust) impact decisions and ensures accountability is practiced within the cell. Demonstrates these behaviours themselves.

#### Mentoring & Learning
- **L3:** Seeks out mentorship to grow their own experience and for on-the-job training. Regarded as a strong mentor through mentorship of work cell members via pairing, code reviews, teaching sessions, and AI-DLC facilitation. Helps other engineers improve substantially through these means. Seeks out mentoring opportunities specifically to create cell redundancy and backfill ability.
- **L4:** Seeks out mentorship to grow their own experience and for on-the-job training. Widely regarded as a strong mentor within the initiatives and craft areas they work via pairing, code reviews, teaching sessions, T4T presentations, creation of learning materials, etc. Is referred to for deep expertise in several areas and for their capability to develop others. Seeks out mentoring opportunities specifically to create work cell redundancy and backfill ability.

#### Artifact & knowledge portability
- **L3:** Treats the spine as SSOT for planning context. Proactively captures missing context as artifacts. Leaves runbooks and notes that support fungible staffing and BAU handoff.
- **L4:** Sets the work cell's bar for portable knowledge. Ensures bolts are resumable by others. Contributes useful cross-bolt context to shared resources when appropriate.

### Execution & Impact

#### Reliability, delivery & accountability
- **L3:** Ensures commitments are realistic, understands priority and urgency, and delivers accordingly. Anticipates and communicates blockers, delays, and cost ballooning before escalation. Clarifies expectations within the work cell. Owns outcome and delivery for medium units, including paired spine/target delivery when in Construction, with responsibility in every PR they review.
- **L4:** Anticipates and communicates blockers, delays, technical risks and cost ballooning within the work cell's bolt before escalation. Clarifies expectations with the cell and external stakeholders, including mitigation plans. Owns outcome and delivery for large units/bolts, with responsibility for code quality, solution design, and technical decisions. Balances bolt delivery with BAU/KTLO. Ensures local quality gates and pre-PR validation before review.

#### Prioritization, dependencies & work breakdown
- **L3:** Reviews units, stories and tasks critically and ensures they are appropriately sized for continuous integration and incremental delivery, and prioritized correctly in alignment with impact and organizational strategy. Ensures acceptance criteria and dependencies are present. Highlights competing priorities that impact the work cell or active bolt.
- **L4:** Reviews initiative/bolt-wide work critically and ensures it is appropriately broken into units with dependencies highlighted and well understood by the work cell. Fosters a culture of priority setting and urgency aligned with impact and organizational strategy. Highlights competing priorities and works with leadership to mitigate them.

#### Dealing with ambiguity
- **L3:** Handles risk, change, and uncertainty within their personal scope of work effectively. Decides and acts responsibly without having the total picture during routine business and when in high pressure situations. 60-90% of time is focused on delivery (coding, deploying, reviews, etc).
- **L4:** Effectively handles risk, change, and uncertainty within their team(s). Decides and acts responsibly in their work with their team(s) without having the total picture during routine business, as well as when in high pressure situations. Balances needs of execution and strategic work; 40-80% of time is focused on delivery (coding, deploying, reviews, etc).

#### Strategic work
- **L3:** Collaborates and decides on their team's engineering work based on the organization's engineering strategy, together with their teammates and senior engineers.
- **L4:** Collaborates and decides on their team(s) engineering work based on organization's engineering strategy, together with their teammates and senior engineers. Involved in work on organizational engineering strategy.

#### Process thinking
- **L3:** Regularly thinks about work cell practices and processes and discusses improvements. Participates regularly in organizational AI-DLC practices and keeps bolt state/audit accurate.
- **L4:** Thinks about work cell practices and processes and regularly discusses improvements. Collaborates with others to improve organizational AI-DLC practices (stage gates, depth levels, WIP of one initiative per cell).

#### AI-DLC facilitation
- **L3:** Facilitates Inception stages and Construction gates for the work cell. Keeps audit/state accurate. Makes human-in-the-loop approvals explicit. Manages depth/WIP appropriately for the bolt.
- **L4:** Coaches a work cell through a full bolt. Unblocks skills/MCP/process issues. Balances bolt delivery with BAU. Improves cell operating rhythm (mob rituals, status, handoffs).

#### Benevity ecosystem
- **L3:** Has a thorough understanding of the active initiative's product context and how it maps to business strategy. Has a basic understanding of adjacent capabilities that affect the bolt.
- **L4:** Has a thorough understanding of initiative strategy and how it maps to market trends. Understands adjacent capability strategies well enough to make cross-capability tradeoffs during a bolt.

#### Product approach
- **L3:** Thoroughly understands the business model in relation to the active initiative. Participates in Mob Discovery and roadmap feedback with product partners from a user's perspective, voicing appropriate concerns about product and technical design.
- **L4:** Evaluates and creates new product features in collaboration with product partners from a user's perspective. Regularly participates in initiative shaping and feedback with a user's perspective. Proactively suggests product and technical design to benefit users and infrastructure, aware of design and compliance concerns.

#### Economic thinking
- **L3:** When taking action, weighs execution/build/maintenance costs and value in order to take the most economic action. Uses this thinking in their own work, and to make suggestions to teammates.
- **L4:** When taking action, weighs execution/build/maintenance costs and value in order to take the most economic action. Uses this thinking in their own work, and to foster a culture within their team where people apply economic thinking to make timely decisions.

## Roles and verbs

Describe his part with exactly one role per claim.

| Role | Definition | Typical evidence |
|---|---|---|
| Sole owner | Only accountable engineer | Sole assignee, ADR author, no co-authors |
| Lead | Set the technical direction; others built within it | Design doc/ADR author; others' PRs cite it; a lead names him |
| Core contributor / key player | One of the few engineers the project could not have shipped on that scope or date without; owned a named component, workstream or decision | See the "any three" list below |
| Contributor | Delivered scoped pieces of someone else's plan | PRs/tickets, no design authorship |
| Reviewer / advisor | Shaped others' work | Review comments; adopted advice |
| Consumer | Used it | nothing to claim |

Role ids used in records: `sole_owner`, `lead`, `core_contributor`, `contributor`, `reviewer`, `consumer`.

**Core-contributor evidence.** Any three of: (1) named in launch/kudos/demo credit by a lead or peer; (2) owner or
author of a named component, epic or ticket set; (3) authored or co-authored a design doc, ADR or runbook the team built
within; (4) a decision-maker or in the decision meeting; (5) on-call or release responsibility; (6) top-N author in his
area (corroboration only). At least one must be from a source other than Gordon, and (6) alone never suffices.

**Verbs by role.** Never use a verb that implies more than the role supports; never use a weaker verb than the evidence
supports.

| Role | Allowed verbs |
|---|---|
| Sole owner, Lead | architected, led, established, drove, owned |
| Core contributor | built, designed (the component), owned (the component), co-designed, delivered, migrated, de-risked, unblocked |
| Contributor | implemented, delivered, built (scoped pieces) |
| Reviewer / advisor | reviewed, advised, caught |

**Behavioural verbs** (unblocked, mentored, aligned, de-risked, caught, escalated, migrated) need only a specific
instance, not sole ownership. Avoid as headlines: *worked on, helped, participated in, was responsible for, involved in*.
They hide the part and the decision.

**Wording rules.** Always name the role context, the component or decision he owned, and the team size when known.
Template: *"One of four core engineers on X; I owned Y and decided Z."* Say "I" for what I did and "we" for what the team
did, and be honest about the split. Credit peers by name where it helps; shared credit is stated, not diluted. Hiring
managers read "core contributor" as credible when it is specific and checkable; they discount "instrumental" or "key
member" with no named component.

## Work type and tags

Tag each entry.

1. **Type of work: Produce, Organize, Publish**
   - **Produce**: day-to-day artifacts like code, design docs, postmortems, code reviews.
   - **Organize**: things that help get things done: organizing meetings, setting up initiatives, introducing better
     ways of working (workflow improvements, bug bashes).
   - **Publish**: promoting my work via 1:1s, presentations at org or company-wide meetings, knowledge-sharing sessions,
     other internal or external events.
   - If I organized or published something, say so explicitly. The more senior I am, the more of this is expected.
2. **Kind of impact**: product or platform (see Impact).
3. **Impact radius** (see Radius and level).
4. **The How**: competency ids (see Competencies).
5. **Stretch**, if it applies.
6. **Context**: note whether it was wartime or peacetime, so speed or quality choices are judged fairly.

**Stretch.** Work where I pushed myself beyond my comfort zone: learning something new fast (a language, system, domain,
technique); taking on a challenge I was unfamiliar with; work beyond my current scope or level (org-level scope, leading
a larger initiative, driving a cross-team effort); doing something for the first time (leading an outage, facilitating a
meeting, presenting to a large group, proposing a new initiative, leading a project). Record what I stretched on, why it
was a stretch, what I learned, the result, and any feedback I asked for. Tag as **Stretch**. Mix stretching, executing
and coasting; avoid stretching too long, which can lead to burnout. If a stretch resulted in next-level behaviour, flag
it as promotion evidence. *Only I can say something was a stretch: tag it only when my note says so.*

## Writing an entry

**Structure (keep it short)**
1. **What I did**: one sentence, specific.
2. **Why it mattered**: the problem or business need.
3. **Result**: the metric or concrete outcome (the What).
4. **How**: the competency or quality shown (the How).
5. **Tags**: Produce / Organize / Publish, Product / Platform, impact radius, Stretch.
6. **Evidence**: links, docs, pull requests, praise, screenshots.

**Example (format only, not real data)**
> **[Date] Reduced checkout API latency (Platform, Produce, org-level)**
> I redesigned the caching layer for the checkout API after repeated slow responses during peak traffic. p95 latency
> dropped from X ms to Y ms `[metric]`, used by N teams `[radius]`. I wrote the design doc and ran a review with three
> teams `[organize]`, then presented it at the engineering all-hands `[publish]`. Shows design and architecture and
> collaboration. Evidence: [design doc], [PR], [Slack praise screenshot].

**Style rules**
- Lead with the signal: the result, decision or scope first, technology last ("Cut deploy time by 40%" beats "Worked on
  deploy pipeline").
- Prefer numbers, then names of systems or teams, then plain description. Real numbers only.
- "I" actions, with explicit attribution for team work (role + component + team size).
- Show reach: who used, depended on or adopted it.
- Name a trade-off or failure mode where it fits.
- Avoid vague words: "helped with", "worked on", "involved in". Say what I actually did.
- Translate internal names (AIDLC, bolt, BTA/BIC, ticket keys) into plain terms for readers outside the team.
- No exaggeration.

**Special entry types**
- **Peer feedback and praise**: the who (role, not just name), when, what they said, and what it was about. Keep the
  exact words. Note whether it came from a peer, a more senior colleague, a stakeholder, or my manager; more senior
  people carry more weight. Unprompted, dated praise outranks solicited testimonials. Praise aimed at a whole team
  supports a role claim only if it names me. Constructive feedback goes here too, with what I changed afterwards.
- **Helping others (glue work)**: who I helped, what the problem was, what I did, and the result. Easy to miss because
  others get the credit; always log it and tag it. Show balance: it sits next to my own impactful work, not instead of
  it.
- **Organized work**: what I set up or coordinated (meetings, initiatives, new ways of working, bug bashes), who it
  involved and what it enabled.
- **Published work**: where and how I shared it (1:1, org meeting, knowledge-sharing session, event), the audience size
  and any reaction.
- **Hard or unusual work**: note when the work was unusually complex or took heroic effort (an outage I led, a hard
  design problem).
- **Goals and outcomes**: the goal I set (ideally agreed with my manager), the outcome, and whether it met or exceeded
  expectations.

## Gap questions

When an entry is thin, record an open question instead of guessing. Each question has a type.

| Type | Ask |
|---|---|
| `metric` | What was the outcome, and is there a number? Is there a metric to check later, and when? |
| `outcome` | What changed for users or the business? Which teams or users benefited, and are they using it? Which goal does it tie to? |
| `role` | What exactly was my part versus the team's? How many people, teams, or systems did it reach? |
| `praise` | Did anyone give feedback or praise? Can I have the exact words or a link? |
| `mentee_outcome` | Did I help anyone with it? Who, how, and what did they go on to own or ship? |
| `other` | Did I organize or publish anything around it? Was this a stretch? What competency does it show? Did I suggest a product change or a tradeoff? |

**Prompts by moment**
- After an outage: what was the impact? What did I do? What follow-ups did I drive? Did anyone give feedback?
- After a meeting I ran: what was decided, and how did people say it went?
- After a presentation: who attended, and what could have been clearer?
- After a proposal: was it accepted, and what would strengthen the case?
- After a project: what changed for users or the business?

**Completeness bar.** A number needs a label, a source, and a baseline if one exists. A failure needs his part, a cost,
what changed and a later example; otherwise it is incomplete and stays an open question. A mentee needs a named, dated
outcome; otherwise `NO OUTCOME FOUND`. Every unresolved question records who to ask and what was already searched.

## Appendix: evidence dimensions and grading

Not loaded by the daily steps. Used for grading initiative cards, reviews and promotion cases.

**Signal catalogue (S1–S13).** Dimensions D1–D12 are how evidence is graded; signals are how interviewers hear it.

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

**The twelve kinds of evidence that count**

| # | Evidence | One-line test |
|---|---|---|
| D1 | Decisions that changed an outcome | Alternatives, the call, who decided, what happened after |
| D2 | Problems caught before they cost something | What would have broken, for whom, by when |
| D3 | Trusted when things were uncertain | A named third party says so, about a specific behaviour |
| D4 | Work that changed what the team could do | Who adopted it, and did it persist without him |
| D5 | Honest ownership of mistakes | His part, a real cost, what changed, a later example |
| D6 | Outcomes the work contributed to | Sourced, labelled number; project result stated as the project's |
| D7 | Production depth, reliability and operability | Failure modes, detection, rollback, on-call, incident leadership |
| D8 | AI judgment and verification | What the AI got wrong, how it was caught, what practice changed |
| D9 | Pragmatic judgment | What he cut, simplified, deleted, costed or forecast, and how it turned out |
| D10 | Cross-team and stakeholder influence | Who outside his team moved, because of what, with what result |
| D11 | Ramping into unfamiliar areas | What was new to him, dated first contribution, an owned deliverable soon after, a third party on the pace |
| D12 | Initiative, and how it held up | Did he start it unassigned; mitigation, root cause, durable fix, validated headroom; what happened afterwards, with a source |

**The dimensions in detail** (matrix competency names and signal ids in parentheses)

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
- *Composite rule:* if the role evidence (A) and the outcome evidence (A) come from separate primary sources, the claim is A.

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
- *Qualifies:* working productively in a language, stack, domain, service, product or team that was new to him, and reaching a meaningful, owned contribution quickly with little oversight.
- *Test:* (a) what was unfamiliar, with evidence it was new; (b) time from start to the first meaningful deliverable, with dates; (c) quality of the ramp; (d) what he then owned and who relied on him; (e) what he left behind to shorten the next person's ramp; (f) a third-party statement about the pace or calm.
- *Strong:* a dated first contribution followed by an owned deliverable, with a named person crediting the pace; joining a greenfield service in its first week and becoming a main contributor.
- *Weak:* "quick learner" with no dates; breadth listed as keywords; an area he already knew; a ramp whose first deliverable needed heavy rework. Self-described ramp-up with no anchor is grade C; first-commit dates plus an owned deliverable is B; add a third-party statement for A.

**D12. Initiative, and how it held up** (Execution & Impact, Decision making, Dealing with ambiguity; S1, S6, S9)
- *Qualifies:* something he started or took on without being assigned, carried from detection through mitigation to a durable fix, with evidence of how it held up afterwards. Initiative **plus durability** is the signal; either alone is weaker.
- *Test:* (a) trigger and evidence he started it; (b) immediate response; (c) root cause found with data; (d) the durable fix and the alternatives weighed; (e) validation at multiples of the real peak; (f) durability afterwards, with a source; (g) other people's contributions named.
- *Weak:* an assigned ticket presented as initiative; "no issues since" with no source or time window; a quiet period credited to a fix that other changes or lower traffic may explain; ignoring a later incident.
- *Durability rules:* state the window and the evidence. Without a primary source recording the later period, a durability claim is **grade B at best**, and reads "held through X", not "no problems ever".

**Grades**

| Grade | Meaning | Can be used as |
|---|---|---|
| **A** | The **outcome** is in a primary source **and** his **role** is evidenced (the two may come from different primary sources) | Headline bullet, lead story, review summary |
| **B** | Documented, with one gap: the outcome is unmeasured (**B-outcome**) or his share is unverified (**B-role**). Also: a self-reported action backed by a verifiable anchor (PR, ticket, doc) | Supporting bullet; interview detail |
| **C** | Journal-only, AI-written summary, or self-report with no anchor | A lead to chase; not for external use |
| **X** | Contradicted by a source, or on the drop list | Remove and log why |

Partial evidence is downgraded and annotated with what would lift it, not rejected.

**Grading rules.** Composite: a claim's grade is the lower of its role evidence and its outcome evidence, which may come
from different primary sources. Third-party statements outrank his own account; unprompted and dated beats solicited.
Conflicts: the primary source wins and the conflict is logged.

**Six tests** (pass / partial / fail): (1) attribution, material part; (2) corroboration by a source besides Gordon;
(3) so-what in one sentence with no counts; (4) follow-up: alternatives, what happened after, what you'd change;
(5) honesty: would a named colleague disagree? (any fail means rewrite); (6) level: L3 behaviour, with next-level
behaviour labelled as such. Scoring: all pass → A-eligible; one fail or several partials → B; two or more fails → C.
Always write down what would lift the grade.

**AI-era adjustments**

| Matrix expectation | Status | How to use it |
|---|---|---|
| Clean, tested, readable code | Necessary, not sufficient | Evidence is catching defects AI code hides |
| Testing pyramid; edge-case tests | Less diagnostic as a count | Value what tests caught, and whether a deterministic check decides pass/fail |
| Predictable delivery; velocity | Needs a baseline | Forecasting evidence belongs in D9 |
| Architecture, trade-offs, decisions | More diagnostic | D1 carries the most weight |
| Security and privacy lens | More diagnostic | D2 |
| Debugging, production judgment, observability | More diagnostic | D7 |
| Writing the spec; reviewing output against it | New, important | D8 |
| Mentoring | More diagnostic | D4, D8 |
| AI risk and cost | New | D8 |
| Domain/code knowledge | Still strong | D2, D8 |

**AI rule:** "I produced X quickly with AI" is grade B if it states a baseline and the verification step, and
A-eligible if a second source confirms. It is grade X only if it states neither.

**Priority registers** (one per target, shown even when empty)
- Register A, numbers: Project | Metric | Value | Baseline | Window / sample | Label | Source | Whose number | His role | Share
- Register B, failures: Failure | His part | Cost | What changed | Later example | Source | Fair-framing check
- Register C, mentorship: Person | What Gordon did | Dated outcome | Source | Causal confidence | Adoption | Quote / who to ask

Aggregation: collect rows from each source; de-duplicate by event; normalise units and windows keeping the original
wording; cross-check conflicts (the primary source wins, log the conflict); link each row to its evidence; produce the
gap list with the person to ask and the system to query.

## Appendix: later uses

Not loaded by the daily steps. For weekly rollups, reviews, promotion cases and interviews.

**Weekly routine**: ask what I produced, organized, and published; who I helped, and what praise or feedback I got; ask
for missing metrics; tie entries to my goals; list anything to raise in my next 1:1.

**Reviewing the log**: check for a balanced mix of produce, organize and publish (more organizing and publishing over
time); product and platform entries with metrics; team-radius entries and signs of org or company-wide radius; helping
others balanced against own impactful work; peer feedback and praise, especially from more senior people; stretch
entries and a healthy mix of stretching, executing and coasting; competency examples; goals vs outcomes; gaps (weeks
with nothing logged, entries with no outcome, missing metrics).

**Using the log**
- 1:1s: pull recent wins, challenges, and help I need. Share the work log with my manager.
- Self-review: organize entries into the What, the How, goals and outcomes, competencies, peer feedback, and praise.
- Performance review: share the brag document. Organise by matrix competency; open with the 3–5 strongest D1/D2/D4/D5
  items; state scope honestly; include a Growth section from the gaps.
- Promotion case: select entries that show next-level impact and radius, plus peer feedback. Summarize by theme, with
  evidence. Check each next-level competency has at least one entry, and list the ones that don't.
- Custom builds: for any custom build I cite, ask what off-the-shelf option was considered.

**By artifact**

| Artifact | Minimum grade | How |
|---|---|---|
| Resume headline | A | Decision or outcome first, then role, then (rarely) a scale cue; real numbers only |
| Resume supporting bullet | B | State the gap if one exists (omit the unknown number, don't estimate) |
| Interview story | A or B | Pass the tests; span dimensions; keep one each for D5, D3, D1, D4; prepare three follow-ups |
| Performance review | A or B | Organise by matrix competency; open with the strongest items; include a Growth section |
| Evidence ledger / dossier | any | Grade each item; counts and sizes go in a `CONTEXT, NOT SIGNAL` appendix |

**Which story for which question**

| Question | Use |
|---|---|
| Time something went wrong | D5 (if none, say no grade A/B story exists) |
| Ambiguous situation | D3, D1 |
| Disagreement / influence without authority | D1 (other side stated fairly), D10, D4 |
| Mentoring / growing others | D4 with a named mentee outcome |
| Technical depth / system design | D7, D1 |
| Prevented a problem | D2 |
| Tradeoffs, scope, cost, deadlines | D9, D1 |
| Working with product / other teams | D10 |
| Using AI | D8 |
| Learning something new | D11, D3 |
| Took initiative / something you fixed that held up | D12, D7, D1 |
| Impact / results | D6 stated as project outcome + his role |

**Behavioural story shape.** Context → Challenge → Action (I) → Result → Learning. Lead with the decision and result;
give detail on demand. Map each prepared story to at least one D and one S.

**System design (interview).** Go deep in ~2 areas from real experience; drive the discussion; spot what makes the
system uniquely hard; name the limits of your own design. Prefer stories graded under D7 and D1; verify resilience
claims against the code first.

**AI-assisted coding rounds (interview).** Interviewers judge how you direct, explain and verify the AI. Catching AI
mistakes that succeed technically and are still wrong (against the approved design, not just the diff) is one of the
strongest signals. Map these stories to D8 (and D2 when the catch was against a spec).

**Market framing (mid vs senior vs staff)**

| Dimension | Mid-level | Senior | Staff |
|---|---|---|---|
| Ownership | Owns a defined project, selects the solution | Defines an ambiguous roadmap and its trade-offs | Shapes multi-team strategy amid conflicting goals |
| Reach | Executes within team boundaries | Drives outcomes across cross-team dependencies | Creates org leverage through others' work |
| Proactivity | Initiatives for self | Initiatives affecting the whole team, needing 3+ people | Foresees and prevents issues |
| Conflict | Within own work | With coworkers or leads on a larger project's direction | Aligns groups with conflicting goals |
| Durability | One measurable result | Sustained impact across a team area | Capabilities that persist after they leave |

**Interview delivery anti-patterns**: "we" disease; context overload; vindication stories or painting the other side as
unreasonable; fairy-tale endings and humble-brag failures; too verbose, no frameworks, not thinking defensively, not
steering the discussion.

**Maintenance**: re-grade when a source changes (a number lands, a person confirms, a claim is contradicted); log every
downgrade and its reason; when the IC matrix changes, update the Competencies section; when a category of evidence
keeps appearing that this file doesn't cover, add a dimension.

## Appendix: known evidence

Not loaded by the daily steps. Personal calibration carried over from the evidence criteria (Appendix A). It is data
about past work rather than criteria; a candidate for seeding `memory/initiatives/` cards later.

Current title per sources: **Senior Software Developer** (promoted 2024-06; HR to confirm wording). "Role" uses the role
scale; the grade is composite.

| Item | Dim. | Role | Grade | What lifts it |
|---|---|---|---|---|
| Core engineer on the Teams app through Store approval (2026-08-07) and GA (2026-10-01). Role evidence: Fabio's kudos naming him among four direct-team engineers (2026-07-06); authored named components (idempotency slices, install gate, onboarding rewrite, ADR-003/004); in the options-memo decision; top author (corroboration only) | D3, D6 | Core contributor | **A** | Attach the specific behaviours Fabio cited; add post-GA adoption numbers when they exist |
| Core engineer on the Content Hub API and Portal 2019–2025. Role evidence: the 2024-06 promotion announcement credits him with building the API and Portal "from the ground up" (Laura Funfer); second-largest committer (corroboration only) | D3, D6 | Core contributor | **A (role)**; outcome B | Business-metrics report is a useful lead; confirm which items his work enabled |
| Stream Manager launched to all clients 2025-04-23, 28 clients by 2025-08-15; main author of its audience-group and content-reference targeting API; thanked by name for the Pendo go-live | D6, D3 | Core contributor | **A** (outcome is the project's) | Confirm the API's role in the product; get Looker/New Relic numbers |
| Demo-day lead, credited by Johanna McBurnie (2026-07-09) | D3 | Lead (of the demo) | **A** | Already third-party and specific |
| Core contributor on the Giving service DynamoDB→Aurora migration (Self-Serve Matching Offers), completed over the weekend of 2025-06-21/22 with no incidents reported; wrote the migration runbook, the record-comparison verification script and the admin-restricted migration endpoint (#723); reversible staged cutover; credited by Camilo Rostoker for "driving outcomes to this new area so quickly". "Zero downtime" is wrong (a one-hour planned maintenance window was designed); "no discrepancies" and the dashboards are unconfirmed | D7, D1, D2, D3, D11 | Core contributor | **A**; specific claims B/C | Final verification output; actual maintenance-window length; who built the dashboards; which design choices were his |
| Match Assurance backend (S3 upload, comparison gateway, Kafka consumer wiring, Phase 1 hardening); beta results are the project's | D6 | Core contributor (architecture was Saeb Panahifar's) | **B-role** | A lead's or peer's credit; confirm tenant isolation and thresholds in the code |
| Install-gate options memo and phased, flag-gated build (ENG-17612) | D1 | Core contributor (memo co-written with Fabio; built #612) | **B-outcome** | Open the Slack thread; confirm it was contested and who chose what; confirm the flag is on and any effect |
| Idempotency slices, multi-instance correctness (ENG-17206) | D1, D7 | Core contributor (six of about ten slice PRs) | **B-outcome** | A production run or duplicate-block count |
| ADR-003 and ADR-004, built within by others | D1, D4 | Lead (of these decisions) | **B-outcome** | Show the PRs that followed each ADR |
| README / setup guide became the repo's maintained setup doc | D4 | Lead (author of the first version) | **B** | Substantive-edit check; dated adopters |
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
| Content Hub database performance (2022): investigated the DocumentDB spike with New Relic data (2022-03); wrote the peak-load JMeter tests and ran 1x, 2x (444 RPM) and probably 4x Giving Tuesday volumes in preprod (2022-05 to 2022-10); results framed the aggregation flag decision. His further account (temporary caching, scaling, read replica, replication-lag handling, "no issues since") is unverified | D12, D7, D1, D9 | Owner of the investigation and load tests | **B-outcome** | Who made the caching, scaling and replica changes and when; the 888 RPM results; GT 2023/2024 results |
| New Global Admin area at ProVision (2025), including a new service and technology (Aurora/MySQL): Camilo Rostoker credits him with "driving outcomes to this new area so quickly" (#kudos, 2025-06-23); Vyom Rastogi called the migration "a new service, new technology and… uneventful" | D11, D3 | Core contributor | **A** | Dated first commit in the area vs the migration date; confirm which parts he owned |
| Joined the greenfield AI receipt service in its first week (repo created 2025-10-06; his first merged PR 2025-10-10) and became its second-largest contributor by Phase 1 | D11 | Core contributor | **B** | A lead's or peer's statement; confirm prior work in Java/AWS/Kafka was minimal |
| Moved from Java/Vue (Content Hub) to TypeScript/Node on Cloud Run for the Teams app (first commit 2026-04-20; developer-setup guide merged the same day); started the groundwork unprompted; later learned the customer IT admin-consent process for the install gate and encoded it in an IT guide | D11 | Core contributor | **B** | Fabio's or Johannes' statement on ramp speed; first owned deliverable date |
| Teams app: read the HLA critically at project start, flagged gaps in onboarding and identity flows and escalated a deviation to the architects (Slack 2026-04-29); drove the rework to the revised HLA (spine#74, BTA #6). Effect of his flags on the architecture is unconfirmed | D2, D10, D1 | Reviewer / advisor on the HLA; Core contributor on the rework | **B-outcome** | An architect confirming which changes his flags caused |
| Teams app: owned specific pipeline improvements (single coverage run, parallel Docker build, ENG-19046, PR #802; Cloud Run IAM change; fakes-sidecar removal); CI time −24% in the PR's measurement, about −12% median / −25% p90 in an independent crude check | D9, D6 | Owner of the changes (Johannes Schmidt authored most of the pipeline) | **B-outcome (PRELIMINARY)** | Official n≥10 post-merge remeasure; Johannes' confirmation of what he owned |
| Perf testing, LLM feature, public proof, cross-team adoption | D7, D8, D4, D10 | none | **Gap** | Build the evidence deliberately |
