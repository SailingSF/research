# AGENTS.md

## What this is
Research + charts for a goodatinvesting.com post: **"The unit economics of AI chips"** (working title; evolved from *"What does one GPU earn?"*).

The post follows a **hardware-first** arc: start from the silicon and the rack—what an AI chip costs, what useful work it produces (`tokens/sec` and `FLOPs/sec`), what it rents and resells for, how fast it pays back, and when power-constrained math forces retirement—then compare **Nvidia vs. AMD vs. custom ASICs (Google TPUs, AWS Trainium)** on capex, the "Nvidia margin tax," and **fungibility**, and finish with **CoreWeave** as the leveraged neocloud capstone (contrasted with **Anthropic** as the multi-chip buyer reference).

Originally split out of `../gpu_bonds` (its notebook 10). Existing CoreWeave + Nvidia rent/resale analysis lives in `gpu_unit_economics.ipynb` (§1–§9); keep it intact as the baseline. We also pull sourced buyer/deal data from `../anthropic_ipo` (e.g. `data/compute_capacity.csv`, `07_chip_mix.ipynb`, `05_token_economics.ipynb`) when comparing rented GPUs against leased/owned TPUs and Trainium—always citing provenance and as-of dates explicitly.

## Audience and tone
Readers who are smart and curious about AI/investing, including technical readers, but **not** necessarily deep in chip hardware or finance.
- Explain both the finance (margin, IRR, debt amortization, coverage, recourse, collateral/LTV, depreciation drag) and non-obvious hardware/datacenter mechanics (MFU, HBM bandwidth vs. compute, PUE, direct-to-chip liquid cooling) in plain English—clear enough for an average reader without dumbing down the math.
- Dry, skeptical, willing to say the quiet part out loud. Jokes are a garnish, not a substitute for sourced numbers.
- Separate spec-sheet marketing from measured real-world throughput (MFU, latency-constrained `tokens/sec`) and actual executed prices.

---

## Research plan & 4-step post arc

The research plan maps **1-to-1** to four modular notebooks (`01`–`04`), which will feed a single post-thread notebook (`research.ipynb`) once the final outline is locked.

### Step 1 (`01_nvidia_and_rack_scale.ipynb`) — Baseline single-GPU & liquid-cooled rack-scale economics — **DONE**
- **Scope:** Establish and verify single-GPU and rack-scale unit economics across air-cooled 8-GPU HGX boxes (`A100`, `H100`, `H200`, `B200`, `B300`) and liquid-cooled 72-GPU rack-scale systems (`GB200`/`GB300 NVL72`).
- **Completed deliverables:**
  - All-in deployed capex per GPU and per MW IT (`$29.5M–$44.0M/MW`), explaining CoreWeave's Q3 equipment/MW jump toward `$31.8M/MW` (`charts/01_capex_per_mw.png`).
  - True running-cost anatomy: air vs. direct-to-chip liquid colocation (`$172.50` vs. `$220/kW-mo`), PUE (`1.30` vs. `1.15`), cluster failure rates (Meta Llama 3 16k-GPU MTBF), and the **spare-GPU tax** (`4%` HGX vs. Meta Prometheus `13%` NVL72 = `+14.9%` extra hardware & opex per billable GPU) (`charts/01_running_cost_anatomy.png`).
  - Honest 2026 take-or-pay payback bridge for `GB300 NVL72` incorporating `8.7%` debt interest and bulk-discount sensitivity (`charts/01_payback_bridge.png`).
  - Plain-English bottom-up TCO verification matching SemiAnalysis InferenceX hyperscaler owned TCO within `+5.2%` average (`0%`–`+2.5%` on H100/B200/GB200), plus a 5-step `B200` cost waterfall bridging hyperscaler (`$1.72/hr`) to neocloud break-even (`$2.91/hr`) (`charts/01_tco_verification.png`).
  - Outputs: `data/rack_economics.csv`, `data/reliability_overhead.csv`, `data/01_unit_economics_verified.csv`.

