"""Juno's read-only evidence engine.

Builds the cited Facts behind Workflow 1 (Product Insights) and Workflow 3
(Risk) exactly as 01-prompting/skill-file.md defines them: scope settings and
defaults, comparison period, signal counting, theme threshold, severity
rubric, Changes Since Previous Period, data gaps and sources.

It returns Facts only. Inferences, Recommendations, the TL;DR and Decisions for
the PM are written by Claude following the skill file, from these Facts.
Nothing here writes to any system.
"""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta

from . import data as D

LABEL = "Prepared by Juno"
SEVERITY_ORDER = ["Critical", "High", "Medium", "Low"]
TREND_FACTOR = {"↑": 1.5, "→": 1.0, "↓": 0.5}
MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july", "august",
     "september", "october", "november", "december"], 1)}
DATA_START = D.window_bounds(D.N_WINDOWS - 1)[0]


class NeedsClarification(Exception):
    def __init__(self, question: str, options: list[str]):
        super().__init__(question)
        self.question, self.options = question, options


class Stop(Exception):
    def __init__(self, reason: str, offer: str):
        super().__init__(reason)
        self.reason, self.offer = reason, offer


# ------------------------------------------------------------------ formatting

def fmt_range(s: date, e: date) -> str:
    if s.year == e.year and s.month == e.month:
        return f"{s:%b} {s.day}–{e.day}, {e.year}"
    if s.year == e.year:
        return f"{s:%b} {s.day}–{e:%b} {e.day}, {e.year}"
    return f"{s:%b} {s.day}, {s.year}–{e:%b} {e.day}, {e.year}"


def fmt_day(d: date) -> str:
    return f"{d:%b} {d.day}"


def money(v: float) -> str:
    return f"${v / 1e6:.1f}M" if v >= 1e6 else f"${round(v / 1e3)}K"


def pct(v: float) -> str:
    return f"{v * 100:.0f}%"


def fact(text: str, sources: list[str], **extra) -> dict:
    return {"label": "Fact", "text": text, "sources": sources, **extra}


# ------------------------------------------------------------------ scope

