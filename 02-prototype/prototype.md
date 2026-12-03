# Prototype · Juno

> Module 2 · Prototype the Idea Worth Building. The working build that tests your idea, made with your build tool of choice.

## Prototype link

[Juno PM Day](https://claude.ai/artifact/WzCxxm9xxKPys1v5YabDoH) (a Claude artifact; it is private until it is shared from the page's Share menu). The source is in [`juno-in-devtool/`](juno-in-devtool/). Open `juno-in-devtool/prototype.html` in a browser to run it locally.

## What it demonstrates

**My day as a PM, with Juno inside the dev tool.** The PM opens "My work" in Helm, a generic Jira/Linear-style tool, in the morning. They see one AI-generated card that summarizes the top risks and their business impact as a group. The card does not list the individual defects. A second card is a placeholder for the next priority, a product insight.

- **Risks card:** 19 customers and $2.0M ARR are at risk, including 6 Q1 renewals worth $886K. The card shows a severity rollup (1 Critical, 2 High), labels each statement Fact, Inference or Recommendation, and cites its sources. A footer gives the scope, data gaps and confidence.
- **Juno panel:** "Plan remediation with Juno", or the Juno button with its red badge, opens the panel full window. The panel lists the 3 risks with their accounts, ARR, confidence and citations. It also has a chat for planning the fixes. The chat uses a live LLM when the artifact runtime allows it, and otherwise falls back to pre-written answers for the suggested questions.
- **Guardrails from the skill file:** Juno advises and the PM decides. Juno never changes status, priority or assignee, and it states its data gaps.
- **Data:** all of it is fictional. A small rules engine (`juno/engine.py` over `juno/data.py`) produces the risk register using the skill file's scope defaults, comparison period and severity rubric.

**Prototype-only choices** (not in the skill file):

- The morning push to My work.
- These rubric values: high ARR is $250K or more; top tier is Enterprise; core workflows are sign-in, dashboards and scheduled reports; key features are Forecasting, Scheduled Reports and Dashboard Builder.

**Build:** run `python3 export_demo_data.py && python3 build_prototype.py`. This regenerates `demo-data.json` and `prototype.html` from `prototype.template.html`.

## Debrief

- **What worked:** _____
- **What broke / felt like a toy:** _____
- **What I'd change next pass:** _____
