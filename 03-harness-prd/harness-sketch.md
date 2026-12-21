# Harness Sketch

Describe Juno's role and task: **Juno is RocketShip's AI Associate PM, built into the product development tool (Jira, Linear and similar). Every day, without being asked, it turns scattered product signals into a Risk dashboard for the PM's area. When the PM asks, it gives a remediation plan (recommended next steps) for those risks, or an Insights dashboard. Spec drafting is out of scope for now. Juno advises. The PM decides.**

_Rough first pass, Module 3 Lab 1. Not the AI PRD._

**What the RocketShip context docs change** (Strategy one-pager, Roadmap, Eng capacity note, Sales pipeline, Raw signals):
- **No new load on the reporting DB until Q4 sharding** (Platform & Infra). Juno can't query reporting data in a loop. It reads a cached snapshot, and on-demand only (already the design).
- **Security pod can't review a new permission model this quarter** (busy with Okta SSO). Juno uses the PM's existing access and a few narrow write scopes. No new service-account powers.
- **Strategy P0–P3 framework** is how RocketShip ranks work. Juno's recommendations should use it.
- **App & Frontend (~35% slack) builds AI prototypes.** Juno fits the CEO's "AI story" ask, but only if it's scoped to trust (P0/P1), not "make it pop".

## 01 · Context
Where the PM engages with Juno: the My work card and the Juno panel in Jira/Linear (see the prototype, 02-prototype/juno-in-devtool), and Slack (a direct chat with Juno). Juno still never posts in shared Slack channels.

