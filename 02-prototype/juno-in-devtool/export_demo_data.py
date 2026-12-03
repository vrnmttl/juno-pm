"""Run Juno's evidence engine for every view in the clickable mock and write demo-data.json."""
import json
import sys
from datetime import date
from pathlib import Path

from juno import engine as E

out = {
    "insights_default": E.build_insights(),
    "risk_default": E.build_risk(),
    "risk_platform": E.build_risk(products=["Platform"]),
    "risk_scheduled_reports": E.build_risk(products=["Scheduled Reports"]),
    "insights_scheduled_reports_since_launch": E.build_insights(time_range="since launch", products=["Scheduled Reports"]),
    "adoption_by_tier_since_launch": E.explore_metric("weekly_active_rate", ["Scheduled Reports"], time_range="since launch",
                                                      breakdown="tier", interval="week"),
    "adoption_all_since_launch": E.explore_metric("weekly_active_rate", ["Scheduled Reports"], time_range="since launch",
                                                  interval="week"),
    "time_saved_evidence": E.find_evidence(["Scheduled Reports"], time_range="since launch", theme="time saved"),
    "nps_by_tier": E.explore_metric("nps", ["Scheduled Reports"], time_range="since launch", breakdown="tier"),
    "clarify_acme": None,
}
try:
    E.build_risk(accounts=["Acme"])
except E.NeedsClarification as c:
    out["clarify_acme"] = {"question": c.question, "options": c.options}
# Extra detail for the "my day" dive pages
from collections import Counter
from datetime import timedelta
from juno import data as D
def acct(a_id):
    a = D.ACC_BY_ID[a_id]
    return {"name": a.name, "tier": a.tier, "region": a.region, "arr": a.arr, "renewal": a.renewal.isoformat()}
dive = {}
for r in out["risk_default"]["risk_register"][:3]:
    names = r["account_names"]
    days = [(D.AS_OF - timedelta(days=i)) for i in range(13, -1, -1)]
    issue = {"Okta SSO logins fail intermittently": "sso-login",
             "Forecasting charts render blank after release 26.11": "forecast-blank"}.get(r["risk"], "snowflake-timeout")
    cnt = Counter(c["date"] for c in D.CASES if c["issue"] == issue)
    dive[r["id"]] = {"issue": issue, "accounts": [acct(D.ACC_BY_NAME[n].id) for n in names],
                     "cases_by_day": [{"day": d.isoformat(), "n": cnt.get(d, 0)} for d in days]}
out["dive"] = dive
out["forecasting_wau"] = E.explore_metric("weekly_active_users", ["Forecasting"], time_range="last 56 days", interval="week")
ins = out["insights_default"]
exp = next(t for t in ins["voice_of_customer"] if t["theme"].startswith("Excel"))
sr = next(f for f in ins["adoption_and_usage_scorecard"] if f["product"] == "Scheduled Reports")
out["q1_slot"] = {"export_signals": exp["signals"], "export_accounts": exp["accounts"], "export_sources": exp["sources"],
                  "export_quote": exp["representative_quote"], "sr_active": sr["active_accounts"], "sr_target": sr["target"],
                  "sr_source": sr["sources"][0]}
out = {k: out[k] for k in ("risk_default", "dive", "forecasting_wau", "q1_slot")}
for k in out:
    if isinstance(out[k], dict):
        out[k].pop("built", None)

dest = Path(sys.argv[1] if len(sys.argv) > 1 else "demo-data.json")
dest.write_text(json.dumps(out, indent=1, default=lambda o: o.isoformat() if isinstance(o, date) else str(o), ensure_ascii=False))
print(f"wrote {dest} ({dest.stat().st_size // 1024} KB)")
