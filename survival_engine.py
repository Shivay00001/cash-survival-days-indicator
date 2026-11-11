#!/usr/bin/env python3
"""Cash Survival Days Indicator — item #258.

Formula: survival days = cash on hand / average daily burn.
Daily burn is a user input (or monthly burn / 30). The red/amber/green
bands below are THIS TOOL'S OWN rule of thumb, not a financial
standard: <30 days red, 30-89 amber, >=90 green. No authority sets
these thresholds; treat them as a prompt to act, not a verdict.
Estimates only — not financial advice.
"""

def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n

def _inr(n):
    return "{:,.2f}".format(n)

def _opt_num(payload, field, default, minimum=None, maximum=None):
    v = payload.get(field, None)
    if v is None or v == "":
        return default
    return _num(v, field, minimum=minimum, maximum=maximum)

BANDS = [(30, "red", "Less than 30 days — urgent: cut burn or raise cash now."),
         (90, "amber", "30-89 days — tight: plan cash action within weeks."),
         (float("inf"), "green", "90+ days — comfortable buffer at current burn.")]

def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    cash = _num(payload.get("cash_on_hand"), "cash_on_hand", minimum=0)
    daily = payload.get("daily_burn", None)
    monthly = payload.get("monthly_burn", None)
    if (daily in (None, "")) and (monthly in (None, "")):
        raise ValueError("give daily_burn or monthly_burn (monthly is divided by 30)")
    if daily not in (None, ""):
        db = _num(daily, "daily_burn", minimum=0)
        source = "daily_burn"
    else:
        db = round(_num(monthly, "monthly_burn", minimum=0) / 30.0, 2)
        source = "monthly_burn / 30"
    return {"cash_on_hand": cash, "daily_burn": db, "burn_source": source}

def build(inp):
    cash, db = inp["cash_on_hand"], inp["daily_burn"]
    if db > 0:
        days = round(cash / db, 1) if cash > 0 else 0.0
    else:
        days = None
    if days is None:
        band, msg = "green", "No daily burn — cash is not depleting."
    else:
        for limit, b, m in BANDS:
            if days < limit:
                band, msg = b, m
                break
    days_txt = ("%.1f days" % days) if days is not None else "unlimited (no burn)"
    return {
        "title": "Cash survival — %s at Rs %s/day burn" % (days_txt, _inr(db)),
        "inputs": {"cash_on_hand": cash, "daily_burn": db, "burn_source": inp["burn_source"]},
        "cash_on_hand": cash, "daily_burn": db, "survival_days": days,
        "band": band, "band_message": msg,
        "cash_needed_30d": round(db * 30, 2), "cash_needed_90d": round(db * 90, 2),
        "breakdown": [
            "Cash on hand: Rs %s" % _inr(cash),
            "Average daily burn: Rs %s (from %s)" % (_inr(db), inp["burn_source"]),
            "Survival days (cash / daily burn): %s" % days_txt,
            "Band: %s — %s" % (band.upper(), msg),
            "Cash needed for 30 days at this burn: Rs %s" % _inr(db * 30),
            "Cash needed for 90 days at this burn: Rs %s" % _inr(db * 90),
        ],
        "footnotes": [
            "Bands are this tool's own rule of thumb (<30 red, 30-89 amber, 90+ green) — not a financial standard.",
            "Assumes burn stays constant; a single big payment can cut survival days sharply.",
            "Estimate only — not financial advice.",
        ],
    }

def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"]); lines.append("")
        lines.append("**Survival days:** %s" % (result["survival_days"] if result["survival_days"] is not None else "unlimited"))
        lines.append("**Band:** %s" % result["band"].upper())
        lines.append("")
        lines.append("## Breakdown")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Survival days: %s" % (result["survival_days"] if result["survival_days"] is not None else "unlimited"))
        lines.append("Band: %s" % result["band"].upper())
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
