"""
Default Indian tax compliance deadline templates.

SeededTemplates are injected once per tenant via DeadlineTemplateService.seed_defaults().
Empty applicable_entity_types means the deadline applies to all entity types.

Each template carries a `rule` describing how to compute concrete due dates for a
fiscal year. Rule shapes:

    {"type": "monthly", "due_day": 20}
        Generates 12 deadlines, one per month of the FY (Apr → Mar). Each is due
        on `due_day` of the *following* month — e.g. April's period is due May 20.

    {"type": "annual", "month": 7, "day": 31, "year_offset": 0}
        Single deadline per FY, due on (month, day) of (FY-start-year + year_offset).
        For FY 2025-26: year_offset=0 → 2025, year_offset=1 → 2026.

The rule is *not* persisted on the template row — only system templates expand
into deadlines, and the rule is looked up by title at generation time.
"""

from modules.deadline_engine.models import DeadlineCategory, DeadlineFrequency

DEFAULT_TEMPLATES: list[dict] = [
    # ── GST ──────────────────────────────────────────────────────────────────
    {
        "title": "GSTR-1 Monthly Filing",
        "description": "Outward supplies return — due 11th of the following month.",
        "category": DeadlineCategory.GST,
        "frequency": DeadlineFrequency.MONTHLY,
        "applicable_entity_types": [],
        "rule": {"type": "monthly", "due_day": 11},
    },
    {
        "title": "GSTR-3B Monthly Filing",
        "description": "Monthly summary return with tax payment — due 20th of the following month.",
        "category": DeadlineCategory.GST,
        "frequency": DeadlineFrequency.MONTHLY,
        "applicable_entity_types": [],
        "rule": {"type": "monthly", "due_day": 20},
    },
    {
        "title": "GSTR-9 Annual Return",
        "description": "Annual GST return for regular taxpayers — due December 31.",
        "category": DeadlineCategory.GST,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": [],
        # GSTR-9 for FY 2025-26 is due Dec 31 2026 (calendar year after FY end).
        "rule": {"type": "annual", "month": 12, "day": 31, "year_offset": 1},
    },
    {
        "title": "GSTR-9C Reconciliation Statement",
        "description": "Annual reconciliation statement for taxpayers with turnover > ₹5 cr — due December 31.",
        "category": DeadlineCategory.GST,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited", "llp", "partnership", "proprietorship"],
        "rule": {"type": "annual", "month": 12, "day": 31, "year_offset": 1},
    },
    {
        "title": "GSTR-4 Composition Annual Return",
        "description": "Annual return for composition scheme taxpayers — due 30 April after FY end.",
        "category": DeadlineCategory.GST,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 4, "day": 30, "year_offset": 1},
    },
    {
        "title": "CMP-08 Composition Quarterly Statement",
        "description": "Quarterly self-assessed tax statement for composition dealers — due 18th of month after quarter.",
        "category": DeadlineCategory.GST,
        "frequency": DeadlineFrequency.QUARTERLY,
        "applicable_entity_types": [],
        # Q1 of FY (Apr-Jun) is due Jul 18 of FY start year — kept as annual marker.
        "rule": {"type": "annual", "month": 7, "day": 18, "year_offset": 0},
    },
    {
        "title": "GSTR-7 TDS Return (GST)",
        "description": "Monthly GST-TDS return for tax deductors — due 10th of the following month.",
        "category": DeadlineCategory.GST,
        "frequency": DeadlineFrequency.MONTHLY,
        "applicable_entity_types": ["private_limited", "public_limited", "llp"],
        "rule": {"type": "monthly", "due_day": 10},
    },
    {
        "title": "GSTR-8 TCS Return (E-commerce)",
        "description": "Monthly GST-TCS return for e-commerce operators — due 10th of the following month.",
        "category": DeadlineCategory.GST,
        "frequency": DeadlineFrequency.MONTHLY,
        "applicable_entity_types": ["private_limited", "public_limited", "llp"],
        "rule": {"type": "monthly", "due_day": 10},
    },
    {
        "title": "LUT Renewal (Letter of Undertaking)",
        "description": "Annual LUT for exporters supplying without IGST — file before 1 April of the FY.",
        "category": DeadlineCategory.GST,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 3, "day": 31, "year_offset": 0},
    },
    # ── ITR ──────────────────────────────────────────────────────────────────
    {
        "title": "ITR Filing — Individual / HUF",
        "description": "Annual income tax return for individuals and HUF — due July 31.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["individual", "huf"],
        # FY 2025-26 ITR is filed by Jul 31 2026.
        "rule": {"type": "annual", "month": 7, "day": 31, "year_offset": 1},
    },
    {
        "title": "ITR Filing — Companies & LLPs (Audit)",
        "description": "Annual ITR for entities requiring statutory audit — due October 31.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited", "llp"],
        "rule": {"type": "annual", "month": 10, "day": 31, "year_offset": 1},
    },
    {
        "title": "Advance Tax — Q1 (Jun 15)",
        "description": "First instalment: 15% of advance tax liability.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["individual", "proprietorship", "huf"],
        "rule": {"type": "annual", "month": 6, "day": 15, "year_offset": 0},
    },
    {
        "title": "Advance Tax — Q2 (Sep 15)",
        "description": "Second instalment: cumulative 45% of advance tax liability.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["individual", "proprietorship", "huf"],
        "rule": {"type": "annual", "month": 9, "day": 15, "year_offset": 0},
    },
    {
        "title": "Advance Tax — Q3 (Dec 15)",
        "description": "Third instalment: cumulative 75% of advance tax liability.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["individual", "proprietorship", "huf"],
        "rule": {"type": "annual", "month": 12, "day": 15, "year_offset": 0},
    },
    {
        "title": "Advance Tax — Q4 (Mar 15)",
        "description": "Final instalment: 100% of advance tax liability.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["individual", "proprietorship", "huf"],
        "rule": {"type": "annual", "month": 3, "day": 15, "year_offset": 1},
    },
    {
        "title": "Tax Audit Report (Form 3CD)",
        "description": "Statutory tax audit u/s 44AB for entities crossing turnover thresholds — due September 30.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited", "llp", "partnership", "proprietorship"],
        "rule": {"type": "annual", "month": 9, "day": 30, "year_offset": 1},
    },
    {
        "title": "Transfer Pricing Report (Form 3CEB)",
        "description": "Report on international/specified domestic transactions — due October 31.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited"],
        "rule": {"type": "annual", "month": 10, "day": 31, "year_offset": 1},
    },
    {
        "title": "Belated / Revised ITR (Dec 31)",
        "description": "Final date to file belated or revised income tax return for the FY — Dec 31.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 12, "day": 31, "year_offset": 1},
    },
    {
        "title": "Form 10B — Trust / NGO Audit Report",
        "description": "Audit report for charitable trusts and societies u/s 12A — due September 30.",
        "category": DeadlineCategory.ITR,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["trust", "society"],
        "rule": {"type": "annual", "month": 9, "day": 30, "year_offset": 1},
    },
    # ── TDS ──────────────────────────────────────────────────────────────────
    {
        "title": "TDS Return — Q1 (Jul 31)",
        "description": "Quarterly TDS/TCS return for April–June.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.QUARTERLY,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 7, "day": 31, "year_offset": 0},
    },
    {
        "title": "TDS Return — Q2 (Oct 31)",
        "description": "Quarterly TDS/TCS return for July–September.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.QUARTERLY,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 10, "day": 31, "year_offset": 0},
    },
    {
        "title": "TDS Return — Q3 (Jan 31)",
        "description": "Quarterly TDS/TCS return for October–December.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.QUARTERLY,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 1, "day": 31, "year_offset": 1},
    },
    {
        "title": "TDS Return — Q4 (May 31)",
        "description": "Quarterly TDS/TCS return for January–March.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.QUARTERLY,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 5, "day": 31, "year_offset": 1},
    },
    {
        "title": "Monthly TDS / TCS Payment",
        "description": "Deposit of TDS/TCS deducted in previous month — due 7th of the following month.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.MONTHLY,
        "applicable_entity_types": [],
        "rule": {"type": "monthly", "due_day": 7},
    },
    {
        "title": "Form 16 — Issue to Employees",
        "description": "Annual TDS certificate for salaried employees — due June 15.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited", "llp", "partnership", "proprietorship"],
        "rule": {"type": "annual", "month": 6, "day": 15, "year_offset": 1},
    },
    {
        "title": "TCS Return — Q1 (Jul 15)",
        "description": "Quarterly TCS return (Form 27EQ) for April–June.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.QUARTERLY,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 7, "day": 15, "year_offset": 0},
    },
    {
        "title": "TCS Return — Q2 (Oct 15)",
        "description": "Quarterly TCS return (Form 27EQ) for July–September.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.QUARTERLY,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 10, "day": 15, "year_offset": 0},
    },
    {
        "title": "TCS Return — Q3 (Jan 15)",
        "description": "Quarterly TCS return (Form 27EQ) for October–December.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.QUARTERLY,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 1, "day": 15, "year_offset": 1},
    },
    {
        "title": "TCS Return — Q4 (May 15)",
        "description": "Quarterly TCS return (Form 27EQ) for January–March.",
        "category": DeadlineCategory.TDS,
        "frequency": DeadlineFrequency.QUARTERLY,
        "applicable_entity_types": [],
        "rule": {"type": "annual", "month": 5, "day": 15, "year_offset": 1},
    },
    # ── ROC / MCA ─────────────────────────────────────────────────────────────
    {
        "title": "ROC Annual Return (MGT-7)",
        "description": "Annual return to Registrar of Companies — due 60 days after AGM.",
        "category": DeadlineCategory.ROC,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited"],
        # Statutory cap: 29 Nov of year following FY-end (60 days after Sep 30 AGM deadline).
        "rule": {"type": "annual", "month": 11, "day": 29, "year_offset": 1},
    },
    {
        "title": "Financial Statements (AOC-4)",
        "description": "Filing financial statements with ROC — due 30 days after AGM.",
        "category": DeadlineCategory.MCA,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited"],
        "rule": {"type": "annual", "month": 10, "day": 30, "year_offset": 1},
    },
    {
        "title": "DIR-3 KYC (Director KYC)",
        "description": "Annual KYC for all DIN-holding directors — due September 30.",
        "category": DeadlineCategory.MCA,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited", "llp"],
        "rule": {"type": "annual", "month": 9, "day": 30, "year_offset": 0},
    },
    {
        "title": "DPT-3 — Return of Deposits",
        "description": "Annual return of deposits/outstanding loans by companies — due June 30.",
        "category": DeadlineCategory.MCA,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited"],
        "rule": {"type": "annual", "month": 6, "day": 30, "year_offset": 1},
    },
    {
        "title": "MSME-1 — Half-Yearly Return (Apr)",
        "description": "Half-yearly return of outstanding MSME dues > 45 days (Oct–Mar period) — due April 30.",
        "category": DeadlineCategory.MCA,
        "frequency": DeadlineFrequency.HALF_YEARLY,
        "applicable_entity_types": ["private_limited", "public_limited"],
        "rule": {"type": "annual", "month": 4, "day": 30, "year_offset": 1},
    },
    {
        "title": "MSME-1 — Half-Yearly Return (Oct)",
        "description": "Half-yearly return of outstanding MSME dues > 45 days (Apr–Sep period) — due October 31.",
        "category": DeadlineCategory.MCA,
        "frequency": DeadlineFrequency.HALF_YEARLY,
        "applicable_entity_types": ["private_limited", "public_limited"],
        "rule": {"type": "annual", "month": 10, "day": 31, "year_offset": 0},
    },
    {
        "title": "ADT-1 — Auditor Appointment",
        "description": "Intimation of auditor appointment to ROC — file within 15 days of AGM (by Oct 15).",
        "category": DeadlineCategory.MCA,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited"],
        "rule": {"type": "annual", "month": 10, "day": 15, "year_offset": 1},
    },
    {
        "title": "LLP Form 11 — Annual Return",
        "description": "Annual return for LLPs — due May 30.",
        "category": DeadlineCategory.MCA,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["llp"],
        "rule": {"type": "annual", "month": 5, "day": 30, "year_offset": 1},
    },
    {
        "title": "LLP Form 8 — Statement of Account & Solvency",
        "description": "Annual financial statement filing for LLPs — due October 30.",
        "category": DeadlineCategory.MCA,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["llp"],
        "rule": {"type": "annual", "month": 10, "day": 30, "year_offset": 1},
    },
    # ── PF / ESI ─────────────────────────────────────────────────────────────
    {
        "title": "PF Contribution Payment",
        "description": "Monthly provident fund contribution — due 15th of the following month.",
        "category": DeadlineCategory.PF,
        "frequency": DeadlineFrequency.MONTHLY,
        "applicable_entity_types": ["private_limited", "public_limited", "llp", "partnership"],
        "rule": {"type": "monthly", "due_day": 15},
    },
    {
        "title": "ESI Contribution Payment",
        "description": "Monthly ESI contribution for eligible establishments — due 15th of the following month.",
        "category": DeadlineCategory.ESI,
        "frequency": DeadlineFrequency.MONTHLY,
        "applicable_entity_types": ["private_limited", "public_limited", "llp", "partnership"],
        "rule": {"type": "monthly", "due_day": 15},
    },
    {
        "title": "PF Annual Return (Form 3A / 6A)",
        "description": "Consolidated annual PF return — due April 30 after FY end.",
        "category": DeadlineCategory.PF,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited", "llp", "partnership"],
        "rule": {"type": "annual", "month": 4, "day": 30, "year_offset": 1},
    },
    {
        "title": "ESI Half-Yearly Return (Nov)",
        "description": "Half-yearly ESI return for April–September contributions — due November 11.",
        "category": DeadlineCategory.ESI,
        "frequency": DeadlineFrequency.HALF_YEARLY,
        "applicable_entity_types": ["private_limited", "public_limited", "llp", "partnership"],
        "rule": {"type": "annual", "month": 11, "day": 11, "year_offset": 0},
    },
    {
        "title": "ESI Half-Yearly Return (May)",
        "description": "Half-yearly ESI return for October–March contributions — due May 11.",
        "category": DeadlineCategory.ESI,
        "frequency": DeadlineFrequency.HALF_YEARLY,
        "applicable_entity_types": ["private_limited", "public_limited", "llp", "partnership"],
        "rule": {"type": "annual", "month": 5, "day": 11, "year_offset": 1},
    },
    # ── Other (Professional Tax, Equalisation Levy) ──────────────────────────
    {
        "title": "Professional Tax — Monthly Payment",
        "description": "State professional tax on salaries (where applicable) — due 10th of the following month.",
        "category": DeadlineCategory.OTHER,
        "frequency": DeadlineFrequency.MONTHLY,
        "applicable_entity_types": ["private_limited", "public_limited", "llp", "partnership", "proprietorship"],
        "rule": {"type": "monthly", "due_day": 10},
    },
    {
        "title": "Equalisation Levy — Monthly Deposit",
        "description": "Equalisation levy on specified digital services — deposit by 7th of the following month.",
        "category": DeadlineCategory.OTHER,
        "frequency": DeadlineFrequency.MONTHLY,
        "applicable_entity_types": ["private_limited", "public_limited", "llp"],
        "rule": {"type": "monthly", "due_day": 7},
    },
    {
        "title": "Equalisation Levy — Annual Return (Form 1)",
        "description": "Annual equalisation levy return — due June 30 after FY end.",
        "category": DeadlineCategory.OTHER,
        "frequency": DeadlineFrequency.ANNUAL,
        "applicable_entity_types": ["private_limited", "public_limited", "llp"],
        "rule": {"type": "annual", "month": 6, "day": 30, "year_offset": 1},
    },
]


