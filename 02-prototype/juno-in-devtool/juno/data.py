"""Fictional RocketShip dataset for the Juno-in-the-dev-tool prototype.

Everything here is made up. It is seeded so every run returns the same
numbers, and it is shaped so Juno can rebuild the skill file's Example 1
(Insights) and Example 3 (Risk) from raw records instead of hard-coding them.

Sources modelled (skill file, Role > "Where Juno operates"):
  BI tool ............ daily feature activity per account, setup funnels, performance
  CRM snapshot ....... account tier, region, ARR, renewal date (read via case tasks)
  Feedback portal .... feedback items, including in-app NPS comments
  Product dev tool ... defects and epics (also the defect tracker), Juno alert labels
  Case tasks ......... support / CS cases
  PM inbox ........... emails and meeting notes (sender role only, no contact details)
  Zoom portal ........ recordings with verbatim transcript quotes and timestamps
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import date, timedelta

AS_OF = date(2026, 11, 30)  # data runs through the end of this day

SOURCE_FRESHNESS = {
    "BI tool": date(2026, 12, 1),
    "Feedback portal": date(2026, 12, 1),
    "Product development tool": date(2026, 12, 1),
    "Case tasks": date(2026, 12, 1),
    "PM inbox": date(2026, 12, 1),
    "Zoom recordings portal": date(2026, 11, 28),
    "CRM snapshot": date(2026, 11, 15),
}

PRODUCTS = ["Dashboard Builder", "Scheduled Reports", "Forecasting", "Data Connectors", "Platform"]
ADOPTION_PRODUCTS = PRODUCTS[:4]  # Platform has no adoption metric
TIERS = ["Enterprise", "Growth", "Starter"]
REGIONS = ["NA", "EMEA", "APAC"]
TIER_COUNTS = {"Enterprise": 60, "Growth": 160, "Starter": 220}

# Scheduled Reports is "the new reporting module" in the exec scenario.
LAUNCHES = {"Scheduled Reports": date(2026, 7, 7)}

# Monthly-active-account targets (Example 1 scorecard).
TARGETS = {"Dashboard Builder": 230, "Scheduled Reports": 200, "Forecasting": 110, "Data Connectors": 300}

# Rubric terms are [PM TO CONFIRM] in the skill file. Varun confirmed these values for the prototype on 2026-12-03
# (renewal window is still a prototype assumption). The prototype needs values
# to run, so it uses these and reports them under Data gaps on every dashboard.
RUBRIC_TERMS = {
    "top_tier_account": {"value": "CRM tier = Enterprise", "confirmed": True},
    "high_arr": {"value": 250_000, "confirmed": True},  # Varun accepted $250K for the prototype (2026-12-03)
    "key_features": {"value": ["Forecasting", "Scheduled Reports", "Dashboard Builder"], "confirmed": True},
    "core_workflows": {"value": ["Sign-in", "Build and view dashboards", "Deliver scheduled reports"], "confirmed": True},
    "renewal_window": {"value": "renews next quarter (Jan 1 - Mar 31, 2027)", "confirmed": False},
}

# ---------------------------------------------------------------- accounts


@dataclass
class Account:
    id: str
    name: str
    tier: str
    region: str
    arr: int
    renewal: date
    owner_pm: str = "Varun"


NAMED = [
    # name, tier, region, arr, renewal
    ("Acme Logistics", "Enterprise", "NA", 420_000, date(2027, 6, 30)),
    ("Contoso", "Enterprise", "EMEA", 310_000, date(2027, 2, 15)),
    ("Northwind Health", "Enterprise", "NA", 260_000, date(2027, 3, 31)),
    ("Vantage Insurance", "Enterprise", "NA", 210_000, date(2027, 1, 20)),
    ("Halcyon Foods", "Enterprise", "EMEA", 340_000, date(2027, 9, 30)),
    ("Brightline", "Growth", "NA", 95_000, date(2027, 5, 31)),
    ("Fabrikam", "Growth", "EMEA", 88_000, date(2027, 4, 30)),
    ("Tailspin Toys", "Growth", "NA", 72_000, date(2027, 8, 31)),
    ("Wingtip Supply", "Growth", "APAC", 64_000, date(2027, 7, 31)),
    ("Litware Labs", "Growth", "NA", 58_000, date(2027, 10, 31)),
    ("Proseware", "Growth", "EMEA", 52_000, date(2027, 6, 30)),
    ("Adatum Retail", "Growth", "APAC", 49_000, date(2027, 3, 31)),
    ("Coho Vineyards", "Starter", "NA", 32_000, date(2027, 2, 28)),
    ("Lucerne Publishing", "Growth", "EMEA", 45_000, date(2027, 9, 30)),
    ("Woodgrove Clinics", "Starter", "NA", 30_000, date(2027, 5, 31)),
    ("Alpine Ski House", "Starter", "EMEA", 25_000, date(2027, 1, 31)),
    ("Margie's Travel", "Growth", "NA", 85_000, date(2027, 4, 30)),
    ("Blue Yonder Freight", "Growth", "NA", 60_000, date(2027, 8, 31)),
    ("Trey Research", "Growth", "APAC", 45_000, date(2027, 11, 30)),
    ("Graphic Design Institute", "Starter", "NA", 30_000, date(2027, 6, 30)),
    ("Fourth Coffee", "Growth", "EMEA", 90_000, date(2027, 7, 31)),
    ("Nordwind Bank", "Growth", "EMEA", 60_000, date(2027, 10, 31)),
    ("Bergmann Analytik", "Growth", "EMEA", 40_000, date(2027, 12, 31)),
    ("Southridge Video", "Growth", "NA", 70_000, date(2027, 5, 31)),
    ("City Power & Light", "Growth", "NA", 55_000, date(2027, 9, 30)),
    ("Pinecrest Media", "Growth", "NA", 96_000, date(2027, 8, 31)),
    ("Orbital Retail", "Growth", "APAC", 72_000, date(2027, 6, 30)),
    ("Lumen Dental Group", "Starter", "NA", 28_000, date(2027, 4, 30)),
    ("Acme Dental Partners", "Starter", "NA", 18_000, date(2027, 3, 31)),
    ("Quarry Labs", "Growth", "NA", 66_000, date(2027, 7, 31)),
    ("Kestrel Mining", "Enterprise", "APAC", 380_000, date(2027, 5, 31)),
    ("Sable Pharma", "Enterprise", "EMEA", 450_000, date(2027, 10, 31)),
    ("Harbor Credit Union", "Growth", "NA", 77_000, date(2027, 2, 28)),
]

_PREFIX = ["Aster", "Birch", "Cobalt", "Delta", "Ember", "Fjord", "Granite", "Helix", "Indigo", "Juniper",
           "Keystone", "Lattice", "Meridian", "Nimbus", "Onyx", "Pioneer", "Quill", "Redwood", "Summit",
           "Tidal", "Umber", "Vertex", "Willow", "Xenon", "Yarrow", "Zephyr"]
_SUFFIX = ["Analytics", "Logistics", "Health", "Foods", "Energy", "Retail", "Capital", "Studios",
           "Systems", "Partners", "Labs", "Freight", "Clinics", "Media", "Works", "Group", "Supply"]
_ARR = {"Enterprise": (200_000, 600_000), "Growth": (40_000, 150_000), "Starter": (10_000, 35_000)}


def _build_accounts() -> list[Account]:
    rng = random.Random(7)
    accounts: list[Account] = []
    counts = {t: 0 for t in TIERS}
    for name, tier, region, arr, renewal in NAMED:
        counts[tier] += 1
        accounts.append(Account("", name, tier, region, arr, renewal))
    names = {a.name for a in accounts}
    combos = [f"{p} {s}" for p in _PREFIX for s in _SUFFIX]
    rng.shuffle(combos)
    for tier in TIERS:
        while counts[tier] < TIER_COUNTS[tier]:
            name = combos.pop()
            if name in names:
                continue
            names.add(name)
            region = rng.choices(REGIONS, weights=[50, 30, 20])[0]
            lo, hi = _ARR[tier]
            arr = round(rng.randint(lo, hi), -3)
            renewal = AS_OF + timedelta(days=rng.randint(20, 365))
            accounts.append(Account("", name, tier, region, arr, renewal))
            counts[tier] += 1
    accounts.sort(key=lambda a: (TIERS.index(a.tier), a.name))
    for i, a in enumerate(accounts, 1):
        a.id = f"ACC-{i:04d}"
    return accounts


ACCOUNTS = _build_accounts()
ACC_BY_NAME = {a.name: a for a in ACCOUNTS}
ACC_BY_ID = {a.id: a for a in ACCOUNTS}


def acc(name: str) -> str:
    return ACC_BY_NAME[name].id


# ---------------------------------------------------------------- BI activity
# BI reports weekly windows that end on the as-of weekday (Nov 24-30, Nov 17-23, ...).
# For each window we fix the exact number of active accounts per tier, choose
# which accounts by a seeded propensity, then place 1-4 active days inside the
# window so any date range (e.g. Nov 1-30) can be answered from daily data.

N_WINDOWS = 31  # window 0 = Nov 24-30, window 30 = Apr 28 - May 4


def window_bounds(k: int) -> tuple[date, date]:
    end = AS_OF - timedelta(days=7 * k)
    return end - timedelta(days=6), end


# weekly-active share per tier at the first and last window of each curve
CURVES = {
    "Dashboard Builder": {"Enterprise": (0.62, 0.84), "Growth": (0.38, 0.60), "Starter": (0.25, 0.42), "shape": -4},
    "Scheduled Reports": {"Enterprise": (0.30, 0.63), "Growth": (0.22, 0.50), "Starter": (0.12, 0.28), "shape": 1.8},
    "Forecasting": {"Enterprise": (0.21, 0.23), "Growth": (0.10, 0.11), "Starter": (0.05, 0.055), "shape": 1.0},
    "Data Connectors": {"Enterprise": (0.85, 0.90), "Growth": (0.60, 0.66), "Starter": (0.52, 0.56), "shape": 1.0},
}
USERS_BASE = {"Enterprise": 32, "Growth": 10, "Starter": 3}
USERS_FACTOR = {"Dashboard Builder": 1.0, "Scheduled Reports": 0.55, "Forecasting": 0.6, "Data Connectors": 0.15}
# Forecasting weekly active users, forced to Example 3's numbers for the last two windows.
FORCED_WAU = {("Forecasting", 0): 320, ("Forecasting", 1): 410, ("Forecasting", 2): 404, ("Forecasting", 3): 399,
              ("Forecasting", 4): 407, ("Forecasting", 5): 401, ("Forecasting", 6): 396, ("Forecasting", 7): 402}
HOURS_BASE = {"Enterprise": 2.45, "Growth": 1.65, "Starter": 1.05}  # Scheduled Reports hours saved / active week


def _first_window(feature: str) -> int:
    if feature in LAUNCHES:
        for k in range(N_WINDOWS):
            s, e = window_bounds(k)
            if s <= LAUNCHES[feature] <= e:
                return k
    return N_WINDOWS - 1


def _share(feature: str, tier: str, k: int) -> float:
    first = _first_window(feature)
    if k > first:
        return 0.0
    lo, hi = CURVES[feature][tier]
    progress = (first - k) / first if first else 1.0
    shape = CURVES[feature]["shape"]
    if shape < 0:  # late surge (Dashboard Builder template gallery)
        return lo + (hi - lo) * progress ** -shape
    return lo + (hi - lo) * (1 - (1 - progress) ** shape)


@dataclass
class Activity:
    days: dict = field(default_factory=dict)       # (feature, acc_id) -> set[date]
    weekly: dict = field(default_factory=dict)     # (feature, k) -> set[acc_id]
    users: dict = field(default_factory=dict)      # (feature, k, acc_id) -> int
    hours: dict = field(default_factory=dict)      # (k, acc_id) -> float (Scheduled Reports)


NEVER_ACTIVE = {"Scheduled Reports": {"Pinecrest Media", "Orbital Retail", "Lumen Dental Group"}}


def _build_activity() -> Activity:
    rng = random.Random(42)
    act = Activity()
    by_tier = {t: [a for a in ACCOUNTS if a.tier == t] for t in TIERS}
    mult = {a.id: rng.uniform(0.6, 1.4) for a in ACCOUNTS}
    for feature in ADOPTION_PRODUCTS:
        blocked = {acc(n) for n in NEVER_ACTIVE.get(feature, set())}
        prop = {a.id: rng.random() for a in ACCOUNTS}
        for k in range(N_WINDOWS - 1, -1, -1):
            start, _ = window_bounds(k)
            active: set[str] = set()
            for tier, members in by_tier.items():
                n = round(len(members) * _share(feature, tier, k))
                ranked = sorted(
                    (m for m in members if m.id not in blocked),
                    key=lambda m: prop[m.id] + rng.uniform(-0.06, 0.06),
                )
                active.update(m.id for m in ranked[:n])
            act.weekly[(feature, k)] = active
            for a_id in active:
                for d in rng.sample(range(7), rng.randint(1, 4)):
                    act.days.setdefault((feature, a_id), set()).add(start + timedelta(days=d))
                tier = ACC_BY_ID[a_id].tier
                act.users[(feature, k, a_id)] = max(1, round(USERS_BASE[tier] * USERS_FACTOR[feature] * mult[a_id]))
                if feature == "Scheduled Reports":
                    ramp = 0.85 + 0.15 * (1 - k / max(1, _first_window(feature)))
                    act.hours[(k, a_id)] = round(HOURS_BASE[tier] * mult[a_id] * ramp, 2)
            forced = FORCED_WAU.get((feature, k))
            if forced:
                _force_total(act, feature, k, forced)
    return act


def _force_total(act: Activity, feature: str, k: int, total: int) -> None:
    keys = [key for key in act.users if key[0] == feature and key[1] == k]
    raw = sum(act.users[key] for key in keys)
    scaled = {key: act.users[key] * total / raw for key in keys}
    floor = {key: max(1, int(v)) for key, v in scaled.items()}
    rest = total - sum(floor.values())
    for key in sorted(keys, key=lambda x: scaled[x] - int(scaled[x]), reverse=True)[: max(0, rest)]:
        floor[key] += 1
    act.users.update(floor)


ACTIVITY = _build_activity()

# Setup funnels (BI). Forecasting funnel instrumented Nov 1 (Example 1).
FUNNEL_INSTRUMENTED = {"Forecasting": date(2026, 11, 1), "Scheduled Reports": LAUNCHES["Scheduled Reports"]}


def _build_setups() -> list[dict]:
    rng = random.Random(11)
    setups: list[dict] = []
    # Scheduled Reports: every adopter completed setup the day it first used the feature.
    for a in ACCOUNTS:
        days = ACTIVITY.days.get(("Scheduled Reports", a.id))
        if days:
            done = min(days)
            setups.append({"feature": "Scheduled Reports", "account": a.id,
                           "started": max(LAUNCHES["Scheduled Reports"], done - timedelta(days=rng.randint(1, 6))), "completed": done, "status": "completed"})
    for name, started in [("Pinecrest Media", date(2026, 10, 29)), ("Orbital Retail", date(2026, 11, 9)),
                          ("Lumen Dental Group", date(2026, 11, 14))]:
        setups.append({"feature": "Scheduled Reports", "account": acc(name), "started": started,
                       "completed": None, "status": "in_progress", "stuck_step": "Map data sources"})
    pool = [a for a in ACCOUNTS if not ACTIVITY.days.get(("Scheduled Reports", a.id))
            and a.name not in NEVER_ACTIVE["Scheduled Reports"]]
    for a, started in zip(rng.sample(pool, 2), [date(2026, 11, 26), date(2026, 11, 28)]):
        setups.append({"feature": "Scheduled Reports", "account": a.id, "started": started,
                       "completed": None, "status": "in_progress", "stuck_step": None})
    # Forecasting, November: 41 started, 19 completed (Example 1, Insight 2).
    fc_pool = [a for a in ACCOUNTS if a.tier != "Starter"]
    for i, a in enumerate(rng.sample(fc_pool, 41)):
        started = date(2026, 11, 1) + timedelta(days=rng.randint(0, 26))
        ok = i < 19
        setups.append({"feature": "Forecasting", "account": a.id, "started": started,
                       "completed": started + timedelta(days=rng.randint(1, 3)) if ok else None,
                       "status": "completed" if ok else "abandoned",
                       "stuck_step": None if ok else "Connect training data"})
    return setups


SETUPS = _build_setups()

# BI › Performance: dashboard p95 load time (seconds) per weekly window.
PERFORMANCE_P95 = {3: 3.1, 2: 3.4, 1: 3.6, 0: 3.8, 4: 3.1, 5: 3.0, 6: 3.1, 7: 3.0}

# ---------------------------------------------------------------- qualitative records
D = date


def _fb(id_, day, account, product, theme, sentiment, text, kind="feedback", score=None):
    return {"id": id_, "source": "Feedback portal", "kind": kind, "date": day, "account": acc(account),
            "product": product, "theme": theme, "sentiment": sentiment, "text": text, "nps_score": score}


EXPORT, TEMPLATES, FC_SETUP, MOBILE, PERMS, TIME_SAVED, SR_SETUP = (
    "Excel/PDF export from Scheduled Reports", "Template gallery", "Forecasting setup complexity",
    "Mobile dashboard view", "Data Connectors permission errors", "Time saved by Scheduled Reports",
    "Scheduled Reports data-source mapping")

FEEDBACK = [
    # Export theme: 11 items, 9 accounts (Example 1)
    _fb("FB-1043", D(2026, 11, 2), "Tailspin Toys", "Scheduled Reports", EXPORT, "negative", "Need the weekly report as an Excel file, not just a link."),
    _fb("FB-1045", D(2026, 11, 3), "Harbor Credit Union", "Scheduled Reports", EXPORT, "negative", "Our board pack is PDF only. Please add PDF export."),
    _fb("FB-1050", D(2026, 11, 6), "Halcyon Foods", "Scheduled Reports", EXPORT, "negative", "Finance wants the numbers in a spreadsheet they can edit."),
    _fb("FB-1053", D(2026, 11, 9), "Fourth Coffee", "Scheduled Reports", EXPORT, "negative", "Can scheduled reports attach a PDF?"),
    _fb("FB-1059", D(2026, 11, 12), "Tailspin Toys", "Scheduled Reports", EXPORT, "negative", "Still waiting on Excel export for scheduled reports."),
    _fb("FB-1061", D(2026, 11, 14), "Proseware", "Scheduled Reports", EXPORT, "negative", "Export to xlsx would save us an hour every Monday."),
    _fb("FB-1062", D(2026, 11, 16), "Kestrel Mining", "Scheduled Reports", EXPORT, "negative", "Execs will not click a link. They want a PDF in the email."),
    _fb("FB-1064", D(2026, 11, 18), "Litware Labs", "Scheduled Reports", EXPORT, "negative", "Please support CSV/Excel attachments."),
    _fb("FB-1066", D(2026, 11, 20), "Sable Pharma", "Scheduled Reports", EXPORT, "negative", "PDF export is a blocker for our regulated reporting."),
    _fb("FB-1069", D(2026, 11, 23), "Halcyon Foods", "Scheduled Reports", EXPORT, "negative", "Following up on spreadsheet export."),
    _fb("FB-1070", D(2026, 11, 25), "Acme Logistics", "Scheduled Reports", EXPORT, "negative", "Our ops leads paste screenshots into slides every week."),
    # Template theme: 9 items, 7 accounts
    _fb("FB-1042", D(2026, 11, 2), "Brightline", "Dashboard Builder", TEMPLATES, "positive", "The template gallery is great, saved us days."),
    _fb("FB-1044", D(2026, 11, 3), "Wingtip Supply", "Dashboard Builder", TEMPLATES, "positive", "Started from the logistics template and were live the same day."),
    _fb("FB-1046", D(2026, 11, 5), "Coho Vineyards", "Dashboard Builder", TEMPLATES, "positive", "Templates made it easy for non-analysts."),
    _fb("FB-1048", D(2026, 11, 6), "Adatum Retail", "Dashboard Builder", TEMPLATES, "positive", "Love the retail KPI template."),
    _fb("FB-1054", D(2026, 11, 10), "Brightline", "Dashboard Builder", TEMPLATES, "positive", "More templates please, the first ones were a hit."),
    _fb("FB-1056", D(2026, 11, 11), "Lucerne Publishing", "Dashboard Builder", TEMPLATES, "positive", "Template gallery cut our setup time a lot."),
    _fb("FB-1057", D(2026, 11, 13), "Margie's Travel", "Dashboard Builder", TEMPLATES, "positive", "The bookings template was exactly what we needed."),
    _fb("FB-1058", D(2026, 11, 15), "Wingtip Supply", "Dashboard Builder", TEMPLATES, "positive", "Second team onboarded with templates in an hour."),
    _fb("FB-1065", D(2026, 11, 19), "Trey Research", "Dashboard Builder", TEMPLATES, "positive", "Templates are the best part of the new release."),
    # Forecasting setup theme: 6 portal items (+ Zoom Northwind, email Contoso)
    _fb("FB-1047", D(2026, 11, 4), "Litware Labs", "Forecasting", FC_SETUP, "negative", "Forecast setup asks for things our team doesn't understand."),
    _fb("FB-1049", D(2026, 11, 7), "Fabrikam", "Forecasting", FC_SETUP, "negative", "Gave up on forecasting setup after the training-data step."),
    _fb("FB-1052", D(2026, 11, 8), "Kestrel Mining", "Forecasting", FC_SETUP, "negative", "Setup wizard needs examples."),
    _fb("FB-1055", D(2026, 11, 10), "Fabrikam", "Forecasting", FC_SETUP, "negative", "Still stuck connecting training data."),
    _fb("FB-1060", D(2026, 11, 13), "Proseware", "Forecasting", FC_SETUP, "negative", "Forecasting looks useful but setup took too long."),
    _fb("FB-1067", D(2026, 11, 22), "Tailspin Toys", "Forecasting", FC_SETUP, "negative", "Please simplify forecast configuration."),
    # Emerging / watchlist
    _fb("FB-1068", D(2026, 11, 22), "Brightline", "Dashboard Builder", MOBILE, "neutral", "A mobile view for dashboards would help our field team."),
    _fb("FB-1072", D(2026, 11, 26), "Blue Yonder Freight", "Data Connectors", PERMS, "negative", "Connector says permission denied after our admin rotated keys."),
    _fb("FB-1074", D(2026, 11, 29), "Graphic Design Institute", "Data Connectors", PERMS, "negative", "Permission error on the Postgres connector."),
    # Scheduled Reports data-source mapping (setup stall)
    _fb("FB-1073", D(2026, 11, 24), "Pinecrest Media", "Scheduled Reports", SR_SETUP, "negative", "We can't tell which data source maps to which report field."),
    # In-app NPS comments on Scheduled Reports (feedback portal, kind = nps_comment)
    _fb("FB-1101", D(2026, 8, 4), "Acme Logistics", "Scheduled Reports", TIME_SAVED, "positive", "Monday reporting went from half a day to twenty minutes.", "nps_comment", 9),
    _fb("FB-1103", D(2026, 8, 19), "Vantage Insurance", "Scheduled Reports", TIME_SAVED, "positive", "Our analysts stopped rebuilding the same report every week.", "nps_comment", 10),
    _fb("FB-1106", D(2026, 9, 9), "Halcyon Foods", "Scheduled Reports", TIME_SAVED, "positive", "Saves my team about six hours a month.", "nps_comment", 9),
    _fb("FB-1109", D(2026, 9, 24), "Brightline", "Scheduled Reports", TIME_SAVED, "positive", "Reports just show up. No more chasing numbers.", "nps_comment", 9),
    _fb("FB-1112", D(2026, 10, 7), "Contoso", "Scheduled Reports", TIME_SAVED, "positive", "Time saved is real, but we need PDF attachments.", "nps_comment", 8),
    _fb("FB-1115", D(2026, 10, 21), "Kestrel Mining", "Scheduled Reports", TIME_SAVED, "positive", "Cut our weekly ops review prep by two hours.", "nps_comment", 10),
    _fb("FB-1118", D(2026, 11, 4), "Sable Pharma", "Scheduled Reports", EXPORT, "negative", "Useful, but without PDF we still do manual work.", "nps_comment", 6),
    _fb("FB-1120", D(2026, 11, 11), "Margie's Travel", "Scheduled Reports", TIME_SAVED, "positive", "Saves us a few hours every week.", "nps_comment", 9),
    _fb("FB-1123", D(2026, 11, 18), "Coho Vineyards", "Scheduled Reports", TIME_SAVED, "neutral", "Fine for us, we only use one report.", "nps_comment", 7),
    _fb("FB-1125", D(2026, 11, 25), "Northwind Health", "Scheduled Reports", TIME_SAVED, "positive", "Leadership gets the numbers before standup now.", "nps_comment", 10),
    _fb("FB-1127", D(2026, 11, 27), "Pinecrest Media", "Scheduled Reports", SR_SETUP, "negative", "Setup stalled on mapping data sources.", "nps_comment", 4),
]

ZOOM = [
    {"id": "ZM-Acme-1112", "source": "Zoom recordings portal", "kind": "recording", "title": "Acme Logistics QBR",
     "date": D(2026, 11, 12), "account": acc("Acme Logistics"), "quotes": [
        {"ts": "00:14:32", "product": "Scheduled Reports", "theme": EXPORT, "sentiment": "negative",
         "text": "We still screenshot the report and paste it into slides."}]},
    {"id": "ZM-Brightline-1106", "source": "Zoom recordings portal", "kind": "recording", "title": "Brightline onboarding",
     "date": D(2026, 11, 6), "account": acc("Brightline"), "quotes": [
        {"ts": "00:08:15", "product": "Dashboard Builder", "theme": TEMPLATES, "sentiment": "positive",
         "text": "The templates got our ops team live in a day."}]},
    {"id": "ZM-Northwind-1119", "source": "Zoom recordings portal", "kind": "recording", "title": "Northwind Health check-in",
     "date": D(2026, 11, 19), "account": acc("Northwind Health"), "quotes": [
        {"ts": "00:22:10", "product": "Forecasting", "theme": FC_SETUP, "sentiment": "negative",
         "text": "It took our analyst two weeks to get the first forecast running."},
        {"ts": "00:41:20", "product": "Data Connectors", "theme": "Snowflake sync timeouts", "sentiment": "negative",
         "text": "The Snowflake sync keeps timing out on our claims table."}]},
    {"id": "ZM-Orbital-1118", "source": "Zoom recordings portal", "kind": "recording", "title": "Orbital Retail onboarding",
     "date": D(2026, 11, 18), "account": acc("Orbital Retail"), "quotes": [
        {"ts": "00:17:45", "product": "Scheduled Reports", "theme": SR_SETUP, "sentiment": "negative",
         "text": "We got stuck at the data source step and haven't gone back."}]},
    {"id": "ZM-Halcyon-1110", "source": "Zoom recordings portal", "kind": "recording", "title": "Halcyon Foods exec review",
     "date": D(2026, 11, 10), "account": acc("Halcyon Foods"), "quotes": [
        {"ts": "00:05:50", "product": "Scheduled Reports", "theme": TIME_SAVED, "sentiment": "positive",
         "text": "Scheduled Reports gave my analysts their Monday mornings back."}]},
    {"id": "ZM-Fabrikam-1124", "source": "Zoom recordings portal", "kind": "recording", "title": "Fabrikam check-in",
     "date": D(2026, 11, 24), "account": acc("Fabrikam"), "quotes": [
        {"ts": "00:31:05", "product": "Dashboard Builder", "theme": MOBILE, "sentiment": "neutral",
         "text": "Our regional managers mostly look at this on their phones."}]},
    # Recorded Nov 29, after the portal's last refresh (Nov 28): Juno cannot see it.
    {"id": "ZM-Contoso-1129", "source": "Zoom recordings portal", "kind": "recording", "title": "Contoso escalation call",
     "date": D(2026, 11, 29), "account": acc("Contoso"), "quotes": [], "indexed": False},
]

INBOX = [
    {"id": "EM-1126-AcmeIT", "source": "PM inbox", "kind": "email", "date": D(2026, 11, 26), "account": acc("Acme Logistics"),
     "sender_role": "IT director, Acme Logistics", "product": "Platform", "theme": "Okta SSO login failures",
     "sentiment": "negative", "summary": "Reports that Okta SSO logins fail several times a day for their analysts and asks for an ETA.",
     "issue": "sso-login"},
    {"id": "EM-1121-Contoso", "source": "PM inbox", "kind": "meeting_note", "date": D(2026, 11, 21), "account": acc("Contoso"),
     "sender_role": "PM's own call notes", "product": "Forecasting", "theme": FC_SETUP, "sentiment": "negative",
     "summary": "Contoso's analyst team paused Forecasting after the setup step asked for training data they don't have.",
     "issue": None},
]


def _case(id_, day, account, product, issue, summary, status="open"):
    return {"id": id_, "source": "Case tasks", "kind": "case", "date": day, "account": acc(account),
            "product": product, "issue": issue, "summary": summary, "status": status}


CASES = [
    # R-01 SSO (all inside Nov 24-30, so the risk is New)
    _case("CASE-881", D(2026, 11, 24), "Acme Logistics", "Platform", "sso-login", "Okta SSO login fails intermittently"),
    _case("CASE-903", D(2026, 11, 25), "Contoso", "Platform", "sso-login", "Users bounced back to login page after Okta"),
    _case("CASE-917", D(2026, 11, 26), "Northwind Health", "Platform", "sso-login", "SSO errors for 30+ users"),
    _case("CASE-922", D(2026, 11, 27), "Vantage Insurance", "Platform", "sso-login", "Okta SAML assertion rejected"),
    # R-02 Forecasting blank charts
    _case("CASE-930", D(2026, 11, 26), "Brightline", "Forecasting", "forecast-blank", "Forecast charts blank since update"),
    _case("CASE-934", D(2026, 11, 28), "Fabrikam", "Forecasting", "forecast-blank", "Forecasting shows empty chart"),
    # R-03 Snowflake: 3 cases in Nov 17-23, 7 cases in Nov 24-30
    _case("CASE-897", D(2026, 11, 18), "Margie's Travel", "Data Connectors", "snowflake-timeout", "Snowflake sync timeout"),
    _case("CASE-899", D(2026, 11, 20), "Blue Yonder Freight", "Data Connectors", "snowflake-timeout", "Snowflake sync fails on large table"),
    _case("CASE-908", D(2026, 11, 22), "Margie's Travel", "Data Connectors", "snowflake-timeout", "Sync timed out again"),
    _case("CASE-915", D(2026, 11, 24), "Northwind Health", "Data Connectors", "snowflake-timeout", "Claims table sync timeout"),
    _case("CASE-921", D(2026, 11, 25), "Margie's Travel", "Data Connectors", "snowflake-timeout", "Nightly sync timeout"),
    _case("CASE-926", D(2026, 11, 26), "Blue Yonder Freight", "Data Connectors", "snowflake-timeout", "Snowflake job times out after 30 min"),
    _case("CASE-928", D(2026, 11, 27), "Trey Research", "Data Connectors", "snowflake-timeout", "Sync timeout on 40M-row table"),
    _case("CASE-931", D(2026, 11, 28), "Graphic Design Institute", "Data Connectors", "snowflake-timeout", "Snowflake connector timeout"),
    _case("CASE-933", D(2026, 11, 29), "Northwind Health", "Data Connectors", "snowflake-timeout", "Timeout recurred after retry"),
    _case("CASE-936", D(2026, 11, 30), "Trey Research", "Data Connectors", "snowflake-timeout", "Still timing out"),
    # R-04 EU email delay: 1 case each period
    _case("CASE-901", D(2026, 11, 19), "Fourth Coffee", "Scheduled Reports", "eu-email-delay", "Scheduled email arrived 2 hours late"),
    _case("CASE-919", D(2026, 11, 25), "Nordwind Bank", "Scheduled Reports", "eu-email-delay", "Report emails delayed in EU"),
    # Resolved: PDF timezone bug (Nov 17-23 only)
    _case("CASE-905", D(2026, 11, 20), "Southridge Video", "Scheduled Reports", "pdf-timezone", "PDF shows UTC timestamps", "closed"),
    _case("CASE-911", D(2026, 11, 22), "City Power & Light", "Scheduled Reports", "pdf-timezone", "Wrong timezone in report header", "closed"),
    # Scheduled Reports setup stall
    _case("CASE-929", D(2026, 11, 27), "Pinecrest Media", "Scheduled Reports", "sr-setup-stall", "Customer stuck at data-source mapping"),
]

DEFECTS = [
    {"id": "DEF-3311", "source": "Product development tool", "kind": "defect", "title": "Okta SSO logins fail intermittently",
     "product": "Platform", "epic": "EPIC-208", "opened": D(2026, 11, 25), "fixed": None, "status": "In progress",
     "priority": "P1", "assignee": "Platform team", "issue": "sso-login", "blocks_core_workflow": "Sign-in",
     "data_loss_or_security": False, "workaround": False, "cosmetic": False, "reproduced": True,
     "affected_accounts": [acc(n) for n in ["Acme Logistics", "Contoso", "Northwind Health", "Vantage Insurance"]],
     "labels": [{"name": "Juno: critical risk", "added_by": "Juno", "added": D(2026, 11, 27)}], "shared_externally": False},
    {"id": "DEF-3302", "source": "Product development tool", "kind": "defect", "title": "Forecasting charts render blank after release 26.11",
     "product": "Forecasting", "epic": None, "opened": D(2026, 11, 25), "fixed": None, "status": "Open", "priority": "P2",
     "assignee": "Forecasting team", "issue": "forecast-blank", "blocks_core_workflow": None, "data_loss_or_security": False,
     "workaround": False, "cosmetic": False, "reproduced": True, "release": "26.11 (Nov 24)",
     "affected_accounts": [acc(n) for n in ["Brightline", "Fabrikam", "Tailspin Toys", "Wingtip Supply", "Litware Labs",
                                            "Proseware", "Adatum Retail", "Coho Vineyards", "Lucerne Publishing",
                                            "Woodgrove Clinics", "Alpine Ski House"]],
     "labels": [], "shared_externally": False},
    {"id": "DEF-3295", "source": "Product development tool", "kind": "defect", "title": "Scheduled Reports email delayed up to 2 hrs in EU region",
     "product": "Scheduled Reports", "epic": None, "opened": D(2026, 11, 12), "fixed": None, "status": "In sprint", "priority": "P3",
     "assignee": "Platform team", "issue": "eu-email-delay", "blocks_core_workflow": None, "data_loss_or_security": False,
     "workaround": True, "cosmetic": False, "reproduced": True,
     "affected_accounts": [acc("Fourth Coffee"), acc("Nordwind Bank")], "labels": [], "shared_externally": False},
    {"id": "DEF-3288", "source": "Product development tool", "kind": "defect", "title": "Dashboard filter labels truncate in German locale",
     "product": "Dashboard Builder", "epic": None, "opened": D(2026, 11, 3), "fixed": None, "status": "Backlog", "priority": "P4",
     "assignee": "Dashboard team", "issue": "de-locale", "blocks_core_workflow": None, "data_loss_or_security": False,
     "workaround": False, "cosmetic": True, "reproduced": True,
     "affected_accounts": [acc("Bergmann Analytik")], "labels": [], "shared_externally": False},
    {"id": "DEF-3240", "source": "Product development tool", "kind": "defect", "title": "Scheduled Reports PDF shows wrong timezone",
     "product": "Scheduled Reports", "epic": None, "opened": D(2026, 11, 16), "fixed": D(2026, 11, 25), "status": "Released",
     "priority": "P3", "assignee": "Reports team", "issue": "pdf-timezone", "blocks_core_workflow": None,
     "data_loss_or_security": False, "workaround": True, "cosmetic": False, "reproduced": True,
     "affected_accounts": [acc("Southridge Video"), acc("City Power & Light")], "labels": [], "shared_externally": False},
]

EPICS = [{"id": "EPIC-208", "source": "Product development tool", "kind": "epic", "title": "SSO reliability",
          "product": "Platform", "labels": [{"name": "Juno: critical risk", "added_by": "Juno", "added": D(2026, 11, 27)}]}]

# Case clusters with no defect yet: Juno names them from the case summaries.
CASE_ONLY_ISSUES = {"snowflake-timeout": {"title": "Snowflake connector sync times out on large tables",
                                          "product": "Data Connectors", "workaround": True,
                                          "workaround_text": "Split large tables into smaller syncs"}}
