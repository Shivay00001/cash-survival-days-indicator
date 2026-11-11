#!/usr/bin/env python3
"""Sim tests for Cash Survival Days Indicator (no server, no LLM).

Run: python3 test_sim.py
"""
import sys

import survival_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():

    # acceptance: 9L cash / 10k per day = 90 days, green
    r = survival_engine.build(survival_engine.parse_inputs({"cash_on_hand": 900000, "daily_burn": 10000}))
    check("days 90", r["survival_days"] == 90.0, str(r["survival_days"]))
    check("band green", r["band"] == "green")
    check("cash 30d 300000", r["cash_needed_30d"] == 300000)
    check("cash 90d 900000", r["cash_needed_90d"] == 900000)
    # monthly burn 3L -> daily 10k -> same 90 days
    r = survival_engine.build(survival_engine.parse_inputs({"cash_on_hand": 900000, "monthly_burn": 300000}))
    check("monthly/30 days 90", r["survival_days"] == 90.0)
    check("burn source monthly", r["inputs"]["burn_source"] == "monthly_burn / 30")
    # 20 days -> red
    r = survival_engine.build(survival_engine.parse_inputs({"cash_on_hand": 200000, "daily_burn": 10000}))
    check("20d red", r["survival_days"] == 20.0 and r["band"] == "red")
    # 29.9 days red boundary, 30 amber boundary, 89.9 amber, 90 green
    for cash, band in [(299000, "red"), (300000, "amber"), (899000, "amber"), (900000, "green")]:
        r = survival_engine.build(survival_engine.parse_inputs({"cash_on_hand": cash, "daily_burn": 10000}))
        check("band %s at %s" % (band, cash), r["band"] == band, r["band"])
    # zero burn -> unlimited, green
    r = survival_engine.build(survival_engine.parse_inputs({"cash_on_hand": 100000, "daily_burn": 0}))
    check("zero burn unlimited", r["survival_days"] is None and r["band"] == "green")
    # zero cash -> 0 days red
    r = survival_engine.build(survival_engine.parse_inputs({"cash_on_hand": 0, "daily_burn": 5000}))
    check("zero cash 0d red", r["survival_days"] == 0.0 and r["band"] == "red")
    # validation
    for bad, why in [
            ({"cash_on_hand": -1, "daily_burn": 100}, "negative cash"),
            ({"cash_on_hand": 100, "daily_burn": -5}, "negative burn"),
            ({"cash_on_hand": 100}, "no burn given"),
            ("not a dict", "non-dict"),
    ]:
        try:
            survival_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    r = survival_engine.build(survival_engine.parse_inputs({"cash_on_hand": 900000, "daily_burn": 10000}))
    md = survival_engine.export_text(r, "md")
    check("export md has GREEN", "GREEN" in md, md[:200])
    check("export txt has rule-of-thumb", "rule of thumb" in survival_engine.export_text(r, "txt"))

    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
