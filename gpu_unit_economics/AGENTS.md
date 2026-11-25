# AGENTS.md

## What this is
Research + charts for a goodatinvesting.com post: **"The unit economics of AI chips"** (working title; evolved from *"What does one GPU earn?"*).

The post starts from the hardware itself—what an AI chip costs, what useful work it produces (`tokens/sec` and `FLOPs/sec`), what it rents and resells for, how fast it pays back, and when power-constrained math forces retirement—then compares **Nvidia vs. AMD vs. custom ASICs (Google TPUs, AWS Trainium)** on capex, efficiency, and **fungibility**, and finishes with **CoreWeave** as the leveraged neocloud capstone (and **Anthropic** as the multi-chip buyer reference).

Originally split out of `../gpu_bonds` (its notebook 10). Existing CoreWeave + Nvidia rent/resale analysis lives in `gpu_unit_economics.ipynb` (§1–§9); we may also pull sourced customer/deal data from `../anthropic_ipo` (e.g. `data/compute_capacity.csv`, `07_chip_mix.ipynb`, `05_token_economics.ipynb`) when comparing rented GPUs against leased/owned TPUs and Trainium—always copying or citing provenance and as-of dates explicitly.

## Audience and tone
Technical readers who understand AI/tech and hardware deeply, but are **not** finance pros.
- Explain the finance (margin, IRR, coverage, discounting, recourse, collateral/LTV, depreciation drag) in plain language; don't explain GPUs, CUDA, HBM, or transformers.
- Dry, skeptical, willing to say the quiet part out loud. Jokes are a garnish, not a substitute for sourced numbers.
- Separate spec-sheet marketing from measured real-world throughput (MFU, latency-constrained `tokens/sec`) and actual executed prices.

---

## Research plan & post arc

### Editorial structure (Hardware-first, CoreWeave as capstone)
1. **Baseline single-GPU unit economics (done in `gpu_unit_economics.ipynb` §1–§3, to expand):** Rent history, new vs. used resale, running costs, and payback—expanded from 8-GPU air-cooled HGX boxes to include liquid-cooled rack-scale systems (`GB200`/`GB300 NVL72`), spares, and failure overhead.
2. **Breaking every chip down to `tokens/sec` and `FLOPs/sec` (Track 3):** Normalize Nvidia, AMD, TPU, and Trainium to real useful work (`$/M tokens`, `$/effective PFLOP-hr`, `tokens/sec per MW`), derive equilibrium rent decay from first principles, and compute the economic retirement crossover (when ripping out a working chip beats keeping it plugged into a scarce MW).
3. **Nvidia vs. AMD vs. custom ASICs — the "Nvidia tax" & fungibility test (Tracks 1 & 2):**
   - Compare capex/MW, rent/MW, payback, and depreciation drag when you strip out Nvidia's ~70–75% gross margin (TPUs/Trainium) vs. buying cheaper rival GPUs (AMD MI300X/MI325X/MI355X).
   - **Test the fungibility thesis** empirically (today) and form an explicit opinion on whether Nvidia stays more fungible (tomorrow).
4. **CoreWeave as the leveraged real-world capstone (distilled from `gpu_unit_economics.ipynb` §4–§9):** What happens when you finance Nvidia GPUs with $47.5B of debt—margin vs. cost of debt, contract timing, second-life exposure, and whether rival ASICs + NVL72 lock-in cap that second life. Pull Anthropic's ~15.6 GW multi-chip fleet (`../anthropic_ipo`) as the buyer-side contrast.

### Track 1 — Competing architectures: landlord, buyer, and lender economics
- **AMD Instinct (`MI300X`, `MI325X`, `MI355X`, plus `MI250` for aging):**
  - Pull and analyze weekly rents and provider counts already cached in `data/gpu_prices/getdeploying_weekly.csv` (early check: Nov 2025 → Nov 2026, `H100` on-demand +31% to $3.91 across 46 providers and `B200` +55% to $8.50 across 25 providers, while `MI300X` was flat at $2.99 across 7 providers and `MI325X` sits at $3.17 across 3 providers).
  - Gather new/server capex, system power draw, and used/broker quotes (or confirm absence of a used market).
  - Compute per-GPU and per-MW payback at 90% and 60% utilization vs. H100/H200/B200: does a cheaper AMD box actually earn higher landlord IRR, or do lower rent/utilization and missing debt financing erase the hardware discount?
- **Google TPUs (`v5p`, `v6e`, `v7 Ironwood`) & AWS Trainium (`Trainium2`, `Trainium3`):**
  - Estimate BOM / all-in system cost per MW (from SemiAnalysis, Broadcom/Google/AWS disclosures, and `../anthropic_ipo/data/compute_capacity.csv` where leased/owned ASIC deals land around ~$4–11M/MW-yr before power/buildings vs. ~$16–40M/MW-yr for rented Nvidia GPUs).
  - Quantify the **Nvidia margin effect**: how much of a neocloud's capex/MW and depreciation drag is Nvidia's ~70–75% gross margin, and how much lower a hyperscaler's break-even `$/token` is in a 2029–2031 glut.
  - Assess how hyperscaler ASIC supply caps the second-life rent of paid-off Nvidia fleets.

