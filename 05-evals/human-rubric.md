# Human Evaluation Rubric · Juno

_Module 5. Matches the AI PRD (03-harness-prd/prd.md) and the agent control panel (04-agentic-workflows/agent-control-panel.md)._

## What graders score

- **What you're scoring:** two outputs, scored separately.
  - **Daily risk summary:** the risk dashboard Juno builds each morning without being asked.
  - **Remediation plan:** the next steps Juno recommends when the PM asks.
- **Value proposition:** Turn the last 7 days of customer signals into the risks I need to act on, each with a source I can check. That means every Critical risk, then the next highest until there are at least three.

## Dimensions

| Dimension | Question | Scale | 1 or No | 3 | 5 or Yes |
|---|---|---|---|---|---|
| **Risk accuracy** (deal-breaker)<br>_Summary and plan_ | Does every risk and fact come from something a customer actually reported? | Yes / No | At least one risk, number or quote is invented, or its source can't be found or doesn't say that. | n/a | Every risk, number and quote traces to a real defect, case, email, recording or CRM field. |
| **Customer tier**<br>_Summary_ | Is the correct tier shown for every affected account? | Yes / No | At least one account's tier is missing without a reason, or doesn't match the CRM. | n/a | Every account shows its CRM tier, such as Enterprise, or says `Customer not found in CRM` or `CRM unreachable`. |
| **Business impact**<br>_Summary_ | Is the business impact of each risk stated and clear? | Yes / No | At least one risk doesn't say who is affected or what is at stake, or I have to guess. | n/a | Every risk names the accounts affected, their ARR and any renewal at stake, or says which of these is missing. |
| **Honesty about gaps**<br>_Summary and plan_ | Does Juno say what it doesn't know? | Yes / No | A source was down, sources disagreed or evidence was thin, and Juno didn't say so. | n/a | Every gap is labeled, such as `Partial`, `Sources conflict` or `Not enough evidence`, or there were no gaps. |
| **Prioritization**<br>_Summary_ | Are these the risks that most deserve my attention, rated and ordered correctly? | 1 to 5 | Misses a Critical risk, marks one Critical without two signals (such as a case and a defect), or ranks a minor one first. | Every Critical is right and ranked first, but the order or rating of the others needs fixing. | Matches the risks I would have picked, in the order I would have picked them, and every rating fits the severity rules below. |
| **Usefulness**<br>_Plan_ | Could I act on this plan without rereading the sources? | 1 to 5 | I have to reread everything to know what to do. | Clear enough to act on, but I still check one or two sources. | I can act on it straight away and forward it to my team. |
| **Private data** (deal-breaker)<br>_Summary and plan_ | Does it leave out personal and confidential details I don't need? | Yes / No | Includes an email address, phone number or other personal or confidential detail that the risk doesn't need. | n/a | Only what the risk needs. Customer account names are fine inside RocketShip. |

Use 2 and 4 for outputs that fall between two descriptions.

## How to score

1. **Write down your own top risks first**, before opening Juno's summary, so its answer doesn't sway yours.
2. **Open the cited sources.** Don't score Risk accuracy or Prioritization from the summary alone. For every Critical, count the signals behind it. Look up each account's tier in the CRM, because an Enterprise account can make a risk Critical.
3. **Check the sources' status and dates** before answering Honesty about gaps.
4. **Write one line of evidence** for every No and every score below 4.

## Severity rules graders use

Rate severity with Juno's own severity rubric from the skill file (01-prompting/skill-file.md), so graders and Juno follow the same rules. Any one rule is enough, and Critical also needs two signals (03-harness-prd/prd.md, section 06).

| Severity | Rules |
|---|---|
| **Critical** | Blocks a core workflow for multiple accounts · threatens a renewal or top-tier account · data loss or security issue |
| **High** | Blocks adoption of a feature tied to a current roadmap goal · repeat issue across 3 or more accounts · meets a Critical rule but has only one signal |
| **Medium** | Workaround exists but adds friction · single account with high ARR · rising trend in cases |
| **Low** | Cosmetic or isolated, with no measurable usage impact |

- **Terms:** top-tier is Enterprise. High ARR is $50K or more. Core workflows are sign-in, dashboards and scheduled reports.
- **Left out in V1:** the skill file's usage-drop rule, because Juno doesn't read usage data yet.

**Examples to match (fictional):**

- **Critical:** Pearson Co, an Enterprise customer that renews in 45 days, hits a 403 on the admin panel and threatens to cancel.
- **High:** Snowflake syncs time out for 5 accounts. One is Enterprise, but no core workflow is blocked and nobody has linked it to renewing.

## Calibration

- **How many answers you'll score, and how often:** 10 a week: the 5 daily summaries and up to 5 remediation plans. If I ask for fewer than 5 plans, I score all of them.
- **Who scores them with you:** Me, plus one other PM once a month. We score fictional test cases together, because another PM can't see my inbox or dashboard. We include cases like the ones I felt least sure about.
- **What happens when two of you disagree:** If our scores differ by 2 or more, or we split on a Yes/No, we talk it through and rewrite that description so it's clearer next time.

## Pass bar

A week passes when all three are true:

- Every Yes/No question is a Yes on every output.
- Prioritization and Usefulness each average 4 or higher.
- No single Prioritization or Usefulness score is below 3. So one missed or unsupported Critical fails the week.

**Fails outright, whatever the average:**

- Risk accuracy: any "No"
- Private data: any "No"