def parse_time_range(text: str | None, kind: str) -> dict:
    default_days = 7 if kind == "risk" else 30
    calendar = False
    if not text:
        start, end, defaulted = D.AS_OF - timedelta(days=default_days - 1), D.AS_OF, True
    else:
        defaulted = False
        t = text.strip().lower().replace("_", " ")
        m = re.fullmatch(r"(?:last|past) (\d+) days?", t)
        r = re.fullmatch(r"(\d{4}-\d{2}-\d{2})\s*(?:to|\.\.|–|-{1,2})\s*(\d{4}-\d{2}-\d{2})", t)
        since = re.fullmatch(r"since (\d{4}-\d{2}-\d{2})", t)
        if m:
            start, end = D.AS_OF - timedelta(days=int(m.group(1)) - 1), D.AS_OF
        elif t in ("this week", "last week", "last 7 days"):
            start, end = D.AS_OF - timedelta(days=6), D.AS_OF
        elif t in ("since launch", "since scheduled reports launch"):
            start, end = D.LAUNCHES["Scheduled Reports"], D.AS_OF
        elif t in ("q4", "this quarter", "q4 2026"):
            start, end = date(2026, 10, 1), D.AS_OF
        elif r:
            start, end = date.fromisoformat(r.group(1)), date.fromisoformat(r.group(2))
        elif since:
            start, end = date.fromisoformat(since.group(1)), D.AS_OF
        elif t.split()[0] in MONTHS:
            month = MONTHS[t.split()[0]]
            start = date(2026, month, 1)
            end = (date(2026 + month // 12, month % 12 + 1, 1) - timedelta(days=1))
            calendar = True
        else:
            raise NeedsClarification(
                f"I couldn't read the time range '{text}'. Which period do you mean?",
                ["last 7 days", "last 30 days", "since launch", "November", "YYYY-MM-DD to YYYY-MM-DD"])
    notes = []
    if end > D.AS_OF:
        notes.append(f"Data runs through {fmt_day(D.AS_OF)}, so the range ends there.")
        end = D.AS_OF
    if start < DATA_START:
        raise Stop(f"The BI tool has data from {fmt_day(DATA_START)}, {DATA_START.year} only, so it covers too "
                   f"little of the requested range.", f"Build it for {fmt_range(DATA_START, end)} instead.")
    return {"start": start, "end": end, "label": fmt_range(start, end), "default": defaulted,
            "calendar": calendar, "notes": notes}


def comparison(tr: dict, compare_to: str | None) -> dict | None:
    s, e = tr["start"], tr["end"]
    if compare_to:
        r = re.fullmatch(r"(\d{4}-\d{2}-\d{2})\s*(?:to|\.\.)\s*(\d{4}-\d{2}-\d{2})", compare_to.strip())
        if not r:
            raise NeedsClarification("Which comparison period should I use?", ["YYYY-MM-DD to YYYY-MM-DD"])
        cs, ce = date.fromisoformat(r.group(1)), date.fromisoformat(r.group(2))
        why = "the PM named this comparison"
    elif tr["calendar"]:
        ce = s - timedelta(days=1)
        cs = ce.replace(day=1)
        why = "the PM asked for a calendar month, so Juno compared with the previous calendar month"
    else:
        ce = s - timedelta(days=1)
        cs = ce - (e - s)
        why = "same length, directly before (default)"
    if cs < DATA_START:
        return None
    return {"start": cs, "end": ce, "label": fmt_range(cs, ce), "why": why}


def resolve_products(products: list[str] | None, allowed: list[str]) -> tuple[list[str], bool]:
    if not products:
        return list(allowed), True
    out = []
    for p in products:
        hits = [x for x in allowed if p.lower() in x.lower()]
        if p.lower() in ("sso", "okta") and "Platform" in allowed:
            hits = ["Platform"]
        if p.lower() in ("reporting module", "new reporting module", "reports", "reporting"):
            hits = ["Scheduled Reports"]
        if not hits:
            raise NeedsClarification(f"I don't know a product called '{p}'. Which one do you mean?", allowed)
        if len(hits) > 1:
            raise NeedsClarification(f"'{p}' matches more than one product. Which one?", hits)
        out.append(hits[0])
    return out, False


def resolve_accounts(accounts: list[str] | None) -> tuple[set[str], str, bool]:
    if not accounts:
        return {a.id for a in D.ACCOUNTS}, "All", True
    chosen: set[str] = set()
    labels = []
    for raw in accounts:
        t = raw.strip().lower()
        t_clean = re.sub(r"\s*(accounts?|customers?|tier)$", "", t)
        tier = next((x for x in D.TIERS if x.lower() == t_clean or (t_clean == "top-tier" and x == "Enterprise")), None)
        region = next((x for x in D.REGIONS if x.lower() == t_clean), None)
        if tier:
            chosen |= {a.id for a in D.ACCOUNTS if a.tier == tier}
            labels.append(f"{tier} tier")
        elif region:
            chosen |= {a.id for a in D.ACCOUNTS if a.region == region}
            labels.append(f"{region} region")
        elif t_clean in ("q1 renewals", "q1 2027 renewals"):
            chosen |= {a.id for a in D.ACCOUNTS if date(2027, 1, 1) <= a.renewal <= date(2027, 3, 31)}
            labels.append("Q1 2027 renewals")
        elif t in (a.id.lower() for a in D.ACCOUNTS):
            a = D.ACC_BY_ID[raw.strip().upper()]
            chosen.add(a.id)
            labels.append(a.name)
        else:
            hits = [a for a in D.ACCOUNTS if t in a.name.lower()]
            exact = [a for a in hits if a.name.lower() == t]
            if exact:
                hits = exact
            if not hits:
                raise NeedsClarification(f"I can't find an account matching '{raw}'.",
                                         ["an account name", "a tier: Enterprise, Growth, Starter",
                                          "a region: NA, EMEA, APAC", "Q1 renewals"])
            if len(hits) > 1:
                raise NeedsClarification(f"'{raw}' matches more than one account. Which one do you mean?",
                                         [f"{a.name} ({a.tier}, {a.region})" for a in hits[:6]])
            chosen.add(hits[0].id)
            labels.append(hits[0].name)
    return chosen, ", ".join(labels), False


def scope_block(tr, comp, products, prod_default, acc_label, acc_default, n_accounts):
    return {
        "time_range": tr["label"] + (" (default)" if tr["default"] else ""),
        "compared_with": (f"{comp['label']} ({comp['why']})" if comp else
                          "No comparison: there is no data for an equal period before this range."),
        "products": ("All (default): " if prod_default else "") + ", ".join(products),
        "accounts": acc_label + (" (default)" if acc_default else ""),
        "accounts_in_scope": n_accounts,
        "notes": tr["notes"],
    }


def sources_block(names: list[str]) -> list[dict]:
    return [{"source": n, "refreshed": D.SOURCE_FRESHNESS[n].isoformat()} for n in names]


def freshness_gaps(names: list[str], end: date, start: date) -> list[str]:
    gaps = []
    for n in names:
        f = D.SOURCE_FRESHNESS[n]
        if n == "CRM snapshot":
            gaps.append(f"ARR figures come from the CRM snapshot dated {fmt_day(f)}.")
        elif f < end:
            missed = (end - max(f, start - timedelta(days=1))).days
            gaps.append(f"{n}: last refreshed {fmt_day(f)}, so it misses {missed} day(s) of the range "
                        f"({fmt_range(f + timedelta(days=1), end)}).")
    return gaps


def rubric_gaps() -> list[str]:
    open_terms = [k for k, v in D.RUBRIC_TERMS.items() if not v["confirmed"]]
    if not open_terms:
        return []
    shown = "; ".join(f"{k.replace('_', ' ')} = {D.RUBRIC_TERMS[k]['value']}" for k in open_terms)
    return [f"Rubric terms are still [PM TO CONFIRM] in the skill file. This prototype applied: {shown}."]


# ------------------------------------------------------------------ BI metrics

def active_accounts(feature: str, s: date, e: date, scope: set[str]) -> set[str]:
    return {a for (f, a), days in D.ACTIVITY.days.items()
            if f == feature and a in scope and any(s <= d <= e for d in days)}


def full_windows(s: date, e: date) -> list[int]:
    return [k for k in range(D.N_WINDOWS) if s <= D.window_bounds(k)[0] and D.window_bounds(k)[1] <= e]


def wau(feature: str, k: int, scope: set[str]) -> int:
    return sum(u for (f, kk, a), u in D.ACTIVITY.users.items() if f == feature and kk == k and a in scope)


def weekly_active(feature: str, k: int, scope: set[str]) -> set[str]:
    return D.ACTIVITY.weekly[(feature, k)] & scope


def hours_saved(s: date, e: date, scope: set[str]) -> tuple[float | None, int]:
    ks = full_windows(s, e)
    accs = active_accounts("Scheduled Reports", s, e, scope)
    if not ks or not accs:
        return None, 0
    total = sum(h for (k, a), h in D.ACTIVITY.hours.items() if k in ks and a in accs)
    months = len(ks) * 7 / 30
    return round(total / len(accs) / months, 1), len(accs)


def funnel(feature: str, s: date, e: date, scope: set[str]) -> dict:
    rows = [x for x in D.SETUPS if x["feature"] == feature and s <= x["started"] <= e and x["account"] in scope]
    done = [x for x in rows if x["completed"] and x["completed"] <= e]
    return {"started": len(rows), "completed": len(done)}


def stalled_setups(feature: str, as_of: date, scope: set[str]) -> list[dict]:
    return [x for x in D.SETUPS if x["feature"] == feature and x["account"] in scope and x["status"] == "in_progress"
            and x["started"] <= as_of - timedelta(days=14)]


def bi(path: str, **filt) -> str:
    bits = "; ".join(f"{k}={v}" for k, v in filt.items() if v)
    return f"BI › {path}" + (f" [{bits}]" if bits else "")


# ------------------------------------------------------------------ qualitative signals

def signals(s: date, e: date, products: list[str], scope: set[str]) -> list[dict]:
    """Every distinct feedback item, call quote, email or note in range (skill: signal definition)."""
    out = []
    for f in D.FEEDBACK:
        if s <= f["date"] <= e and f["product"] in products and f["account"] in scope:
            out.append({**f, "cite": f["id"], "verbatim": True})
    for z in D.ZOOM:
        if not z.get("indexed", True) or not (s <= z["date"] <= e) or z["account"] not in scope:
            continue
        for q in z["quotes"]:
            if q["product"] in products:
                out.append({"id": f"{z['id']}@{q['ts']}", "source": z["source"], "kind": "call", "date": z["date"],
                            "account": z["account"], "product": q["product"], "theme": q["theme"],
                            "sentiment": q["sentiment"], "text": q["text"], "issue": q.get("issue"),
                            "cite": f"Zoom: {z['title']}, {fmt_day(z['date'])}, {q['ts']}", "verbatim": True})
    for m in D.INBOX:
        if s <= m["date"] <= e and m["product"] in products and m["account"] in scope:
            out.append({**m, "text": m["summary"], "verbatim": False,
                        "cite": f"PM inbox: {m['sender_role']}, {fmt_day(m['date'])}"})
    return out


def themes(sigs: list[dict]) -> dict[str, list[dict]]:
    by: dict[str, list[dict]] = {}
    for x in sigs:
        by.setdefault(x["theme"], []).append(x)
    return by


def theme_row(name: str, items: list[dict]) -> dict:
    accounts = {x["account"] for x in items}
    sentiments = {x["sentiment"] for x in items}
    sentiment = sentiments.pop() if len(sentiments) == 1 else "Mixed"
    quote = next((x for x in items if x["kind"] == "call"), None) or next(x for x in items if x["verbatim"])
    return {
        "theme": name, "products": sorted({x["product"] for x in items}), "signals": len(items),
        "accounts": len(accounts), "sentiment": sentiment.capitalize(),
        "representative_quote": {"text": quote["text"], "verbatim": True, "cite": quote["cite"],
                                 "account": D.ACC_BY_ID[quote["account"]].name},
        "sources": [x["cite"] for x in sorted(items, key=lambda x: x["date"])],
        "meets_insight_threshold": len(items) >= 3 and len(accounts) >= 3,
    }


# ------------------------------------------------------------------ Workflow 1: Insights

def build_insights(time_range=None, products=None, accounts=None, compare_to=None) -> dict:
    tr = parse_time_range(time_range, "insights")
    comp = comparison(tr, compare_to)
    prods, prod_default = resolve_products(products, D.ADOPTION_PRODUCTS)
    scope, acc_label, acc_default = resolve_accounts(accounts)
    s, e = tr["start"], tr["end"]
    filt = {"accounts": None if acc_default else acc_label, "range": tr["label"]}

    scorecard = []
    for p in prods:
        cur = active_accounts(p, s, e, scope)
        prev = active_accounts(p, comp["start"], comp["end"], scope) if comp else set()
        ks = full_windows(s, e)
        users = round(sum(wau(p, k, scope) for k in ks) / len(ks)) if ks else None
        target = D.TARGETS.get(p) if acc_default and (e - s).days in (27, 28, 29, 30) else None
        status = None
        if target:
            status = "On track" if len(cur) >= target else ("At risk" if len(cur) >= 0.9 * target else "Off track")
        delta = (len(cur) - len(prev)) / len(prev) if prev else None
        scorecard.append(fact(
            f"{p}: {len(cur)} active accounts ({pct(len(cur) / len(scope))} of {len(scope)} in scope)"
            + (f", {'+' if delta >= 0 else ''}{delta * 100:.0f}% vs {comp['label']} ({len(prev)})" if delta is not None else "")
            + (f". Target {target}: {status}." if target else "."),
            [bi("Adoption › Feature Summary", feature=p, **filt)],
            product=p, active_accounts=len(cur), comparison_accounts=len(prev) if comp else None,
            change=None if delta is None else round(delta, 3), penetration=round(len(cur) / len(scope), 3),
            avg_weekly_active_users=users, target=target, status=status, sample_size=len(scope)))

    value = []
    if "Scheduled Reports" in prods:
        h, n = hours_saved(s, e, scope)
        hp, np_ = hours_saved(comp["start"], comp["end"], scope) if comp else (None, 0)
        if h is not None:
            value.append(fact(
                f"Scheduled Reports saves {h} hrs per active account per month"
                + (f" (vs {hp} hrs in {comp['label']})" if hp is not None else "") + f", measured across {n} accounts.",
                [bi("Value › Time Saved", feature="Scheduled Reports", **filt)],
                metric="Hours saved per account per month", value=h, baseline=hp, sample_size=n))
    funnels = []
    for p in prods:
        if p in D.FUNNEL_INSTRUMENTED and D.FUNNEL_INSTRUMENTED[p] <= e:
            f = funnel(p, max(s, D.FUNNEL_INSTRUMENTED[p]), e, scope)
            if f["started"]:
                funnels.append(fact(
                    f"{p} setup: {f['started']} accounts started, {f['completed']} finished "
                    f"({pct(f['completed'] / f['started'])}).",
                    [bi(f"{p} › Setup Funnel", **filt)], product=p, **f,
                    instrumented=D.FUNNEL_INSTRUMENTED[p].isoformat()))

    sigs = signals(s, e, prods, scope)
    rows = [theme_row(n, items) for n, items in themes(sigs).items()]
    rows.sort(key=lambda r: (-r["signals"], r["theme"]))
    voc = [r for r in rows if r["meets_insight_threshold"]]
    emerging = [r for r in rows if not r["meets_insight_threshold"]]

    conflicts = []
    for r in voc:
        if r["sentiment"] == "Negative" and "Scheduled Reports" in r["products"] and value and \
                value[0]["baseline"] is not None and value[0]["value"] > value[0]["baseline"]:
            conflicts.append(f"Hours saved by Scheduled Reports is rising ({value[0]['baseline']} → {value[0]['value']} hrs) "
                             f"while '{r['theme']}' feedback is negative ({r['signals']} signals, {r['accounts']} accounts). "
                             "Show both.")

    src_names = ["BI tool", "Feedback portal", "Zoom recordings portal", "PM inbox"]
    gaps = freshness_gaps(src_names, e, s)
    for p in prods:
        inst = D.FUNNEL_INSTRUMENTED.get(p)
        if inst and (e - inst).days < 60 and p in [f["product"] for f in funnels]:
            gaps.append(f"{p} setup funnel: instrumented {fmt_day(inst)}, so there is no trend yet.")
    if "Data Connectors" in prods:
        gaps.append("Data Connectors: no business-value metric is instrumented, so value delivered can't be reported.")
    if not acc_default:
        gaps.append("Targets are set for all accounts, so status vs target is shown only for the all-accounts scope.")

    return {
        "workflow": "Product Insights Dashboard (Template 1)", "label": LABEL,
        "built": datetime.now().strftime("%b %d, %Y, %H:%M"),
        "scope": scope_block(tr, comp, prods, prod_default, acc_label, acc_default, len(scope)),
        "sources": sources_block(src_names),
        "adoption_and_usage_scorecard": scorecard,
        "business_value_delivered": value,
        "setup_funnels": funnels,
        "voice_of_customer": voc,
        "emerging_signals": emerging,
        "conflicts": conflicts,
        "data_gaps": gaps,
        "sources_appendix": sorted({c for x in scorecard + value + funnels for c in x["sources"]}
                                   | {c for r in rows for c in r["sources"]}),
        "for_claude": ("Write the dashboard in Template 1 order. Use these Facts and citations as given. Add the TL;DR "
                       "(max 3 bullets), 3–5 Key Insights (Fact / Inference / So what / Confidence), Roadmap "
                       "Implications labeled 'Recommendation (PM decision)', and Decisions for the PM. Do not add numbers "
                       "that are not here; call find_evidence or explore_metric for more."),
    }


# ------------------------------------------------------------------ Workflow 3: Risk

def _period_signals(issue: str, s: date, e: date, scope: set[str]) -> list[dict]:
    out = [c for c in D.CASES if c["issue"] == issue and s <= c["date"] <= e and c["account"] in scope]
    out += [m for m in D.INBOX if m.get("issue") == issue and s <= m["date"] <= e and m["account"] in scope]
    for z in D.ZOOM:
        if z.get("indexed", True) and s <= z["date"] <= e and z["account"] in scope:
            out += [{"id": f"{z['id']}@{q['ts']}", "account": z["account"], "kind": "call", "date": z["date"],
                     "cite": f"Zoom: {z['title']}, {fmt_day(z['date'])}, {q['ts']}"}
                    for q in z["quotes"] if q.get("issue") == issue]
    return out


def _cite(x: dict) -> str:
    if x.get("cite"):
        return x["cite"]
    if x["kind"] in ("email", "meeting_note"):
        return f"Email: {x['sender_role']}, {fmt_day(x['date'])}"
    return x["id"]


def score(item: dict, accounts: set[str], trend: str, drop: dict | None) -> tuple[str, list[str]]:
    """Severity rubric (skill file, Constraints > Risk severity rubric). Any one rule is enough."""
    terms = {k: v["value"] for k, v in D.RUBRIC_TERMS.items()}
    accs = [D.ACC_BY_ID[a] for a in accounts]
    rules: list[tuple[str, str]] = []
    core = item.get("blocks_core_workflow")
    if core:
        renewing = [a for a in accs if date(2027, 1, 1) <= a.renewal <= date(2027, 3, 31)]
        if renewing:
            rules.append(("Critical", f"threatens a renewal ({len(renewing)} affected accounts renew in Q1)"))
        if any(a.tier == "Enterprise" for a in accs):
            rules.append(("Critical", "threatens a top-tier account"))
        if len(accs) >= 2:
            rules.append(("Critical", f"blocks a core workflow ({core}) for multiple accounts"))
    if item.get("data_loss_or_security"):
        rules.append(("Critical", "data loss / security issue"))
    if item.get("blocks_adoption") and item.get("product") in terms["key_features"]:
        rules.append(("High", f"blocks adoption of a key feature ({item['product']})"))
    if len(accs) >= 3:
        rules.append(("High", f"repeat issue across {len(accs)} accounts"))
    if drop:
        rules.append(("High", f"usage drop >20% week over week on a key feature ({drop['text']})"))
    if item.get("workaround"):
        rules.append(("Medium", "workaround exists but adds friction"))
    if len(accs) == 1 and accs[0].arr >= terms["high_arr"]:
        rules.append(("Medium", "single account, high ARR"))
    if trend == "↑" and item.get("from_cases"):
        rules.append(("Medium", "rising trend in cases"))
    if not rules:
        rules.append(("Low", "cosmetic" if item.get("cosmetic") else "isolated, no measurable usage impact"))
    sev = min((r[0] for r in rules), key=SEVERITY_ORDER.index)
    return sev, [r[1] for r in rules if r[0] == sev]


def _usage_drops(s: date, e: date, products: list[str], scope: set[str]) -> dict[str, dict]:
    drops = {}
    for p in products:
        if p not in D.RUBRIC_TERMS["key_features"]["value"] or p not in D.ADOPTION_PRODUCTS:
            continue
        for k in full_windows(s, e):
            if k + 1 >= D.N_WINDOWS:
                continue
            now, before = wau(p, k, scope), wau(p, k + 1, scope)
            if before and (before - now) / before > 0.20:
                ws, we = D.window_bounds(k)
                drops[p] = {"text": f"{p} weekly active users {before} → {now} "
                                    f"({(now - before) / before * 100:.0f}% WoW, week of {fmt_range(ws, we)})",
                            "cite": bi(f"{p} › WAU", range=fmt_range(ws, we))}
    return drops


def _candidates(s: date, e: date, products: list[str], scope: set[str]) -> list[dict]:
    """Every risk candidate open during [s, e], scored as of e."""
    drops = _usage_drops(s, e, products, scope)
    out = []
    for d in D.DEFECTS:
        if d["product"] not in products or d["opened"] > e or (d["fixed"] and d["fixed"] <= e):
            continue
        sig = _period_signals(d["issue"], s, e, scope)
        accounts = ({a for a in d["affected_accounts"] if a in scope} | {x["account"] for x in sig})
        if not accounts:
            continue
        opened_now = s <= d["opened"] <= e
        out.append({"key": d["issue"], "risk": d["title"], "product": d["product"],
                    "type": "Defect" + (" + Case" if any(x["kind"] == "case" for x in sig) else "")
                            + (" + Adoption" if d["product"] in drops else ""),
                    "item": d, "accounts": accounts, "signals": len(sig) + (1 if opened_now else 0),
                    "evidence": [d["id"]] + [_cite(x) for x in sorted(sig, key=lambda x: x["id"])]
                                + ([drops[d["product"]]["cite"]] if d["product"] in drops else []),
                    "drop": drops.pop(d["product"], None), "reproduced": d["reproduced"],
                    "source_types": {"defect"} | {x["kind"] for x in sig}})
    for issue, meta in D.CASE_ONLY_ISSUES.items():
        if meta["product"] not in products:
            continue
        sig = _period_signals(issue, s, e, scope)
        if not sig:
            continue
        out.append({"key": issue, "risk": meta["title"], "product": meta["product"], "type": "Case",
                    "item": {**meta, "from_cases": True}, "accounts": {x["account"] for x in sig},
                    "signals": len([x for x in sig if x["kind"] == "case"]),
                    "evidence": [_cite(x) for x in sorted(sig, key=lambda x: x["id"])],
                    "drop": None, "reproduced": False, "source_types": {x["kind"] for x in sig}})
    if "Scheduled Reports" in products:
        st = stalled_setups("Scheduled Reports", e, scope)
        if st:
            sig = _period_signals("sr-setup-stall", s, e, scope)
            fb = [f for f in signals(s, e, ["Scheduled Reports"], scope) if f["theme"] == D.SR_SETUP]
            out.append({"key": "sr-setup-stall", "risk": f"{len(st)} accounts stalled in Scheduled Reports setup "
                                                         "(14+ days, step: Map data sources)",
                        "product": "Scheduled Reports", "type": "Adoption + Case",
                        "item": {"product": "Scheduled Reports", "blocks_adoption": True, "workaround": True},
                        "accounts": {x["account"] for x in st}, "signals": len(st),
                        "evidence": [bi("Scheduled Reports › Setup Funnel", status="in progress 14+ days")]
                                    + [_cite(x) for x in sig] + sorted({x["cite"] for x in fb}),
                        "drop": None, "reproduced": False,
                        "source_types": {"bi"} | {x["kind"] for x in sig} | {x["kind"] for x in fb},
                        "stalled": [{"account": D.ACC_BY_ID[x["account"]].name, "started": x["started"].isoformat(),
                                     "days_in_setup": (e - x["started"]).days} for x in st]})
    for p, dr in drops.items():  # usage drop with no linked defect
        out.append({"key": f"drop-{p}", "risk": dr["text"], "product": p, "type": "Adoption", "item": {"product": p},
                    "accounts": weekly_active(p, 1, scope), "signals": 1, "evidence": [dr["cite"]], "drop": dr,
                    "reproduced": False, "source_types": {"bi"}})
    return out


def _confidence(c: dict) -> tuple[str, str]:
    if c["reproduced"] and len(c["accounts"]) >= 1:
        return "High", "Defect is reproduced" + (f" and {len(c['accounts'])} accounts are affected." if len(c["accounts"]) > 1 else ".")
    if len(c["source_types"]) >= 2:
        return "High", "Separate sources (" + ", ".join(sorted(c["source_types"])) + ") point the same way."
    if c["signals"] >= 3:
        return "Medium", "Several signals, one source type, root cause not confirmed."
    return "Low", "Few signals from one source."


def _score_period(s, e, products, scope, prev_counts=None) -> dict[str, dict]:
    res = {}
    for c in _candidates(s, e, products, scope):
        before = (prev_counts or {}).get(c["key"], 0)
        trend = "↑" if c["signals"] > before else ("↓" if c["signals"] < before else "→")
        sev, why = score({**c["item"], "product": c["product"]}, c["accounts"], trend, c["drop"])
        res[c["key"]] = {**c, "trend": trend, "severity": sev, "why": why, "prev_signals": before}
    return res


def build_risk(time_range=None, products=None, accounts=None, compare_to=None) -> dict:
    tr = parse_time_range(time_range, "risk")
    comp = comparison(tr, compare_to)
    prods, prod_default = resolve_products(products, D.PRODUCTS)
    scope, acc_label, acc_default = resolve_accounts(accounts)
    s, e = tr["start"], tr["end"]

    prev = {}
    if comp:
        length = comp["end"] - comp["start"]
        pp_e = comp["start"] - timedelta(days=1)
        pp = _score_period(pp_e - length, pp_e, prods, scope)
        prev = _score_period(comp["start"], comp["end"], prods, scope, {k: v["signals"] for k, v in pp.items()})
    cur = _score_period(s, e, prods, scope, {k: v["signals"] for k, v in prev.items()})

    ranked = sorted(cur.values(), key=lambda c: (SEVERITY_ORDER.index(c["severity"]),
                                                 -sum(D.ACC_BY_ID[a].arr for a in c["accounts"]) * TREND_FACTOR[c["trend"]]))
    register = []
    for i, c in enumerate(ranked, 1):
        arr = sum(D.ACC_BY_ID[a].arr for a in c["accounts"])
        renew = [a for a in c["accounts"] if date(2027, 1, 1) <= D.ACC_BY_ID[a].renewal <= date(2027, 3, 31)]
        conf, conf_why = _confidence(c)
        item = c["item"] if c["item"].get("id") else None
        labels = []
        if item:
            labels += [f"{item['id']} (since {fmt_day(l['added'])})" for l in item.get("labels", []) if l["added_by"] == "Juno"]
            for ep in D.EPICS:
                if ep["id"] == item.get("epic"):
                    labels += [f"{ep['id']} {ep['title']} (since {fmt_day(l['added'])})"
                               for l in ep["labels"] if l["added_by"] == "Juno"]
        if c["severity"] == "Critical":
            alert = ("Juno: critical risk label + comment on " + ", ".join(labels)) if labels else \
                ("Alert shown in Juno only: no item in the product development tool is linked to this risk."
                 if not item else "Alert pending on " + item["id"])
        else:
            alert = ("Label should be removed: risk is below Critical." if labels else None)
        register.append({
            "id": f"R-{i:02d}", "risk": c["risk"], "product": c["product"], "type": c["type"],
            "severity": c["severity"], "severity_rule": c["why"],
            "accounts": len(c["accounts"]), "arr": arr, "accounts_arr": f"{len(c['accounts'])} / {money(arr)}"
                                                                         + (f" ({len(renew)} renew Q1)" if renew else ""),
            "account_names": sorted(D.ACC_BY_ID[a].name for a in c["accounts"]),
            "trend": c["trend"] + (f" ({c['prev_signals']} → {c['signals']} signals)" if c["trend"] != "→" else ""),
            "evidence": c["evidence"], "confidence": conf, "confidence_reason": conf_why,
            "item_state": ({"id": item["id"], "status": item["status"], "priority": item["priority"],
                            "assignee": item["assignee"], "epic": item.get("epic")} if item else None),
            "alert": alert, **({"stalled_accounts": c["stalled"]} if "stalled" in c else {}),
            "fact": fact(f"{c['risk']}: {len(c['accounts'])} accounts / {money(arr)} ARR.",
                         c["evidence"] + ["CRM snapshot (ARR)"]),
        })

    changes = {"New": [], "Escalated": [], "Downgraded": [], "Resolved": []}
    for r, c in zip(register, ranked):
        p = prev.get(c["key"])
        if not p:
            changes["New"].append(f"{r['id']} {r['risk']}")
        elif SEVERITY_ORDER.index(c["severity"]) < SEVERITY_ORDER.index(p["severity"]):
            changes["Escalated"].append(f"{r['id']} {r['risk']}: {p['severity']} → {c['severity']}")
        elif SEVERITY_ORDER.index(c["severity"]) > SEVERITY_ORDER.index(p["severity"]):
            changes["Downgraded"].append(f"{r['id']} {r['risk']}: {p['severity']} → {c['severity']}")
    for k, p in prev.items():
        if k not in cur:
            fixed = next((d for d in D.DEFECTS if d["issue"] == k and d["fixed"]), None)
            changes["Resolved"].append(f"{p['risk']} ({p['severity']} in {comp['label']})"
                                       + (f", fixed in {fixed['id']} (released {fmt_day(fixed['fixed'])})" if fixed else ""))

    watch = []
    perf = [D.PERFORMANCE_P95[k] for k in (3, 2, 1, 0)]
    if all(b > a for a, b in zip(perf, perf[1:])) and "Dashboard Builder" in prods:
        watch.append(fact(f"Dashboard load time: p95 rose from {perf[0]}s to {perf[-1]}s over 3 weeks. No customer cases yet.",
                          [bi("Performance", metric="p95 load time")]))
    cur_fb = [f for f in signals(s, e, prods, scope) if f["sentiment"] == "negative" and f["kind"] == "feedback"]
    prev_fb = signals(comp["start"], comp["end"], prods, scope) if comp else []
    for name, items in themes(cur_fb).items():
        accs = {x["account"] for x in items}
        before = len([x for x in prev_fb if x["theme"] == name])
        if (len(items) < 3 or len(accs) < 3) and len(items) > before and name != D.SR_SETUP:
            watch.append(fact(f"Feedback portal: {len(items)} new item(s) on {name} ({', '.join(x['id'] for x in items)}). "
                              "Below the 3-signal threshold.", [x["id"] for x in items]))

    src_names = ["Product development tool", "Case tasks", "PM inbox", "Zoom recordings portal", "BI tool", "CRM snapshot"]
    gaps = freshness_gaps(src_names, e, s) + rubric_gaps()
    return {
        "workflow": "Risk Dashboard (Template 3)", "label": LABEL,
        "built": datetime.now().strftime("%b %d, %Y, %H:%M"),
        "scope": scope_block(tr, comp, prods, prod_default, acc_label, acc_default, len(scope)),
        "sources": sources_block(src_names),
        "risk_register": register,
        "changes_since_previous_period": changes if comp else None,
        "watchlist": watch,
        "data_gaps": gaps,
        "sources_appendix": sorted({ev for r in register for ev in r["evidence"]} | {c for w in watch for c in w["sources"]}),
        "for_claude": ("Write the dashboard in Template 3 order. Keep severity, accounts/ARR, trend, evidence and "
                       "confidence exactly as given. Write the TL;DR (top 3 risks), a suggested owner and a "
                       "'Recommended action (PM decision)' for each risk, and Decisions for the PM. Juno is read-only "
                       "here: it never changes status, priority or assignee."),
    }


# ------------------------------------------------------------------ custom views

METRICS = {
    "weekly_active_rate": "Share of in-scope accounts active in a 7-day window",
    "active_accounts": "Accounts active at least once in the range",
    "weekly_active_users": "Users active in a 7-day window",
    "hours_saved": "Scheduled Reports hours saved per active account per month",
    "nps": "NPS from in-app survey comments (feedback portal), promoters minus detractors",
    "setup_completion": "Setups finished / setups started in the range",
}
BREAKDOWNS = ["tier", "region", "account", "product"]


def _segments(scope: set[str], breakdown: str | None) -> list[tuple[str, set[str]]]:
    if breakdown in (None, "product"):
        return [("All in scope", scope)]
    if breakdown == "tier":
        return [(t, {a for a in scope if D.ACC_BY_ID[a].tier == t}) for t in D.TIERS]
    if breakdown == "region":
        return [(r, {a for a in scope if D.ACC_BY_ID[a].region == r}) for r in D.REGIONS]
    if breakdown == "account":
        return [(D.ACC_BY_ID[a].name, {a}) for a in sorted(scope, key=lambda x: -D.ACC_BY_ID[x].arr)]
    raise NeedsClarification(f"I can break down by {', '.join(BREAKDOWNS)}. Which one?", BREAKDOWNS)


def _value(metric: str, product: str, s: date, e: date, seg: set[str]) -> tuple[float | None, int, str]:
    if not seg:
        return None, 0, ""
    if metric == "weekly_active_rate":
        ks = full_windows(s, e)
        if not ks:
            return None, len(seg), ""
        return round(len(weekly_active(product, min(ks), seg)) / len(seg), 3), len(seg), \
            bi("Adoption › Weekly Active Accounts", feature=product, week=fmt_range(*D.window_bounds(min(ks))))
    if metric == "active_accounts":
        return len(active_accounts(product, s, e, seg)), len(seg), bi("Adoption › Feature Summary", feature=product)
    if metric == "weekly_active_users":
        ks = full_windows(s, e)
        return (wau(product, min(ks), seg) if ks else None), len(seg), bi(f"{product} › WAU")
    if metric == "hours_saved":
        v, n = hours_saved(s, e, seg)
        return v, n, bi("Value › Time Saved", feature="Scheduled Reports")
    if metric == "nps":
        rs = [f for f in D.FEEDBACK if f["kind"] == "nps_comment" and f["product"] == product
              and s <= f["date"] <= e and f["account"] in seg]
        if not rs:
            return None, 0, ""
        promo = sum(1 for r in rs if r["nps_score"] >= 9)
        detr = sum(1 for r in rs if r["nps_score"] <= 6)
        return round((promo - detr) / len(rs) * 100), len(rs), "Feedback portal › NPS comments: " + ", ".join(r["id"] for r in rs)
    if metric == "setup_completion":
        if product not in D.FUNNEL_INSTRUMENTED:
            return None, 0, ""
        f = funnel(product, max(s, D.FUNNEL_INSTRUMENTED[product]), e, seg)
        return (round(f["completed"] / f["started"], 3) if f["started"] else None), f["started"], bi(f"{product} › Setup Funnel")
    raise NeedsClarification(f"I don't have a metric called '{metric}'.", list(METRICS))


def explore_metric(metric: str, products=None, accounts=None, time_range=None, breakdown=None, interval=None,
                   compare_to=None) -> dict:
    tr = parse_time_range(time_range, "insights")
    comp = comparison(tr, compare_to) if not interval else None
    prods, prod_default = resolve_products(products, D.ADOPTION_PRODUCTS)
    if breakdown != "product" and len(prods) > 1 and metric not in ("hours_saved",):
        if prod_default:
            raise NeedsClarification("Which product should this view use? (or break down by product)", prods)
    scope, acc_label, acc_default = resolve_accounts(accounts)
    s, e = tr["start"], tr["end"]
    if metric == "hours_saved":
        prods = ["Scheduled Reports"]
    rows = []
    product_list = prods if breakdown == "product" else prods[:1]
    if interval == "week":
        ks = sorted(full_windows(s, e), reverse=True)
        for p in product_list:
            for name, seg in _segments(scope, breakdown):
                for k in ks:
                    ws, we = D.window_bounds(k)
                    v, n, src = _value(metric, p, ws, we, seg)
                    rows.append({"product": p, "segment": name, "week": fmt_range(ws, we), "week_end": we.isoformat(),
                                 "value": v, "sample_size": n, "source": src})
    elif interval:
        raise NeedsClarification("I can show this by week, or as one value for the range.", ["week", "none"])
    else:
        for p in product_list:
            for name, seg in _segments(scope, breakdown):
                v, n, src = _value(metric, p, s, e, seg)
                pv = _value(metric, p, comp["start"], comp["end"], seg)[0] if comp else None
                rows.append({"product": p, "segment": name, "value": v, "comparison_value": pv, "sample_size": n,
                             "source": src})
    rows = [r for r in rows if r["sample_size"]]
    gaps = freshness_gaps(["BI tool", "Feedback portal"], e, s)
    if metric == "nps":
        gaps.append("NPS here comes from in-app survey comments in the feedback portal; small samples, read with care.")
    if metric == "weekly_active_rate" and not interval:
        gaps.append("Weekly active rate is the latest full 7-day window in the range.")
    return {
        "view": "Custom view (Insights data, PM-defined scope)", "label": LABEL,
        "metric": metric, "metric_definition": METRICS.get(metric),
        "scope": scope_block(tr, comp, prods, prod_default, acc_label, acc_default, len(scope)),
        "breakdown": breakdown, "interval": interval, "rows": rows, "data_gaps": gaps,
        "for_claude": ("Each row is a Fact; keep its source next to it when you chart or quote it. State the time "
                       "window, comparison and sample size with every number. Label any reading of the chart as Inference."),
    }


def find_evidence(products=None, accounts=None, time_range=None, theme=None, kinds=None, sentiment=None,
                  limit: int = 20) -> dict:
    tr = parse_time_range(time_range, "insights")
    prods, prod_default = resolve_products(products, D.PRODUCTS)
    scope, acc_label, acc_default = resolve_accounts(accounts)
    items = signals(tr["start"], tr["end"], prods, scope)
    items += [{**c, "theme": c["issue"], "sentiment": "negative", "text": c["summary"], "verbatim": False,
               "cite": c["id"]} for c in D.CASES
              if tr["start"] <= c["date"] <= tr["end"] and c["product"] in prods and c["account"] in scope]
    if theme:
        words = [w for w in theme.lower().split() if len(w) > 2]
        items = [x for x in items if all(w in (x["theme"] + " " + x["text"]).lower() for w in words)]
    if kinds:
        items = [x for x in items if x["kind"] in kinds]
    if sentiment:
        items = [x for x in items if x["sentiment"] == sentiment.lower()]
    items.sort(key=lambda x: x["date"], reverse=True)
    out = [{"cite": x["cite"], "kind": x["kind"], "date": x["date"].isoformat(),
            "account": D.ACC_BY_ID[x["account"]].name, "tier": D.ACC_BY_ID[x["account"]].tier,
            "product": x["product"], "theme": x["theme"], "sentiment": x["sentiment"], "text": x["text"],
            "verbatim": x["verbatim"], **({"nps_score": x["nps_score"]} if x.get("nps_score") is not None else {})}
           for x in items[:limit]]
    accs = {x["account"] for x in out}
    return {"scope": scope_block(tr, None, prods, prod_default, acc_label, acc_default, len(scope)),
            "count": len(items), "shown": len(out), "distinct_accounts": len(accs), "items": out,
            "note": ("Quotes marked verbatim are exact. Others are summaries and must be labeled as paraphrase. "
                     "A theme needs 3+ signals from 3+ accounts to be called an insight.")}


def get_source(source_id: str) -> dict:
    sid = source_id.strip()
    pools = D.FEEDBACK + D.CASES + D.DEFECTS + D.EPICS + D.INBOX + [z for z in D.ZOOM if z.get("indexed", True)]
    for r in pools:
        if r["id"].lower() == sid.split("@")[0].lower():
            rec = {k: (v.isoformat() if isinstance(v, date) else v) for k, v in r.items()}
            if "account" in rec:
                a = D.ACC_BY_ID[rec["account"]]
                rec["account"] = {"id": a.id, "name": a.name, "tier": a.tier, "region": a.region}
            if "affected_accounts" in rec:
                rec["affected_accounts"] = [D.ACC_BY_ID[a].name for a in rec["affected_accounts"]]
            if "labels" in rec:
                rec["labels"] = [{**l, "added": l["added"].isoformat()} for l in r["labels"]]
            return rec
    if sid.upper() in D.ACC_BY_ID or sid in D.ACC_BY_NAME:
        a = D.ACC_BY_ID.get(sid.upper()) or D.ACC_BY_NAME[sid]
        return {"id": a.id, "name": a.name, "tier": a.tier, "region": a.region, "arr": a.arr,
                "renewal": a.renewal.isoformat(), "source": f"CRM snapshot ({D.SOURCE_FRESHNESS['CRM snapshot']})"}
    return {"error": f"No source with id '{source_id}'. Juno never invents a source."}


def describe_data() -> dict:
    return {
        "data_as_of": D.AS_OF.isoformat(), "bi_history_from": DATA_START.isoformat(),
        "sources": sources_block(list(D.SOURCE_FRESHNESS)),
        "products": D.PRODUCTS, "adoption_products": D.ADOPTION_PRODUCTS,
        "launches": {k: v.isoformat() for k, v in D.LAUNCHES.items()},
        "account_tiers": {t: n for t, n in D.TIER_COUNTS.items()}, "regions": D.REGIONS,
        "accounts_total": len(D.ACCOUNTS), "metrics": METRICS, "breakdowns": BREAKDOWNS,
        "defaults": {"insights_time_range": "last 30 days", "risk_time_range": "last 7 days",
                     "products": "All", "accounts": "All",
                     "comparison": "same-length period directly before the range"},
        "rubric_terms": {k: v for k, v in D.RUBRIC_TERMS.items()},
        "note": "All data is fictional.",
    }
