# Cash Survival Days Indicator

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Cash on hand / average daily burn = survival days, with red/amber/green bands. The bands are this tool's own rule of thumb, not a financial standard. **Estimate only — verify with your CA / contract.**

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules (verified 11 Nov 2026)

- Survival days = cash on hand / average daily burn. Daily burn can be entered directly or derived as monthly burn / 30.
- Bands (THIS TOOL'S OWN rule of thumb, not a financial standard): under 30 days = red, 30-89 days = amber, 90+ days = green.
- Cash needed for N days = daily burn x N.

Sources: the division itself is basic arithmetic (same cash/burn construction as the burn-rate/runway formula, indinero.com / founderscpa.com); the band thresholds are labelled as the tool's own choice and verified against no standard.