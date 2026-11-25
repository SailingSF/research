# CLAUDE.md

## What this is
Research + charts for a goodatinvesting.com post: **"What does one GPU earn?"** Per-GPU rent, resale value, payback and
margin vs. the cost of debt, then CoreWeave as the test case: why its contracts earn so little, how long its chips last,
and whether the contracts plus the chips' second life carry its debt. Split out of `../gpu_bonds` (its notebook 10);
this folder is self-contained and reads nothing from other projects.

## Audience and tone
Technical readers who understand AI/tech but are **not** finance pros.
- Explain the finance (margin, IRR, coverage, discounting, recourse) in plain language; don't explain GPUs or AI.
- Dry, skeptical, willing to say the quiet part out loud. Jokes are a garnish, not a substitute for sourced numbers.

## Layout
- `gpu_unit_economics.ipynb` is the analysis, edited directly (no generator script). One reasoning thread:
  - **Opening cell:** the question; a numbered **Short answer** citing the § and chart for each point; a roadmap table; inputs and outputs.
  - **Each section:** heading phrased as a question; why we're asking, then the method; code, then the chart inline; **What this shows**, naming the chart file; **Next**.
  - **End:** findings by section, caveats, open items.
- When a later section revises an earlier one, say so where the earlier claim is made.
- `pull.py` refreshes every external feed (Ornn, GetDeploying, SEC XBRL for CRWV/EQIX/DLR, FRED SOFR, Yahoo CRWV) and merges into the caches. Ornn's free endpoint serves only ~3 months, so the cache is the record: never overwrite it.
- Hand-entered inputs, each with an as-of date and source URL: `data/inputs.csv` (CoreWeave filings/calls and model assumptions, read with `v('key')`), `data/gpu_units.csv`, `data/gpu_rent_history.csv`, `data/gpu_lifespans.csv`, `data/customers.csv`, `data/fleet.csv`, `data/crwv_debt.csv`. Don't hardcode these numbers in cells.
- `data/crwv_debt.csv` splits debt by `kind`: contract-repaid loans (DDTLs, vendor financing) vs. `holding-company bullet` (notes, convertibles, revolver). §6 and §8–9 use the split so the bonds are counted once; §4–5 use all debt.
- Every chart in `charts/` is saved by exactly one section. Headline numbers go to `data/gpu_economics.csv`.
- `common.py` holds the chart style only.

## Environment
- Python venv `~/.venvs/research`. Refresh: `~/.venvs/research/bin/python pull.py`. Run: `~/.venvs/research/bin/jupyter execute --inplace gpu_unit_economics.ipynb`.
- EDGAR requests need a contact User-Agent: set `SEC_USER_AGENT` in `.env` (gitignored). `pull.py` loads `.env` itself (no python-dotenv); FRED uses the public CSV, so no key is needed. Never hardcode keys or print them into outputs.
- Digital Realty's XBRL since Q2 2026 is under its operating partnership's CIK (1494877).

## Updating for a new quarter
Add the quarter's rows to `data/inputs.csv` (revenue, Adjusted EBITDA, interest, capitalized interest, debt principal, gross PP&E, active power, RPO and its timing, shares), update `fleet.csv` and `crwv_debt.csv` from the 10-Q, then move the quarter keys in the notebook (`_q3` → next) and re-check every number in the prose against the outputs.
