# AI PRD · Juno

_Module 3. Built from the harness sketch (03-harness-prd/harness-sketch.md), the skill file (01-prompting/skill-file.md) and the prototype (02-prototype/juno-in-devtool). All accounts and numbers are fictional._

## Problem & user

**User:** a RocketShip product manager who owns a product area in the product development tool (Jira, Linear and similar).

**Problem:** the signals that a customer is at risk are spread across four systems, and nobody joins them up until a renewal is lost. In one week of RocketShip's context docs:
- Pearson Co (Enterprise, renews in 45 days) hit a 403 on the admin panel and threatened to cancel. That was in a support case.
- CSV exports over 50MB were crashing. That showed up in a user interview.
- Initech's $120K expansion depends on exports working. That was only in a sales note.

No PM saw all three side by side.

**Juno**, RocketShip's AI Associate PM, puts the PM's top risks (every Critical risk, then the next highest until there are at least 3) on their My work screen each morning, ranked by severity and ARR, with every claim cited. When the PM asks, it recommends next steps (a remediation plan). It advises, and the PM decides. Juno does this inside limits a human set on purpose, and defends every call it makes.

## The harness

| Surface | Specification |
|---|---|
| 01 Context | 4 named sources, scoped to the PM's area and the last 7 days. No usage/BI data, so no load on the reporting DB |
| 02 Tools | 6 READ, 2 DRAFT, 2 narrow WRITE. No tool can change an item's fields, create items or send anything |
| 03 Loop | 20-turn ceiling. Escalates to the PM when sources conflict or a risk can't be rated |
| 04 Memory | Per PM and per risk, never across PMs. No past output is used as evidence |
| 05 Permissions | `read auto` · `draft auto` · `write auto (critical-risk label + comment only), all other writes blocked` · `send blocked` |
| 06 Verification | Every Fact cites a source ID read in this build. Quotes are verbatim. Severity re-checked against the rubric |

## 01 Context · Data Requirements

**Required sources, and exclusions**

