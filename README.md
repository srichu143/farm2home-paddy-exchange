# FARM2HOME — Paddy Exchange

A mobile-friendly prototype for the paddy supply chain in Andhra Pradesh, connecting farmers and FPOs with rice mills, traders, warehouses, quality inspectors and transporters.

## Run locally

No dependencies or build step are required.

```sh
python -m http.server 8000
```

Open http://localhost:8000 from the repository directory. Alternatively, open index.html in a modern browser (serving through HTTP is recommended for browser storage and crypto APIs).

## What is included

- Farmer and FPO intake and crop-lot registration
- Variety, quantity, harvest, price, moisture and grade
- Searchable paddy listings, buyer requirements and deterministic demand matching
- Warehouse capacity and stock location records
- Buyer requests, stock reservation, acceptance, pickup, dispatch, receipt and simulated settlement
- Partner directory, activity timeline and JSON export
- Pilot launch checklist and future retail/milling expansion

## Demo only

All seeded records and asking prices are illustrative. Data is kept in browser localStorage; this version has no backend, real accounts, public farmer intake, live mandi data or payment gateway. Do not enter real sensitive personal information. The workflow is intended for evaluating the product concept, not conducting real transactions.

## Manual smoke test

1. Browse Sona Masuri (120 q available) and request 20 q.
2. Confirm the listing now has 100 q available.
3. Accept the request, assign a transporter, record dispatch, confirm receipt and record simulated settlement.
4. Confirm 20 q is recorded as sold and the sample order totals ₹47,600 at ₹2,380/q.
5. Refresh and verify browser-local data persists.

## Roadmap

Add secure shared database and role-based access, Telugu/English UI, assisted mobile-first farmer onboarding, quality and weighbridge documents, actual mandi benchmarks, server-side inventory reservation, payment reconciliation and operational compliance review before launch.

## Government mandi prices

The Government prices tab shows dated DMI/AGMARKNET observations separately from sample seller listings. The initial snapshot is the five publicly displayed Paddy(Common) records for SPSR Nellore for 21 December 2026 (no record on 22 December at the time checked). Source: https://www.data.gov.in/resource/variety-wise-daily-market-prices-data-commodity (Government Open Data License – India). Check the date, exact variety, grade, market and source before relying on a price.

To enable automated refresh, generate a personal OGD API key in your data.gov.in account and add it as a repository Actions secret named `OGD_API_KEY`. Never commit or share your personal API key. The updater uses the documented variety-wise resource and validates the date, commodity, state, and ordered price ranges. On failures, it preserves the previous snapshot. On every page visit the website checks the public JSON in the repository, with the bundled snapshot as fallback.