### Step 2 (`02_tokens_and_flops.ipynb`) — Breaking every chip down to `tokens/sec` and `FLOPs/sec` — **DONE**
- **Scope:** Normalize 16 chips across `NVIDIA`, `AMD`, `Google TPU`, and `AWS Trainium` to real useful work (`FLOPs/sec` and `tokens/sec`), derive first-principles equilibrium rents, and formalize the power-slot retirement rule.
- **Completed deliverables:**
  - Dense spec normalization per MW (`TFLOPs/MW` and `HBM PB/s per MW`) stripped of 2:4 marketing sparsity (`charts/02_chip_specs_per_mw.png`).
  - Training economics: MFU-adjusted effective `PFLOP-hr` and `$/effective PFLOP-hr` across owned TCO and market rents (`charts/02_training_flops_cost.png`).
  - Inference economics: measured `tokens/sec` and `$/M tokens` across MLPerf Inference v5.1/v6.0 (`Llama 2 70B`, `DeepSeek-R1 671B`) and SemiAnalysis InferenceX iso-interactivity benchmarks (`B200` vs. `MI355X`, `TPU v7 Ironwood` vs. `B200`/`B300`), highlighting memory-bandwidth vs. compute ceilings and latency-tail divergence (`charts/02_inference_tokens_cost.png`).
  - Throughput-parity rents vs. observed Ornn/GetDeploying prices to isolate shortage distortions (`H200` 2.1× rent premium over `H100`, `MI325X`/`MI355X` ecosystem discounts) (`charts/02_parity_rent.png`).
  - First-principles economic retirement crossover: cash-cost floor and power-slot opportunity-cost replacement rule under faster generational cadences (`charts/02_retirement_crossover.png`).
  - Outputs: `data/chip_benchmarks.csv`, `data/inference_measured.csv`, `data/02_tokens_and_flops.csv`.

