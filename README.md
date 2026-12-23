# Wave 1 — Everyday Life Apps

44 free, private, offline apps for daily life. Each app is **one standalone HTML file**
in [`apps/`](apps/) — no build step, no account, no tracking, no paid dependency, no CDN.
Open [`index.html`](index.html) to browse/search the catalogue, or open any app file directly
(double-click works: everything runs from `file://`).

**Licence: MIT** — use, copy, modify and share freely.

## What every app gives you

- Real domain logic (not a mockup): a specific **Studio tool** per app (calculators, simulators,
  generators), computed stats, an SVG chart, search + category/status filters + sorting.
- Full CRUD with validation, duplicate, mark-done, **undo**, empty states and error messages.
- **localStorage persistence** with realistic demo data, **JSON export/import**, demo reset, print view.
- Responsive mobile layout, keyboard shortcuts (`/` search, `N` new), ARIA labels, focus rings,
  `prefers-reduced-motion` support, and a distinct visual identity per app.

## Special apps

- **Local Password Vault** — PBKDF2-SHA256 (210k iterations) + AES-256-GCM via WebCrypto.
  Only ciphertext is stored; export/import moves the encrypted blob. No recovery by design.
- **Weather Day Planner** — optional live forecast from the free, key-less
  [Open-Meteo](https://open-meteo.com) API, only when you press the button; manual mode is fully offline.
  Licence caveat: the code is MIT, but Open-Meteo's free API tier is **non-commercial only**
  (data CC BY 4.0) — commercial reuse must use manual mode, a paid plan, or another provider.
- **Focus Timer Log** — a real in-tab countdown.
- Health apps (sleep, mood, medication reminders, hydration) are journals/reminders only —
  **never diagnosis or medical advice**.

## The apps

| # | App | Family | Studio tool |
|---|-----|--------|-------------|
| 1 | [Envelope Budget](apps/01-envelope-budget.html) | Money | 50 / 30 / 20 allocator |
| 2 | [Smart Grocery List](apps/02-smart-grocery.html) | Food | Unit-price duel |
| 3 | [Meal Week Planner](apps/03-meal-week.html) | Food | Portion scaler |
| 4 | [Pantry FEFO](apps/04-pantry-fefo.html) | Food | Waste-risk check |
| 5 | [Recipe Box](apps/05-recipe-box.html) | Food | Evening time budget |
| 6 | [Eisenhower Day](apps/06-eisenhower-day.html) | Productivity | Day capacity check |
| 7 | [Focus Timer Log](apps/07-focus-timer.html) | Productivity | Start a focus block |
| 8 | [Habit Stack](apps/08-habit-stack.html) | Health & habits | Tiny-habit designer |
| 9 | [Sleep Log](apps/09-sleep-log.html) | Health & habits | Sleep-cycle wake planner |
| 10 | [Workout Log](apps/10-workout-log.html) | Sport | 1RM & volume calculator |
| 11 | [Run Pace Studio](apps/11-run-pace.html) | Sport | Split planner |
| 12 | [Hydration Tracker](apps/12-hydration.html) | Health & habits | Personal goal estimator |
| 13 | [Medication Reminders](apps/13-med-reminders.html) | Health & habits | Refill date calculator |
| 14 | [Mood & Energy Journal](apps/14-mood-energy.html) | Health & habits | Pattern spotter |
| 15 | [Home Maintenance](apps/15-home-maintenance.html) | Home | Annualised cost |
| 16 | [Cleaning Rota](apps/16-cleaning-rota.html) | Home | Fair rota generator |
| 17 | [Energy Bill Estimator](apps/17-energy-bill.html) | Home & energy | Appliance cost calculator |
| 18 | [Carbon Footprint](apps/18-carbon-footprint.html) | Home & energy | Trip emissions comparator |
| 19 | [Commute Comparator](apps/19-commute-compare.html) | Transport | True cost of a commute |
| 20 | [Fuel & EV Trip](apps/20-fuel-ev-trip.html) | Transport | Cost per 100 km |
| 21 | [Family Planner](apps/21-family-planner.html) | Family | Cost per person splitter |
| 22 | [Pocket Money Ledger](apps/22-pocket-money.html) | Family | Goal countdown |
| 23 | [Documents & Renewals](apps/23-documents-renewals.html) | Documents | Renewal lead-time planner |
| 24 | [Local Password Vault](apps/24-password-vault.html) | Security | Password generator |
| 25 | [Weather Day Planner](apps/25-weather-planner.html) | Weather | Forecast & outing score |
| 26 | [Packing List Generator](apps/26-packing-list.html) | Travel | Quantity calculator |
| 27 | [Gift Planner](apps/27-gift-planner.html) | Family | Yearly gift budget |
| 28 | [Subscription Tracker](apps/28-subscriptions.html) | Money | Cost-per-use check |
| 29 | [Savings Goals](apps/29-savings-goals.html) | Money | Compound growth projector |
| 30 | [Debt Payoff Planner](apps/30-debt-payoff.html) | Money | Payoff simulator |
| 31 | [Rent & Bills Split](apps/31-rent-split.html) | Money | Proportional rent split |
| 32 | [Plant Care](apps/32-plant-care.html) | Home | Watering adjuster |
| 33 | [Pet Care Log](apps/33-pet-care.html) | Family | Food portion estimator |
| 34 | [Car Maintenance](apps/34-car-maintenance.html) | Transport | Next service countdown |
| 35 | [Bike Care](apps/35-bike-care.html) | Transport | Chain wear planner |
| 36 | [Capsule Wardrobe](apps/36-wardrobe-capsule.html) | Home | Outfit combination counter |
| 37 | [Reading Tracker](apps/37-reading-tracker.html) | Learning | Finish-date forecaster |
| 38 | [Flashcards SRS](apps/38-flashcards-srs.html) | Learning | SM-2 review grader |
| 39 | [Screen Time Budget](apps/39-screen-time.html) | Digital life | Reclaimed-time calculator |
| 40 | [Emergency Kit & Home Inventory](apps/40-emergency-kit.html) | Home | 72-hour readiness score |
| 41 | [Moving Planner](apps/41-moving-planner.html) | Home | Box estimator |
| 42 | [Appointment Prep](apps/42-appointment-prep.html) | Productivity | Leave-home calculator |
| 43 | [Study Planner](apps/43-study-planner.html) | Learning | Weekly load balancer |
| 44 | [168-Hour Time Budget](apps/44-time-budget.html) | Productivity | Where did the week go? |

## Run the tests

```bash
node tools/test_apps.mjs   # extracts each app's core logic and tests it
python3 tools/generate.py  # regenerate all apps + catalogue + manifest
```

Tests cover, per app: seed/demo integrity, validation, add/update/delete/duplicate/toggle,
undo, persistence round-trip through a storage shim, search/filter/sort, stats, chart data,
the Studio tool formula, and JSON export/import. The vault is tested with real WebCrypto
encrypt/decrypt, wrong-password rejection, generator and strength scoring.
See `TEST_REPORT.md` for the latest run.

## Honest limits

- Data lives in one browser profile (`localStorage`): clearing site data erases it — export JSON backups.
- No sync, no multi-user, no notifications when the tab is closed (a static file cannot do those).
- Estimates (carbon, energy, portions, compound growth…) show their factors and are guides, not advice.
- The vault protects data at rest; an unlocked device or a weak master password remains attackable.

## Structure

```
index.html          searchable catalogue
apps/               the standalone apps (01-*.html …)
manifest.json       machine-readable catalogue
contact-sheet.svg   identity previews
tools/              generator + app definitions + tests (MIT)
TEST_REPORT.md      latest automated test run
```