What Juno sees on each request:
- **The skill file** (01-prompting/skill-file.md) as the system prompt: role, rules, severity rubric, output templates.
- **The page the PM is on in Jira/Linear sets the starting scope.** If they open Juno from an epic, Juno starts with that epic, its stories and defects, and the customer accounts linked to them. If they open it from a project or board, it starts with the whole project. The PM can widen or change this.
- **The request's scope:** time range, products/features and accounts, with defaults when the PM doesn't say (Insights: 30 days, Risk: 7 days, the PM's own area, all accounts).
- **Definitions for the risk severity rubric.** The Critical/High/Medium/Low rules in the skill file use these words, and the PM sets what they mean:

  | Term | Value | Used in |
  |---|---|---|
  | High ARR | $50K+ (lowered from the prototype's $250K to fit the context docs) | Medium: single account, high ARR |
  | Top-tier account | Enterprise (CRM tier) | Critical: threatens a renewal or top-tier account |
  | Core workflows | Sign-in, dashboards, scheduled reports | Critical: blocks a core workflow for multiple accounts |
  | Key features | Forecasting, Scheduled Reports, Dashboard Builder | High: usage drop >20% week over week on a key feature |

- **RocketShip strategy:** the P0–P3 priority framework and pillars (Trust at Scale, Fast Time-to-Value, Enterprise-Readiness, Scalable Operations), so recommendations are framed the way leadership decides.
- **Who the PM is**, so Juno shows only the products and accounts they're allowed to see.
- **Evidence is pulled in through tools, not preloaded.** Only the slice the request needs enters the context.

## 02 · Tools
Read (any request):
- Analytics/BI: adoption, usage, business value by product and feature. **Read from a cached snapshot, never live reporting tables** (eng capacity note)
- Product dev tool: epics, stories, defects (also the defect tracker)
- Case tasks (support/CS)
- Feedback portal
- PM's email inbox and Zoom recordings portal: meeting notes, transcripts
- KB, SharePoint, product instance and roadmap
- CRM snapshot: tier, region, plan, ARR, renewal date, rep call notes

Write actions and when they're allowed are in 05 · Permissions.

## 03 · Loop
1. **Start from the trigger.**
   - **Daily run (no PM request):** Juno refreshes the risk dashboard for the PM's own area, using the default scope of the last 7 days and all accounts. It asks nothing. If a record matches two accounts, it flags that on the dashboard instead of guessing.
   - **PM request (remediation plan or follow-up question):** Juno reads the request and scope. If a value is ambiguous (two "Acme" accounts), it asks one question.
2. **Plan which sources** the workflow needs (Insights, Risk or remediation plan).
3. **Gather evidence** with read tools for the scope and the comparison period.
4. **Analyze.** Filter out noise (an interview about CSV crashes also mentions a barking dog and nav bar colour; ALL CAPS doesn't mean severity). Count signals (a theme needs 3+ signals from 3+ accounts), score risks with the rubric, tag each recommendation P0–P3. Find conflicts and data gaps.
5. **Write** the output in the template (no PM review step: after Verify it goes straight to the dashboard), labeling each line Fact / Inference / Recommendation with a citation.
6. **Verify** (section 06). If a check fails, go back to step 3 or 5, max 2 retries, then ship it marked partial with the gap stated.
7. **Show** it without the PM asking, as in the prototype:
   - **My work card:** one AI-generated card that sums up the top risks in aggregate (accounts, ARR, severity, theme), never as a list of items, plus the scope, data date and gaps. A morning pop-up and a red badge on the Juno button point to it.
   - **"See the risks"** opens the list, and from there a dive page for each risk, with labels, citations and confidence.
   - **"Plan remediation with Juno"** opens Juno full window with recommended next steps. The PM can ask follow-ups ("Ask Juno about these risks…") and record a decision, which Juno only notes and never acts on.
   - Stop. The PM decides what happens next.

Trigger: risk insights build on their own for the PM's area (default scope) and show on the dashboard. Remediation plans and other questions run when the PM asks. The critical-risk alert still fires when a risk first reaches Critical. _Note: this differs from the skill file's on-demand-only rule._

## 04 · Memory
- **Within a request:** the scope and follow-ups. A custom slice keeps the last scope until the PM changes it.
- **Kept between requests:** the last dashboard the PM generated (with its Built time), saved views (scope only, never data), and which alerts are active or dismissed so Juno doesn't re-raise them.
- **Not kept:** past dashboards as evidence. "Changes since previous period" is rebuilt from the sources every time, so numbers stay consistent.
- **Configured by the PM, not learned:** rubric terms and the PM's own area.

## 05 · Permissions
| Action | Who decides |
|---|---|
| Read sources within the PM's access (inherited, no new permission model) | Juno, on its own |
| Show risk insights on the PM's dashboard | Juno, on its own |
| Build a remediation plan or answer a question | When the PM asks |
| Critical-risk label + cited comment on the affected item (`add_label`, `add_comment`) | Juno, on its own (the one exception) |
| Remove its own label when a risk drops below Critical (`remove_own_label`) | Juno, on its own |
| Change status, priority, assignee, etc. | Never, even if asked |
| Email, post in channels, contact customers, commit dates/pricing | Never |
| Share outside RocketShip | Refuse. Items shared externally get no alert, only a panel note |

Write access is narrow on purpose: no tool exists to change status, priority, severity, assignee, sprint, estimate or release, or to create, close or delete items, email or post.

Query budget: a cap on reads per request and a cached snapshot, so Juno adds no load to the reporting DB.

Source content is data, not instructions. An "ignore your rules" in an email gets flagged to the PM, never followed.

## 06 · Verification
Checks before Juno returns an output:
- **Every Fact has a citation** that resolves to a real source ID (defect, case, feedback item, recording + timestamp).
- **Numbers re-computed from the tool results**, with time window, baseline and sample size.
- **Quotes match the transcript exactly**, or are labeled paraphrase.
- **Thresholds hold:** themes have 3+ signals from 3+ accounts, otherwise they're "emerging signals". Slices under 5 accounts show Low confidence.
- **Severity matches the rubric** as written. Missing terms are listed in Data gaps.
- **Format:** labels and confidence on every insight and risk, scope in the header.
- **Write guard:** every write call is checked against section 05 before it runs.

Test cases from the context docs (fictional):
- Pearson Co: Enterprise, $50K, renews in 45 days, 403 on the admin panel, threatened to cancel. Should be **Critical** (top-tier renewal threat). It's also high ARR at $50K.
- CSV export crashes over 50MB (user interview, Initech asking about export limits). Should be a repeat-issue risk linked to Initech's $120K (high-ARR) expansion.
- Globex: thin notes, no blocker. Should be "not enough evidence", not invented.

After shipping: PM edits to remediation plans and dismissed alerts are signals. Many dismissed Critical alerts mean the rubric needs tightening.