### Track 2 — Rack-scale hardware shift & the fungibility test
- **Air-cooled 8-GPU HGX vs. liquid-cooled 72-GPU NVL72 (`GB200`/`GB300`):**
  - Model true rack-scale capex/MW (compute trays, Grace CPUs, NVLink switch trays, CDUs/manifolds, liquid-cooled colo rent, PUE ~1.1–1.2 vs. 1.3). Check whether this explains CoreWeave's Q3 jump from $26.5M/MW to $31.8M/MW.
  - Incorporate real-world fleet overhead missing from single-GPU math: failure rates (e.g., Meta Llama 3 16k-GPU reliability data, NVL72 rack-level failure domains), spare-node ratios (5–10%), and maintenance capex.
- **Fungibility test — is Nvidia actually more fungible, and will that continue?**
  - *Empirical test today* (measure, don't assume):
    1. **Rental market breadth:** provider count and spot/reserved liquidity on GetDeploying & Ornn (Nvidia vs. AMD vs. Gaudi vs. cloud-only ASICs).
    2. **Secondary hardware liquidity:** number of brokers quoting used parts, bid-ask dispersion, and recovery % of all-in system cost.
    3. **Financeability / collateral terms:** how debt markets price each architecture (CoreWeave DDTL advance rates/spreads on Nvidia vs. AMD financing terms vs. Broadcom/supplier-guaranteed TPU SPVs vs. hyperscaler balance sheets).
    4. **Customer portability:** how many distinct buyers can absorb a cluster when an anchor contract expires.
  - *Forward-looking opinion (will Nvidia stay more fungible?)* — explicitly weigh both sides and take a clear view:
    - **Forces eroding Nvidia's fungibility:** (a) physical/facility lock-in of 120–140 kW liquid-cooled NVL72 racks (far fewer tier-2 datacenters can take a used NVL72 rack than an 8-GPU H100 server); (b) software portability layers (`PyTorch`, `JAX`, `vLLM`, `SGLang`, `Triton`) reducing CUDA switching costs for inference; (c) externalized ASIC ecosystems (Google/Broadcom TPU deals with Anthropic et al.) expanding the buyer pool for non-Nvidia silicon.
    - **Forces preserving Nvidia's fungibility:** broad enterprise/startup/neocloud demand for second-life inference, CUDA/NCCL/TensorRT ecosystem inertia, and established lender/collateral underwriting.

### Track 3 — Breaking every chip down to `tokens/sec` and `FLOPs/sec`
- Build a unified chip-economics table (`data/chip_benchmarks.csv`, every figure sourced with workload, precision, batch/latency conditions, and as-of date) across `A100`, `H100`, `H200`, `B200`, `GB200`/`GB300 NVL72`, `MI300X`, `MI325X`, `MI355X`, `TPU v5p/v6e/Ironwood`, and `Trainium2/3`:
  - **Training (`FLOPs/sec`):** peak vs. realistic **effective FLOPs/sec** (spec TFLOPs × realistic MFU at BF16/FP8/FP4), effective `PFLOP-hr per $` (capex & rental), and `effective TFLOPs per MW`.
  - **Inference (`tokens/sec`):** measured throughput at fixed model(s) and interactivity/latency targets (e.g. InferenceMAX, Artificial Analysis, MLPerf, SemiAnalysis), `$/M tokens` (at rental price and at TCO), `tokens/sec per MW`, and HBM capacity/bandwidth ceilings (to show where inference is memory-bandwidth-bound vs. compute-bound).
- **First-principles rent decay & retirement crossover:**
  - Compute **throughput-parity rent** for every older/rival chip relative to a frontier chip (adjusting for power + colo per token) and compare against observed Ornn/GetDeploying prices to isolate shortage distortions (e.g., H200's 2.1× rent premium over H100).
  - Formalize the **power-slot retirement rule**: a chip is retired not when it breaks, but when `(new chip net cash/MW − annualized capex/MW) > old chip net cash/MW` (or when old-chip power+colo per token exceeds new-chip all-in cost per token). Test whether faster annual cadences (Hopper → Blackwell → Rubin) shorten the 8.3-year historical life from §7.

### Track 4 — Closing baseline data gaps & non-CoreWeave checks
- [ ] **Multi-year old-chip rent history & AWS P3 status:** verify whether AWS still runs V100s (>9 yrs) and collect multi-year A100/V100 rental history (2022–2026) to test second-life rent across a full cycle, not just one shortage year.
- [ ] **Refresh & expand `data/gpu_units.csv`:** update Jun–Sep 2026 dealer quotes; add `B300`, `GB200`/`GB300 NVL72`, `MI300X`/`MI325X`/`MI355X`, and `TPU`/`Trainium` system cost & power estimates.
- [ ] **Non-CoreWeave sanity checks:** collect at least one distressed/auction GPU liquidation comp (if available) plus a compact comp table of peer neoclouds (e.g. Nebius, IREN) and hyperscaler server depreciation lives (MSFT, META, GOOGL, AMZN 5–6 yr schedules).
- [ ] **Carryover CoreWeave items:** track Q4 equipment/MW ($26.5M vs. $31.8M), DDTL 5.5 credit terms, and 2027 renewal pricing against management's ~$5.05/GPU-hr implied plan.

---

## Layout and conventions
- **Existing baseline:** `gpu_unit_economics.ipynb` holds the original §1–§9 analysis (Nvidia rents/resale/payback + CoreWeave deep dive) and saves the 9 current charts plus `data/gpu_economics.csv`. Keep it intact as we build out the new tracks.
- **Modular expansion (build status):** focused numbered notebooks—one analytical subject each—feeding a single post-thread notebook (`research.ipynb`) once the final outline is locked:
  - `01_nvidia_and_rack_scale.ipynb` — **DONE** (verified HGX vs. NVL72 capex/MW, liquid colo & Meta Prometheus 13% spare-GPU tax, GB300 payback bridge, and bottom-up verification matching SemiAnalysis TCO within +5.2% & CoreWeave Q3 10-Q; outputs `data/01_unit_economics_verified.csv` + `charts/01_*.png`)
  - `02_tokens_and_flops.ipynb` — **DONE** (16-chip dense FLOPs & HBM bandwidth/MW, MFU-adjusted training `$/effective PFLOP-hr`, MLPerf & SemiAnalysis InferenceX measured `tokens/sec` & `$/M tokens`, throughput-parity rents, and economic retirement crossover; outputs `data/02_tokens_and_flops.csv` + `charts/02_*.png`)
  - `03_architectures_and_fungibility.ipynb` — **NEXT** (AMD + TPUs/Trainium landlord/buyer/lender economics, Nvidia margin tax, empirical fungibility test & forward-looking view)
  - `04_coreweave_capstone.ipynb` — **PENDING** (distilled from `gpu_unit_economics.ipynb` §4–§9 + Anthropic multi-chip buyer contrast)
- Edit notebooks directly (no generator script). Every analysis notebook follows one reasoning thread:
  - **Opening cell:** the question; a numbered **Short answer** citing the § and chart for each point; a roadmap table (§ / question / chart); inputs and outputs.
  - **Each section:** heading phrased as a question; why we're asking, then the method in plain language; code, then the chart inline; **What this shows**, naming the chart file; **Next**.
  - **End:** findings by section, caveats, open items.
- When a later section or notebook revises an earlier result, say so where the earlier claim is made.
- `pull.py` refreshes every external feed (Ornn, GetDeploying, SEC XBRL for CRWV/EQIX/DLR, FRED SOFR, Yahoo CRWV) and merges into the caches. Ornn's free endpoint serves only ~3 months, so the cache is the record: never overwrite it.
- Hand-entered inputs, each with an as-of date, source URL, and reliability/notes: `data/inputs.csv` (CoreWeave filings/calls and model assumptions, read with `v('key')`), `data/gpu_units.csv`, `data/gpu_rent_history.csv`, `data/gpu_lifespans.csv`, `data/customers.csv`, `data/fleet.csv`, `data/crwv_debt.csv`—plus new CSVs (`data/chip_benchmarks.csv`, `data/fungibility.csv`, etc.) as Tracks 1–4 are researched. Don't hardcode sourced figures in cells.
- `data/crwv_debt.csv` splits debt by `kind`: contract-repaid loans (DDTLs, vendor financing) vs. `holding-company bullet` (notes, convertibles, revolver). §6 and §8–9 use the split so the bonds are counted once; §4–5 use all debt.
- Every chart in `charts/` is saved by exactly one notebook/section. Headline numbers go to CSV handoffs (`data/gpu_economics.csv`, etc.).
- `common.py` holds the chart style only.

## Environment
- Python venv `~/.venvs/research`. Refresh: `~/.venvs/research/bin/python pull.py`. Run: `~/.venvs/research/bin/jupyter execute --inplace <nb>.ipynb`.
- EDGAR requests need a contact User-Agent: set `SEC_USER_AGENT` in `.env` (gitignored). `pull.py` loads `.env` itself (no python-dotenv); FRED uses the public CSV, so no key is needed. Never hardcode keys or print them into outputs.
- Digital Realty's XBRL since Q2 2026 is under its operating partnership's CIK (1494877).

## Updating for a new quarter
Add the quarter's rows to `data/inputs.csv` (revenue, Adjusted EBITDA, interest, capitalized interest, debt principal, gross PP&E, active power, RPO and its timing, shares), update `fleet.csv` and `crwv_debt.csv` from the 10-Q, then move the quarter keys in the notebook (`_q3` → next) and re-check every number in the prose against the outputs.