# Lookup by title — service uses this to find the rule for a given system template.
TEMPLATE_RULES: dict[str, dict] = {t["title"]: t["rule"] for t in DEFAULT_TEMPLATES}


_MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


def parse_fiscal_year(fy: str) -> tuple[int, int]:
    """
    Parse an Indian-style FY label like '2025-26' or '2025-2026' into the
    (start_year, end_year) calendar years (Apr start_year through Mar end_year).
    Raises ValueError on malformed input.
    """
    parts = fy.strip().split("-")
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
        raise ValueError(f"Invalid fiscal year '{fy}' — expected '2025-26' or '2025-2026'")
    start = int(parts[0])
    end_token = parts[1]
    end = int(end_token) if len(end_token) == 4 else (start // 100) * 100 + int(end_token)
    if end != start + 1:
        raise ValueError(f"Fiscal year '{fy}' must span exactly one year (got {start}->{end})")
    return start, end


def _fy_months(start_year: int) -> list[tuple[int, int, str]]:
    """Return the 12 (year, month, month_name) tuples for an Indian FY starting in April."""
    out = []
    for offset in range(12):
        m = 4 + offset  # April is month 4
        y = start_year + (m - 1) // 12
        m = ((m - 1) % 12) + 1
        out.append((y, m, _MONTH_NAMES[m - 1]))
    return out


def expand_rule(rule: dict, fy_start_year: int) -> list[tuple[object, str]]:
    """
    Given a rule and the FY start year, return a list of (due_date, period_label) pairs.

    `due_date` is a datetime.date. `period_label` describes the filing period (e.g.
    "Apr 2025" for monthly returns, or "" for annual).
    """
    from datetime import date

    rtype = rule.get("type")
    if rtype == "monthly":
        due_day = int(rule["due_day"])
        results: list[tuple[object, str]] = []
        for (period_year, period_month, period_name) in _fy_months(fy_start_year):
            # Due on `due_day` of the *next* month.
            due_year = period_year + (1 if period_month == 12 else 0)
            due_month = 1 if period_month == 12 else period_month + 1
            results.append((
                date(due_year, due_month, due_day),
                f"{period_name[:3]} {period_year}",
            ))
        return results

    if rtype == "annual":
        due_year = fy_start_year + int(rule.get("year_offset", 0))
        return [(date(due_year, int(rule["month"]), int(rule["day"])), "")]

    raise ValueError(f"Unknown rule type: {rtype!r}")