### Step 3 (`03_architectures_and_fungibility.ipynb`) — Competing architectures, the "Nvidia tax," and the fungibility test — **DONE**
- **Scope:** Compare **Nvidia vs. AMD vs. custom ASICs (Google TPUs, AWS Trainium)** through the landlord, buyer, and lender lenses, quantify the "Nvidia margin tax," and run an empirical + forward-looking **fungibility test**.
- **Completed deliverables:**
  1. **AMD Instinct landlord economics & the cheap-chip trap (`charts/03_amd_landlord_economics.png`):** 55-week `GetDeploying` trajectories (Nov 2025 → Nov 2026: `H100` +31%, `H200` +38%, `B200` +55% vs. `MI300X` −0.2% flat at `$2.99`, `MI325X` `$3.17` < `H100`) and Step 1-consistent 6-yr neocloud IRR & debt payback (`MI300X` `-13.7%` IRR, `MI325X` `-9.2%` IRR at SemiAnalysis retail; `MI355X` `+10.8%` at 85% util flipping to `-4.7%` at 65% util vs. `B200` `+21.5%` / `+7.3%`).
  2. **The "Nvidia tax" & 2030 ASIC token-price floor (`charts/03_nvidia_margin_tax.png`):** Decomposed deployed capex/MW using audited SEC Q3 2026/FY27 gross margins (`NVDA 74.8%`, `AMD 53.9%`, `AVGO 69.1%`) and Epoch AI/SemiAnalysis BOMs (`$18.8M–$25.9M/MW` Nvidia margin = `58–64%` of capex vs. `$18.6M/MW` internal `TPU v7` / `$14.7M/MW` `Trainium2`); proved Google's `$0.031/M` `TPU v7` floor (`3.0×` below neocloud `B200` break-even) caps a *paid-off* `B200` at `$0.98–$1.15/hr` gross (`$0.19–$0.36/hr` net after `$0.79/hr` opex), anchored to Anthropic's ~15.6 GW multi-chip fleet (`../anthropic_ipo/data/compute_capacity.csv`).
  3. **Empirical 4-axis fungibility test (`charts/03_fungibility_empirical.png`):** Measured rental breadth (`46 OD/13 spot` `H100` vs. `3–7 OD/0–2 spot` AMD vs. `2–5 OD/0–1 spot` `NVL72`), secondary broker depth (`4/4` brokers & `75–85%` 24-mo retention on `H100` vs. `2/4` "thin/volatile" on `MI300X` & `0` on `NVL72`/ASICs), debt collateral, and portability (`Nvidia HGX` `9.1/10`, `Nvidia NVL72` `4.8/10`, `AMD` `3.8/10`, `Google TPU` `2.4/10`, `AWS Trainium` `1.1/10`).
  4. **Collateral & vendor backstops (`charts/03_collateral_and_backstops.png`):** Audited 10 disclosed 2025–2026 financing deals—including the record `$44B` SpaceX–Apollo/Goldman Vera Rubin securitization (`Saturn Funding Trust`, Nov 20 2026, `7.67%–8.26%` `A3/A-` notes rated by Moody's on SpaceX single-obligor credit with `5%/qtr` full amortization), `$63B` Broadcom RVG TPU SPV, `$8.5B` CoreWeave Meta SPV, `$6.3B` Nvidia backstop, `$2.6B` CoreWeave `DDTL 5.5` 2-yr unbacked re-lease tail, `$300M` AMD Crusoe rent-back, `160M` OpenAI warrants, `$5B` Anthropic equity, and terminated Fermi/TensorWave support.
  5. **The credit-market verdict: why `A`-rated GPU & AI SPV bonds yield like junk (`charts/03_credit_market_verdict.png`):** Benchmarked Nov 2026 FRED ICE BofA indices (`Single-A` `81 bp / 5.67%`, `BB` `225 bp / 6.98%`, `Broad HY` `372 bp / 8.44%`) against parent corporate bonds and their IG-rated AI SPVs (`SpaceX Saturn A-3` `+345 bp / 8.26%` = `+145 bp` wide of SpaceX's lower-rated `Baa1/BBB` 2031s; `Meta Beignet` `+86 bp`, `Sopaipilla` `+104 bp`, `CRWV DDTL 4.0` `+117 bp`; `Oracle RD Michigan` `+126 bp`), exposing the systemic `+86` to `+145 bp` "AI SPV & obsolescence tax" driven by Moody's Year 4–5 GPU salvage cliff, pro-rata deficiency leakage, and `$44B` front-end supply—bridging straight to CoreWeave's `9.75% 2031` (`17.70%` YTW / `+1,305 bp` on Nov 25, 2026).
  6. **Forward-looking fungibility verdict (`charts/03_fungibility_outlook.png`):** Uptime Institute 2026 survey (`91%` modal `≤19 kW`, `<4%` of U.S. DCs able to host `100+ kW` racks, `<1%` standard) shows `NVL72` breaks physical resale fungibility while `SGLang-TorchTPU`, `vLLM`, and externalized TPUs narrow the inference gap; Nvidia keeps **in-place cloud fungibility** through 2030 (`~8/10`), not physical rack salvage (`~3.8/10`).
  - Outputs: `data/architecture_costs.csv`, `data/fungibility.csv`, `data/chip_financing.csv`, `data/ai_credit_spreads.csv`, `data/dc_rack_density.csv`, `data/03_architectures_and_fungibility.csv`, `charts/03_*.png`.

### Step 4 (`04_coreweave_capstone.ipynb`) — CoreWeave leveraged capstone & closing baseline data gaps — **DONE**
- **Scope:** Distill CoreWeave's leveraged neocloud case (`gpu_unit_economics.ipynb` §4–§9) as the real-world financial test of Steps 1–3, enrich it with live late-Nov 2026 credit/equity pricing and peer comps, contrast it with Anthropic's buyer-side multi-chip fleet, and close remaining baseline data gaps.
- **Completed deliverables:**
  1. **Live market pricing & peer comps (`charts/04_crwv_market_pricing.png`):** Mapped CoreWeave's bifurcated `$47.5B` debt stack—`$25.5B` subsidiary contract loans near par vs. `$22.0B` distressed HoldCo bullets (`9.75% '31` at `74.8¢` / `17.70%` YTW; `$4.0B` busted `1.75% '32` converts at `43.3¢` / `17.71%`; 5-yr CDS `1,155–1,289 bp` = `44%–61%` default odds vs. `$24.6B` equity)—and benchmarked against **Nebius** (`$24.9B` market cap > CoreWeave on 1/4th revenue, `0.27×` net debt/MCap, `$9.4B` prepayments) and **IREN** (`$5.45B` MCap, `1.20×`, confirming `$22M/MW` 5-yr / `$40M/MW` spot pricing).
  2. **Steps 1–3 physics stress test (`charts/04_crwv_stress_test.png`):** Reconciled the 2027–2033 HoldCo cash waterfall (`+$41.2B` baseline) and turned on Step 1 `NVL72` liquid opex & `13%` spares (`$4.92M/MW-yr`, `-$9.0B`), Step 2 `6.0-yr` life (`-$19.9B`), and Step 3 `$1.15/hr` ASIC floor (`-$2.6B`), collapsing second-life cash from `$28.8B` → `$0.4B` (`-99%`) and tipping going-concern HoldCo cash to `-$4.4B` without hoarded Q3 surpluses or `~$5.06/GPU-hr` shortage renewals.
  3. **Blackwell survival timeline (`X` years vs. `Y×` efficiency & post-FP4 slowdown, `charts/04_blackwell_survival_timeline.png`):** Lined up CoreWeave's `1.31 GW` (`77%`) `GB200`/`GB300` 5-yr lease expirations (`Sep 2030`–`Apr 2031`, age `5.8 yrs`) directly against `$18.8B` (`85%`) of `2031–2033` HoldCo bullets, proving CoreWeave escapes distress if Blackwell earns `$1.60–$2.00+/hr` for **`6.7–8.0 years` from launch** (`Mar '32–Jul '33` on `GB300`, requiring post-FP4 efficiency progress to slow from `44%/yr` to **`≤17%–21%/yr`**) and is in serious trouble if next-gen silicon (`Vera Rubin → Feynman` + ASICs) reaches **`≥2.4×` (tight power) to `≥3.6×` (abundant power) Blackwell's `tokens/sec per MW`** before `2031` (`≥25%/yr`).
  4. **Beyond Blackwell second life — four calculable financial & contract escape lanes (`charts/04_escape_lanes.png`):** Quantified strictly calculable non-second-life paths as CoreWeave's Adj. OI margin scales `1% → 5% → 10.4%`: **(1) 2027–2028 debt-free Hopper renewals** (`348 MW` / `300k` GPUs exiting amortized DDTLs at `68%–78%` cash margin; breaks even on `$4.8B` HoldCo gap at just **`$1.76/GPU-hr`**, nets **`+$8.0B`** at `$2.50/hr`, with **`>$3B`** already prepaid); **(2) First-life spread harvesting** on CoreWeave's **`2.9 GW`** unenergized contracted power (`4.6 GW` contracted vs. `1.7 GW` active; `500 MW` @ `$22.5M/MW-yr` nets **`+$22.3B`** in Years 1–5 *after* equity check, breaking even at `$13.6M/MW`); **(3) Active LME / equity** (`17.8%` equity dilution or `$3B` convert tender retiring `$5.5B` face for `+$2.5B` net gain); and **(4) Forensic Q3 10-Q reality check** (`$80.4B–$97.3B` of `7–17 yr` fixed data-center leases, `$25.9B` SPV-locked assets, and `$1.92B` cancellable customer liabilities).
  5. **Buyer-side contrast (`charts/04_buyer_vs_landlord.png`):** Modeled Anthropic's `~15.6 GW` multi-chip ramp (`../anthropic_ipo/data/compute_capacity.csv`) showing `$50.3M/MW-yr` cancellable Nvidia bridge rentals (`Colossus` rolling off mid-2027) giving way to **`14.9 GW` (`74%` custom ASICs: `6 GW` TPUs + `5 GW` Trainium)** at `$7.5M–$8.8M/MW-yr` TCO by 2030.
  6. **Closed baseline empirical gaps (`charts/04_empirical_sanity_checks.png`):** 9-year CCIR/Verda/AWS rent decay (`V100` `-15.3%/yr` nominal / `-19.2%/yr` real, AWS `p3` frozen `$3.06` into 2026 deprecation, `A100` shortage spikes); audited 2025–2026 10-K server lives highlighting **Amazon's Jan 2025 reversal (`6 → 5 yrs`, `-$1.0B` NI)**; and Oct 2026 distress appraisals (`HGX H100` `41%` forced auction, `0` `NVL72` quotes, CCIR 38-case distress record).
  - Outputs: `data/crwv_market_pricing.csv`, `data/neocloud_comps.csv`, `data/nextgen_efficiency.csv`, `data/crwv_escape_lanes.csv`, `data/depreciation_and_decay.csv`, `data/04_coreweave_capstone.csv`, `charts/04_*.png`.
  - Remaining Q4 2026 carryover (pending FY26 10-K): confirmed Q4 equipment/MW (`$26.5M` vs. `$31.8M`) and realized 2027 renewal pricing.

---

## Layout and conventions
- `05_compute_curves.ipynb` (exploratory): Polymarket-implied GPU rent curves from the latest snapshot, chip pricing only; saves `charts/05_*.png` and `data/05_compute_curves.csv`. What goes into `04` is decided separately.
- **Existing baseline:** `gpu_unit_economics.ipynb` holds the original §1–§9 analysis (Nvidia rents/resale/payback + CoreWeave deep dive) and saves the 9 original charts plus `data/gpu_economics.csv`. Keep it intact.
- **Edit notebooks directly (no generator script).** Every analysis notebook follows one reasoning thread:
  - **Opening cell:** the question; a numbered **Short answer** citing the § and chart for each point; a roadmap table (§ / question / chart); inputs and outputs.
  - **Each section:** heading phrased as a question; why we're asking, then the method in plain language; code, then the chart inline; **What this shows**, naming the chart file; **Next**.
  - **End:** findings by section, caveats, open items.
- When a later section or notebook revises an earlier result, say so where the earlier claim is made.
- `pull.py` refreshes every external feed (Ornn, GetDeploying, Polymarket GPU rent ladders into `data/gpu_prices/polymarket_rent_ladders.csv`, SEC XBRL for CRWV/EQIX/DLR, FRED SOFR, Yahoo CRWV) and merges into the caches. Ornn's free endpoint serves only ~3 months, so the cache is the record: never overwrite it.
- Hand-entered inputs, each with an as-of date, source URL, and reliability/notes: `data/inputs.csv` (CoreWeave filings/calls and model assumptions, read with `v('key')`), `data/gpu_units.csv`, `data/gpu_rent_history.csv`, `data/gpu_lifespans.csv`, `data/customers.csv`, `data/fleet.csv`, `data/crwv_debt.csv`, `data/rack_economics.csv`, `data/reliability_overhead.csv`, `data/chip_benchmarks.csv`, `data/inference_measured.csv`, `data/fungibility.csv`. Don't hardcode sourced figures in cells.
- `data/crwv_debt.csv` splits debt by `kind`: contract-repaid loans (DDTLs, vendor financing) vs. `holding-company bullet` (notes, convertibles, revolver). §6 and §8–9 use the split so the bonds are counted once; §4–5 use all debt.
- Every chart in `charts/` is saved by exactly one notebook/section. Headline numbers go to CSV handoffs (`data/01_unit_economics_verified.csv`, `data/02_tokens_and_flops.csv`, `data/03_architectures_and_fungibility.csv`, etc.).
- `common.py` holds the chart style only.

## Environment
- Python venv `~/.venvs/research`. Refresh: `~/.venvs/research/bin/python pull.py`. Run: `~/.venvs/research/bin/jupyter execute --inplace <nb>.ipynb`.
- EDGAR requests need a contact User-Agent: set `SEC_USER_AGENT` in `.env` (gitignored). `pull.py` loads `.env` itself (no python-dotenv); FRED uses the public CSV, so no key is needed. Never hardcode keys or print them into outputs.
- Digital Realty's XBRL since Q2 2026 is under its operating partnership's CIK (1494877).

## Updating for a new quarter
Add the quarter's rows to `data/inputs.csv` (revenue, Adjusted EBITDA, interest, capitalized interest, debt principal, gross PP&E, active power, RPO and its timing, shares), update `fleet.csv` and `crwv_debt.csv` from the 10-Q, then move the quarter keys in the notebook (`_q3` → next) and re-check every number in the prose against the outputs.