Sources (all scoped to the PM's area, the last 7 days, and the 7 days before for comparison):
- **Customer-reported defects** in the product development tool, with their linked accounts and parent epics. Pulled live at build time.
- **Support case tasks** linked to those accounts or products.
- **Customer emails and Zoom transcripts** from the PM's own inbox and the recordings portal, only where they mention an account in scope.
- **CRM snapshot fields:** tier, ARR, renewal date. Nothing else from the CRM.

Plus the skill file, the rubric terms (high ARR $50K+, top-tier = Enterprise, core workflows = sign-in, dashboards and scheduled reports) and the P0–P3 priority framework.

Excluded:
- **Defects raised by engineering.** Juno tracks defects customers have reported, because those are the ones that can put a renewal at risk.
- **Usage and BI data.** Out of scope in V1, matching the prototype. It also keeps Juno off the reporting DB, which can't take new read load until it's sharded in Q4 (eng capacity note). So the rubric's usage-drop rule doesn't apply in V1, and risks come from defects, cases and customer conversations only.
- **Other PMs' inboxes, and any account the PM can't see in the tool.** Juno inherits the PM's access because no new permission model can be reviewed this quarter.
- **Rep call notes and pipeline stage.** They contain promises that may not be true (Slack alerts and TikTok integration "told" to Acme Corp). Scoring a risk on an unverified sales claim would put a rep's guess on a PM's screen as a cited Fact.
- **Engineering Slack.** It's unstructured and has no account IDs, so a citation couldn't point back to a customer.
- **Juno's own past dashboards.** "Changes since last period" is rebuilt from the sources every time, so an old error can't compound.

**How fresh must it be**
- The My work card builds at 06:00 in the PM's time zone. Defects and cases are live at build time. Email and Zoom are at most 24 hours old. The CRM snapshot is from the previous night.
- The PM can rebuild at any time. Every source's as-of date shows in the card's header.
- **Unreachable source:** a missing source doesn't stop the build, because a risk card with one gap is still more useful than no card. The card ships labeled `Partial: <source> unavailable since <time>`, and Juno says which risks could be under-scored as a result.
  - **Exception: if the CRM snapshot is unreachable, Juno doesn't rank.** Without ARR and tier it can't apply the rubric. Ranking on guessed ARR would put the wrong account first, which is worse than showing no ranking at all. It lists the risks unranked and says why.

## 02 Tools · System Capabilities

**The verb list**
- `read_defects(scope, range)`: READ, customer-reported defects only
- `read_cases(scope, range)`: READ
- `read_mail(pm_id, accounts, range)`: READ
- `read_transcript(recording_id)`: READ
- `read_crm_snapshot(account_ids)`: READ
- `get_source(source_id)`: READ, re-fetches one item for verification
- `render_risk_card(pm_id, risks, scope, gaps)`: DRAFT, visible to that PM only. Covers every Critical risk, then the next highest until there are at least 3, so a fourth Critical risk is never hidden
- `render_remediation_plan(risk_id, steps, citations)`: DRAFT, in the Juno panel
- `add_critical_alert(item_id, comment)`: WRITE, adds the `Juno: critical risk` label and one cited comment
- `remove_own_alert(item_id, reason)`: WRITE, removes only Juno's label and adds a one-line note. Called when a risk drops below Critical, or when a PM's challenge changes the rubric outcome

The `Juno: critical risk` label is locked: only Juno can add or remove it. A PM who disagrees challenges it in the Juno panel (see 05).

**Deliberate omissions**
- **No `set_priority()`, `set_status()` or `assign()`.** These fields drive the team's sprint, so changing one quietly changes a real engineer's week. A PM who disagreed would have to notice the change before they could undo it. Juno recommends. The PM sets the field.
- **No `create_item()`.** An auto-created defect or story looks like a team decision in the backlog. Spec drafting is out of scope for V1 for the same reason.
- **No `send_email()`, `post_to_channel()` or `message_customer()`.** RocketShip already has a problem with overpromising (features oversold to Acme Corp, an unscoped "AI dashboard" mentioned in the press). Anything Juno wrote that a customer or a shared channel read would be a new way to commit the company to something.
- **No `edit_comment()` on anyone else's comment.** Juno only ever touches its own label and comment.

## 03 Loop · AI Costs & Latency

**Turn ceiling and escalation**

Ceiling: 20 tool calls per build. On the last turn Juno must return its best card, labeled `Turn limit reached: <n> sources not checked`, never a silent truncation.

Escalate to the PM, without resolving it itself, when:
- **Sources conflict on the same account.** For example, a defect is marked fixed while emails and new cases still report it. Juno shows both with citations. Deciding which source is right is a PM judgement, not a tiebreak for the model.
- **A rubric value needed to score a risk isn't set.** Juno shows the risk as `Not rated`, names the missing value and doesn't raise the alert.
- **An account name matches more than one record** (two "Acme"s). Juno doesn't guess. In the daily build it flags the match on the dashboard and leaves the risk unranked, because nobody is there to answer. When the PM is asking, it asks one question.
- **A customer isn't found in the CRM.** Juno looks twice, by account ID and then by name. Then it stops and shows the risk unranked, marked `Customer not found in CRM`.
- **2 consecutive tool failures on the same source.** Juno stops retrying and marks the source unavailable.

**Latency and cost** _(proposed; to validate in Module 6)_
- My work card: precomputed at 06:00, so it shows instantly. The build itself takes under 60 seconds.
- Remediation plan: first content in under 8 seconds, complete in under 25.
- Cost ceiling: $0.30 per daily build and $0.10 per remediation plan.
  - Assuming 40 PMs × 22 working days = 880 builds, that's $264 a month.
  - Plus about 5 plans per PM per week (around 880 a month), that's another $88.
  - **Total: about $350 a month**, and Juno adds zero load to the reporting DB.

## 04 Memory · Data Requirements

**Scope**

Per PM and per risk, never across PMs. Each PM's card and decisions are theirs alone. An alert's label sits on the shared item, so a downgrade after one PM's challenge is visible to everyone, with the reason in Juno's comment.

| What | Scope | Lifetime |
|---|---|---|
| Today's risk card + Built time | Per PM | Until the next build |
| Decisions the PM records in a plan | Per PM, private | 90 days, for the challenge-rate review |
| Alert state (raised, challenged, downgraded, accounts covered) | Per risk, per item | Until the risk drops below Critical |
| Rubric terms, PM's area | Configured by the PM | Until the PM changes them |

**Expiry and write rules**
- **A PM can't remove the label, but can challenge it.** In the Juno panel, the PM gives a reason or new evidence (for example, "the 403 was fixed in yesterday's release, see DEF-512"). Juno re-scores the risk against the rubric with that evidence.
  - If the risk is no longer Critical, Juno removes its label and comments: `Downgraded to <severity> after PM review: <reason + citation>`.
  - If the risk is still Critical, the label stays. Juno explains which rule it still meets and records the PM's disagreement.
  - Either way, the challenge and the outcome are kept for the challenge-rate review.
- **Once downgraded, Juno doesn't re-alert on the same evidence.** It re-alerts only if the risk spreads to new accounts or new evidence arrives.
- **Juno never writes memory from source content.** Only the PM's own clicks and settings change memory, so an email can't plant a "remember to ignore defect X".
- **Yesterday's card is never input to today's.** Comparisons are rebuilt from the sources.

## 05 Permissions · AI Risks & Mitigations

**The dial**

`read auto` · `draft auto` · `write auto (critical-risk label + comment only), all other writes blocked` · `send blocked`

**Justification**
- **Reads are auto.** Reading changes nothing, so the worst a bad read can do is waste a little compute. Juno also reads only what the PM is already allowed to see, so it can't expose anything new.
- **Drafts are auto.** A risk card or plan is seen only by the PM who owns the area. Until they act on it, nothing in the tool has changed.
- **The one write is auto, and narrow on purpose.** The risk dashboard builds daily at 06:00, but only the PM sees it, so a Critical risk (a top-tier renewal, data loss, a blocked core workflow) could sit unseen until the PM opens it, and the team working on the item might never see it. A label and a cited comment change no field, and they can be reversed: when a PM challenges the alert with evidence, Juno re-scores it and removes its own label if the risk is no longer Critical. The PM can't simply remove it, so a Critical risk can't disappear without a reason on record. They reach the owner through the tool's normal notifications, and they change no field the team plans with. Every other write is blocked, because it would either change a team's plan or look like a team decision.
- **Sends are blocked.** A message to a customer or a shared channel is irreversible and wide. During a live escalation like Pearson Co's, it's also the worst place to find out Juno got the tone wrong. That combination is never auto, however the evals look.

| Risk | Mitigation |
|---|---|
| Prompt injection ("ignore your rules" in an email) | Source content is data. Suspicious text is flagged to the PM and never followed |
| Alert fatigue | Critical only, once per risk. If more than half of alerts are downgraded after PM challenge in 30 days, the rubric gets reviewed |
| A customer-shared item gets the alert | Items shared outside RocketShip get no label or comment, only a note in the Juno panel |
| Overloading the reporting DB | No BI reads in V1, plus the 20-turn ceiling |

## 06 Verification · AI Testing & Measurement

**The check**
- Every Fact must cite a source ID (defect, case, email, recording + timestamp) that `get_source` returned **in this build**. An ID that was remembered, inferred or reconstructed fails.
- Every quote must match the transcript verbatim.
- **Critical needs two signals.** A risk is Critical only if it meets a Critical rule and at least two signals back it up, such as a support case and a defect. Then Juno raises the alert. If only one signal points to Critical, Juno rates it High, raises no alert and gives the reason, for example: `Based on one email. No defect or case confirms it yet.` A false Critical labels a team's work in public. Medium and Low follow the rubric unchanged.
- Every severity is re-derived from the rubric. The rule it meets (for example, "Critical: threatens a top-tier renewal") is stated next to it.
- A theme needs 3+ signals from 3+ accounts. Below that, it's an "emerging signal".

**Failure behaviour**
- If a risk can't be supported by a cited source, Juno drops it from the card and lists it under Data gaps as: `Not enough evidence to rate this risk: <what's missing>`.
- **It never swaps in a better-sounding citation to pass the gate.**
- If more than one risk fails, the card ships labeled `Partial` with the count of risks that failed.
- An unverified risk is always surfaced with its label, never quietly dropped.
- A write that fails the 05 guard is blocked, logged and shown to the PM.

## Eval plan

_Stub. Module 6 fills this in: golden set, pass thresholds, and regression cadence for the verification gate above._

Starting golden cases from the context docs:
- **Pearson Co** → Critical (top-tier renewal threat). Alert raised on the 403 defect.
- **CSV export crashes over 50MB** → High (repeat issue across accounts), tied to Initech's $120K expansion.
- **Globex** (thin notes, no blocker) → "Not enough evidence", no invented risk.
- **The interview's noise** (barking dog, nav bar colour, dark mode) → not a risk.

## Out of scope

Any capability not in the verb list above, and any action tiered `blocked`. Both are decisions on the record, not omissions. V1 also leaves out usage/BI signals, spec drafting (PRD, epics, stories) and the Product Insights dashboard (a "coming soon" placeholder in the prototype).
