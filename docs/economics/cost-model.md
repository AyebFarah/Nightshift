# Nightshift cost model

| Status | Draft 6, reviewed by Farah |
|---|---|
| Requirement | FR-46, with FR-47, FR-74, FR-75 and FR-76 |
| Version | Draft 6, 25 November 2026, records Farah's review, adds a Summary bullet on the in-cluster GPU, describes the validator accurately in §20 and removes the Draft 3 changelog section with its Draft 5 corrections table, without changing any figure, input or formula. Earlier drafts are not in Git history, because none of them was committed. `AI_LOG.md` holds only a summary of them, not their text. Wording edits of the Phase 6 closure round, made on 26 November 2026, changed no figure, input or formula. Phase 7 wording edits changed three sentences on 26 November 2026: the SM-4 calibration sentence in §10, a traceability note on the Draft 2 audit figures, and the CM-Q1 owner. On 28 November 2026 the CM-Q1 owner was pointed to `architecture.md` item A-31. Also on 28 November 2026, IN-25, the §10 note on operator time and CM-Q9 were reworded to follow the privacy review's Phase 7 ruling: whether local L2 serves incidents outside the hosted allowlist is open (CM-Q9). No figure, input or formula changed |
| Author | Claude Code (AI agent), under Farah's cost-model rulings (§2) and decisions CM-D1 and CM-D2 (§2.1) |
| Review | Farah reviewed the whole document and approved decisions CM-D1 and CM-D2 on 25 November 2026. Orvex has not validated any input. The audits and the validator were done by an AI agent, not by a person |
| Built | Nothing. No prototype, no measurement |
| Price source | `_bmad-output/planning-artifacts/cost-research.md` only (CR below). No web search was done for this document |

## Summary

- The eight FR-46 cells are in §9. At base inputs, Nightshift's incremental infrastructure cost per cluster is 531.90 USD a month in local GPU mode and 531.93 USD a month in hosted mode, at 10,000 clusters. At 100 clusters the figures are 550.60 and 550.64 USD.
- **Every cell is incomplete.** Known costs are not priced (§16): for example the OMK network and anchor sink, model-weight distribution, the hosted-mode redactor and central high availability.
- These are **not verified costs**. They rest on `[GUESS]` and `[ASSUMPTION]` inputs listed in §4. Unit prices are `[FACT]` only where §4.2 says so.
- **Hosted mode keeps the in-cluster GPU** (decision CM-D1, §2.1). L2 runs on the local GPU. Only L3 requests go to the hosted vendor. Hosted mode therefore costs the same GPU as local mode, plus L3 API calls of 0.04 USD per cluster a month at base inputs.
- The cells assume half the fleet runs on EKS. The real mix is unknown (CM-Q6). §9.3 shows the cells at 0% and 100% EKS.
- The in-cluster GPU dominates both modes. Of the six FR-47 drivers, cluster size (node count) moves the cost most (§13).
- **The GPU is kept for privacy, not for cost.** At base inputs the in-cluster GPU is about 64% of the per cluster cost: 341.15 of 531.90 USD in local mode at 10,000 clusters, averaging EKS and OMK. It runs about 0.009% of the time (§11). That utilisation is a derived guess `[DERIVED]` from `[GUESS]` inputs, and it rests on one third-party number (IN-29). The GPU is justified by the privacy ground rule (OOS-17), not by cost.
- With the same GPU in both modes `[ASSUMPTION]`, local mode is never more expensive than hosted mode, so break-even is at zero L3 calls (§12). Only a cheaper L2-only GPU in hosted mode would move it, and no price for one exists (CM-Q10).
- Who pays most in-cluster lines is open (§9.4, CM-Q7).
- Orvex operator time scales with the incident rate (§10, CM-D2), through the `[GUESS]` rates IN-45 and IN-47. At the `[GUESS]` base of 20 incidents per cluster a month (IN-22), the fleet of 10,000 clusters needs 6,789 operator hours a month, 97.9% of the SM-4 budget of 6,933 hours. Above about 20.5 incidents per cluster a month it exceeds the budget `[DERIVED]` from `[GUESS]` inputs.

## 1. Labels

| Label | Meaning in this document |
|---|---|
| `[FACT: CR §n]` | A unit price or published figure recorded in section n of the cost research file. It carries that file's evidence class, which §4.2 states per row with the price file version. A value that CR labels *Confirmed by Farah*, *Unconfirmed* or a researcher's reading is never called a verified fact here |
| `[FACT]` | A fixed project fact from the PRD, such as the 100 and 10,000 cluster counts in FR-46 |
| `[ACCEPTED]`, `[ACCEPTED: ARCH]`, `[ACCEPTED: PRIV]` | A design decision as defined in `docs/architecture/architecture.md` §1. Not validated by Orvex |
| `[RULING]` | One of Farah's cost-model rulings or added decisions given for this document |
| `[ASSUMPTION]` | A reading taken as a basis until confirmed |
| `[GUESS]` | A value with no evidence yet |
| `[DERIVED]` | Arithmetic on labelled inputs. It is only as strong as its weakest input |
| `[NOT FOUND]` | No price exists in the cost research file. The line is left out of the totals and the result is marked incomplete |
| `[OPEN]` | Not decided |

A cost built from any `[GUESS]` or `[ASSUMPTION]` input is itself a `[DERIVED]` figure. No total in this document is a verified cost.

## 2. Scope and accounting rules

These rules come from Farah's rulings `[RULING]`.

1. **Two blocks.**
   - The *reference cluster block* (§6) is the customer cluster's own cost. It includes the EKS control plane fee.
   - Nightshift's *incremental cost* (§7 to §9) is what Nightshift adds. The EKS fee is never added to Nightshift's total.
2. **FR-46 "cluster" costs** mean Nightshift's incremental per-cluster components. They do not mean the customer's cluster.
3. **Fleet mix.** The share of EKS clusters, `s`, is an input. The real mix is unknown (CM-Q6). OQ-20 covers cluster sizes, not the platform mix.
4. **GPU cost methods.**
   - EKS uses the rental price.
   - OMK uses purchase price over lifetime, plus electricity, plus maintenance.
   - The two methods never share one cell line. §7 shows them in separate columns, and the fleet cells weight them by `s`.
5. **Model prices.**
   - Small tier: 0.10 input and 0.50 output USD per million tokens.
   - Mid tier: 2.00 input and 10.00 output USD per million tokens.
   - No vendor is selected, and no other model or price is used in the eight cells.
   - The two tiers are benchmark price points. §4.2a lists the CR rows behind each tier with their evidence labels and effective dates. Google's later prices are a sensitivity scenario (§13), not a cell input.
6. **Central cost.** A fixed block plus a small per-cluster part. The fixed block is never multiplied by the cluster count.
7. **Keys.**
   - Base case: KMS customer-managed keys.
   - CloudHSM is an optional scenario outside the eight cells (§14).
8. **Object Lock.** Modelled as S3 Standard. The cost of versioning is unknown.
9. **Egress.**
   - The 0.09 USD per GB internet rate applies only to telemetry leaving EKS clusters over the internet. It does not apply to all telemetry.
   - Every other transfer path is `[NOT FOUND]`.
   - IN-37 places central in AWS US East, which would make the EKS telemetry path AWS to AWS. CR has no price for that path. The 0.09 rate is therefore kept only as a labelled proxy (IN-31) until CM-Q1 is answered.
10. **Hosted requests.** These carry sanitised, structured incident summaries under the FR-33 field lists. They never carry raw customer telemetry. Every hosted request is an L3 request (privacy-review D3, CM-D1).
11. **Operator cost.**
    - The 40 FTE figure at 10,000 clusters (SM-4) is kept as a provisional `[GUESS]`.
    - Per-cluster operator cost and central operational cost are shown apart.
    - Orvex approvals and escalations scale with the incident rate. False-warning triage stays fixed (CM-D2).
12. **Prices.** Prices come only from the research file. Card list prices there are *Unconfirmed* and serve as context only.
13. **Payer.** Each cost line carries a payer class: *Orvex*, *Customer* or *Open*. Which account runs EKS clusters and pays for in-cluster resources is unknown (CM-Q7), so in-cluster lines are *Open*. The customer anchor sink is customer-side by design (AD-26), so it is shown as *Customer* `[ASSUMPTION]`, with its account still open. Central lines are *Orvex* `[ASSUMPTION]`, because ARCH §4 places those services at Orvex. Payer classes never change the technical cost of a line (§9.4).

### 2.1 Decision record

| ID | Decision | By | Date | Status |
|---|---|---|---|---|
| CM-D1 | **Option A.** L1 detection stays in the cluster. L2, the small model, runs locally on in-cluster inference infrastructure. L3, the larger model, is hosted by an external provider for eligible requests (D10). Hosted mode is not GPU-free: it keeps the cost of local L2 inference. Hosted API cost applies to L3 requests only. Option B, a hosted mode without local inference, is not adopted | Farah | 25 November 2026 | `[RULING]`. Consistent with privacy-review D3 ("Every hosted request is an L3 request") and `technology-decisions.md` §3.5 (L2 on the in-cluster model server) |
| CM-D2 | **Draft 3 corrections.** (a) Telemetry at central is kept 90 days, as privacy-review §4.1 and D9 set. (b) Anchors at central and at the customer sink are kept at least the contract life (D1). This is modelled with a contract-length input of 13 months `[ASSUMPTION]`. The real length is `[OPEN]`. (c) The audit store is estimated from privacy-review §4.1 and D8 (PR-34), and IN-12 is tied to that estimate. (d) Orvex approvals and escalations scale with the incident rate, at 0.65 per incident and 0.144 per incident L1 cannot diagnose `[GUESS]`. They are calibrated so that the base operator cost stays 70.65 USD at 20 incidents. False-warning triage stays fixed. (e) Lease signing uses the 15-minute renewal of FR-79 | Farah | 25 November 2026 | `[RULING]`. Replaces Draft 2's 12-month telemetry retention, 12-month anchor retention, unsourced 10 GB audit store, fixed operator counts and unstated lease frequency. The record of the Draft 2 audit, which was done by an AI agent, was not kept |

- **Earlier `[RULING]` tags.** Draft 1 cites ten cost-model rulings and eight added decisions by Farah. No record of their wording exists in the repository outside this document. The `[RULING]` tags show how they were applied here. Their original wording is not recorded `[OPEN]`.
- **What CM-D1 does not decide.** The per-incident split between L2 and L3 calls (CM-Q8), whether local L2 serves incidents outside the D10 allowlist in hosted mode (CM-Q9), and the size of the hosted-mode GPU (CM-Q10).
- **Architecture text.** `architecture.md` Summary and §4, `intelligence.md` §3, `deployment-models.md` §1, `technology-decisions.md` §6 and §8, and `privacy-review.md` §3.4, §6 and §10 now place the model server and the GPU device plugin in local and hosted mode, with L2 only in hosted mode. The architecture diagrams `component-architecture.mmd`, `deployment-omk.mmd` and `deployment-eks.mmd` and the model-server row of `threat-model.md` §7 say the same (CM-Q13, resolved 25 November 2026 at Farah's instruction).

## 3. Sources

| Ref | Source | Used for |
|---|---|---|
| CR §1 | Cost research, EC2 on demand, US East (N. Virginia) | m7i, g5.xlarge and g6.xlarge prices |
| CR §2 | Cost research, EKS control plane | 0.10 and 0.60 USD per cluster hour |
| CR §3 | Cost research, EBS gp3 and S3 Standard storage | Storage prices |
| CR §4 | Cost research, data transfer out | 0.09 USD per GB, 100 GB free tier |
| CR §5 | Cost research, KMS and CloudHSM | Key and request prices |
| CR §6 | Cost research, hosted model prices | The two price tiers in the rulings |
| CR §7 | Cost research, published claims on open models | NFR-9 risk and the illustrative generation rate |
| CR §8 | Cost research, Stack Overflow 2024 salary figures | Operator hourly rate |
| CR §9 | Cost research, gp3 baseline and S3 request prices | Included IOPS and throughput, PUT price |
| CR §10 | Cost research, OMK hardware references | Context for OMK GPU assumptions only |
| PRD | `docs/product/PRD.md` | FR-46 to FR-50, FR-74 to FR-76, FR-79 (lease renewal), FR-82, NFR-5 to NFR-9, SM-4, §3 reference cluster, OOS-17, OQ-3, OQ-7, OQ-20 to OQ-22 |
| ARCH | `docs/architecture/architecture.md` §4 and §5 | Component placement, per-tenant keys |
| INT | `docs/architecture/intelligence.md` | One 24 GB GPU, 7B to 14B model class, no vendor and no price (AD-25) |
| TD | `docs/architecture/technology-decisions.md` §3.5, §3.6, §3.10 | L2 on the in-cluster model server, llama.cpp selection, redactor, COSE signing and key custody |
| PRIV | `docs/security/privacy-review.md` | D3 hosted requests are L3 only, D10 hosted allowlist, PR-32 vendor credential, §3.2 and §3.3 flow records (D8), §4.1 retention (D1, D9), PR-34 audit volume |

## 4. Inputs

Units are per month unless stated. Hours per month are 730 `[RULING]`.

### 4.1 Fleet and reference cluster

| ID | Input | Base | Low | High | Label | Source |
|---|---|---|---|---|---|---|
| IN-1 | Cluster count, N | 100 and 10,000 | | | `[FACT]` | FR-46 |
| IN-2 | Share of clusters on EKS, s | 0.5 | 0 | 1 | `[GUESS]` | CM-Q6. Unknown. Draft 1 cited OQ-20, which covers cluster sizes, not the platform mix. Base: placeholder at the midpoint of the 0 to 1 range, replaced by an Orvex answer (CM-Q6) |
| IN-3 | Nodes per cluster | 20 | 5 | 200 | `[GUESS]` | PRD §3 reference cluster, OQ-20. High is the PRD large cluster. Low is `[GUESS]` with no reason: placeholder, replaced by an Orvex answer (OQ-20) |
| IN-4 | Reference cluster node type | m7i.2xlarge | m7i.xlarge | m7i.4xlarge | `[GUESS]` | CR §1 gives the prices, not a reason for the node type. Placeholder, replaced by an Orvex answer (OQ-20) |

### 4.2 Unit prices

| ID | Price | Value | Label |
|---|---|---|---|
| P-1 | m7i.xlarge, 2xlarge, 4xlarge | 0.2016, 0.4032, 0.8064 USD per hour | `[FACT: CR §1]`. Verified fact, EC2 price data file of 24 Nov 2026, 13:49 UTC |
| P-2 | g6.xlarge, 1 NVIDIA L4, 24 GB | 0.8048 USD per hour | `[FACT: CR §1]`. Price: verified fact, same file. GPU and 24 GB: AWS g6 instance page (CR §1), not the price file. A costing reference, not a GPU selection (IN-14) |
| P-3 | g5.xlarge, 1 NVIDIA A10G, 24 GB | 1.006 USD per hour | `[FACT: CR §1]`. Price: verified fact, same file. GPU and 24 GB: AWS g5 instance page (CR §1), not the price file. A costing reference, not a GPU selection (IN-14) |
| P-4 | EKS control plane, standard and extended support | 0.10 and 0.60 USD per cluster hour | `[FACT: CR §2]`. Verified fact, EKS offer file of 11 Nov 2026, 15:35 UTC, and the pricing page. Reading 0.60 as 0.10 plus a 0.50 extended support line is the researcher's reading, not AWS wording |
| P-5 | EBS gp3 storage | 0.08 USD per GB month | `[FACT: CR §3]`. Verified fact, EBS price data file of 24 Nov 2026, 13:49 UTC |
| P-6 | gp3 baseline included in P-5 | 3,000 IOPS and 125 MiB/s per volume | `[FACT: CR §9]`. Verified fact, AWS EBS user guide, read 25 Nov 2026 |
| P-7 | S3 Standard storage | 0.023, 0.022, 0.021 USD per GB month by tier | `[FACT: CR §3]`. Verified fact, S3 price data file of **21 Nov 2026**, 17:29 UTC. CR did not recheck these prices in the newer 25 Nov file used for P-8. The tier boundaries are applied as 50,000 and 500,000 GB `[ASSUMPTION]` (§8) |
| P-8 | S3 PUT, COPY, POST or LIST | 0.000005 USD per request | `[FACT: CR §9]`. Verified fact, S3 price data file of **25 Nov 2026**, 15:26 UTC. The storage class is the researcher's reading |
| P-9 | Data transfer out to the internet, first 10 TB | 0.09 USD per GB, after 100 GB free per month | `[FACT: CR §4]`. Verified fact, Data Transfer offer file of 19 Nov 2026, 10:58 UTC. The 100 GB free tier is a quote from the EC2 pricing page that CR §4 gives without an evidence label, so it is not called a verified fact here. Internet path only |
| P-10 | KMS customer-managed key | 1.00 USD per key month, prorated hourly | `[FACT: CR §5]`. Verified fact, KMS offer file of 8 Nov 2026, 17:23 UTC. Each key version is billed |
| P-11 | KMS asymmetric requests, other than RSA 2048 | 0.15 USD per 10,000 | `[FACT: CR §5]`. Verified fact, same file. The signature algorithm is not decided, so using this rate and not the 0.03 RSA 2048 rate is `[ASSUMPTION]` |
| P-12 | CloudHSM hsm2m | 1.60 USD per HSM hour | `[FACT: CR §5]`. Verified fact, CloudHSM offer file of 11 Sep 2026, 12:46 UTC. The pricing page shows no rate |
| P-13 | Model price, small tier | 0.10 input, 0.50 output USD per million tokens | `[RULING]` benchmark price point. Matched by two Verified rows in CR §6: Anthropic Claude Haiku 5.5 (prompts up to 100,000 tokens) and OpenAI GPT 6 Luna. No Google row matches (§4.2a) |
| P-14 | Model price, mid tier | 2.00 input, 10.00 output USD per million tokens | `[RULING]` benchmark price point. Matched by two Verified rows in CR §6: Anthropic Claude Sonnet 5.5 and OpenAI GPT 6.2 Sol (input up to 272K tokens). Google Gemini 4 Carbon matches only until 30 Nov 2026, and that row is *Confirmed by Farah*, not verified (§4.2a) |

#### 4.2a Hosted price rows behind the tiers

All rows are CR §6, standard tier, USD per million tokens. c is the price of one call at the base 2,000 input and 500 output tokens: c = (2,000 × input + 500 × output) ÷ 10^6 `[DERIVED]`. No vendor or model is selected (OQ-21, privacy-review §6.3).

| Vendor | Model | Input | Output | Effective | CR label | c per call | Tier matched |
|---|---|---|---|---|---|---|---|
| Anthropic | Claude Sonnet 5.5 | 2.00 | 10.00 | Read 24 Nov 2026 | Verified fact | 0.009 | Mid |
| Anthropic | Claude Haiku 5.5, prompts up to 100,000 tokens | 0.10 | 0.50 | Read 24 Nov 2026 | Verified fact | 0.00045 | Small |
| OpenAI | GPT 6.2 Sol, input up to 272K tokens | 2.00 | 10.00 | Read 24 Nov 2026 | Verified fact | 0.009 | Mid |
| OpenAI | GPT 6 Luna | 0.10 | 0.50 | Read 24 Nov 2026 | Verified fact | 0.00045 | Small |
| Google | Gemini 4 Carbon | 2.00 | 10.00 | Until 30 Nov 2026 | Confirmed by Farah | 0.009 | Mid, until 30 Nov 2026 only |
| Google | Gemini 4 Carbon | 4.00 | 20.00 | From 1 Dec 2026 | Confirmed by Farah | 0.018 | None. Twice the mid tier |
| Google | Gemini 3.8 Flash | 0.75 | 3.75 | Until 31 Dec 2026 | Confirmed by Farah | 0.003375 | None |
| Google | Gemini 3.8 Flash | 1.50 | 7.50 | From 1 Jan 2027 | Confirmed by Farah | 0.00675 | None |

- **What the tiers represent.** From 1 December 2026, the first full month after this draft, the tiers represent the Anthropic and OpenAI rows only. They do not represent any Google price. CR §6 recommends the later Google prices. §13 applies them by effective date as a sensitivity scenario.
- **Not applied.**
  - Anthropic's 1.1 multiplier for US-only inference (CR §6). Whether a processing region is required is OQ-10 `[OPEN]`.
  - The extra OpenAI GPT 6.2 Sol columns at 4.00 and 15.00. CR did not verify their meaning.
  - The Haiku rows above 100,000 tokens and the Sol rows above 272K tokens. FR-82 caps requests at 4,000 tokens.
- **Google evidence.** CR holds no verbatim copy of the Google table. Farah confirmed the four rows on 24 November 2026. They are not independently verified facts.

Derived unit rate: compute costs 0.0504 USD per vCPU hour. Every m7i size gives the same rate, for example 0.4032 ÷ 8 vCPU `[DERIVED]`.

### 4.3 Nightshift resources

| ID | Input | Base | Low | High | Label | Source |
|---|---|---|---|---|---|---|
| IN-5 | Node agent CPU, per node | 0.10 vCPU | | | `[GUESS]` | NFR-5 limit. NFR-21 requires requests equal to limits for the node agent |
| IN-6 | Other per-node components (node actuator on both platforms, SMART pod on OMK only), per node | 0.05 vCPU | 0 | 0.10 | `[GUESS]` | No figure in the PRD. SMART is not deployed on EKS (`deployment-models.md` §1). No split between actuator and SMART exists, so on EKS this value is an upper bound. Placeholder, replaced by a TC measurement |
| IN-7 | Cluster controller CPU | 1.0 vCPU | | | `[GUESS]` | NFR-6 limit, without a local model |
| IN-8 | Other once-per-cluster components (executor, issuer, two write gates, gateway, audit service, reconciler, Prometheus, policy-controller, Flux) | 1.0 vCPU | 0.5 | 2.0 | `[GUESS]` | ARCH §4. No resource figure exists. Placeholder, replaced by a TC measurement. One reconciler is counted, but its count and placement are `[OPEN]` (ARCH §4). The GPU device plugin, the OMK GPU Operator and the hosted-mode redactor are not included (§16) |
| IN-9 | Pricing of CPU | Each component is priced at its CPU limit: vCPU × 0.0504 × 730. NFR-21 and AD-11 require requests equal to limits only for the node agent, the node actuator and the executor. Pricing the other components at their limits is `[ASSUMPTION]`. Reason: a limit is the most a component may use, so pricing at it gives an upper bound for CPU. Placeholder until TC and FR-48 measure actual use. Memory is not priced separately. For the node agent (NFR-5: 128 MiB at 0.1 vCPU, 1.25 GiB per vCPU) and the controller (NFR-6: 1 GiB at 1 vCPU, 1.0 GiB per vCPU), the fit within the m7i ratio of 4 GiB per vCPU is `[DERIVED]` from `[GUESS]` limits. For every other component the fit stays unsourced. TD §3.6 says the hosted-mode redactor "adds a runtime and memory to the gateway" (§16) | | | `[ASSUMPTION]` | NFR-21, ARCH §4 AD-11 |
| IN-10 | OMK compute and disk price | The EC2 vCPU rate and the gp3 price are used as proxies. They are not OMK figures | | | `[ASSUMPTION]` | No OMK price exists (`[NOT FOUND]`) |
| IN-11 | Nightshift disk per node | 2 GB | | | `[GUESS]` | NFR-7 cap of 2 GiB, treated as 2 GB. 2 GiB is 2.147 GB, so this understates disk by 20 × 0.147 × 0.08 = 0.24 USD per cluster month at 20 nodes `[DERIVED]` |
| IN-12 | Audit store volume per cluster, provisioned | 10 GB gp3 in both modes at base. It varies with node count, telemetry volume and mode (§4.9) | | | `[DERIVED]` from `[GUESS]` and `[ASSUMPTION]` inputs | F-18 and §4.9. The base estimate is 4.70 GB in both modes, × 2 headroom, rounded up to a whole GB. Draft 2 cited TD-21, which gives no size. PR-34 stays open (§16) |
| IN-13 | Extra provisioned IOPS or throughput | None. The gp3 baseline is assumed to be enough | | | `[ASSUMPTION]` | P-6 shows that the baseline exists, not that it is enough. Placeholder, replaced by a TC measurement |

### 4.4 GPU, local mode

| ID | Input | Base | Low | High | Label | Context |
|---|---|---|---|---|---|---|
| IN-14 | EKS GPU instance, costing reference | g6.xlarge | | g5.xlarge | `[RULING]` | P-2, P-3. A costing reference only. It selects no GPU product: AD-25 and TD §3.6 name no vendor, price or product. GPU and model selection stays open (OQ-21, OD-08) |
| IN-14a | GPU in hosted mode | The same GPU as local mode, on both platforms | | | `[ASSUMPTION]` | CM-D1 keeps local L2 inference. No document sizes a GPU for L2 alone, and CR prices only 24 GB GPUs. Whether a cheaper L2-only configuration exists is CM-Q10 |
| IN-15 | OMK card purchase price | 3,000 USD | 2,400 USD | 3,400 USD | `[ASSUMPTION]` | CR §10a unconfirmed listings: L4 2,430.06 to 2,999.99, A10 2,799.00 to 3,399.00. The 2,799.00 A10 value is a kit price, and CR did not confirm what the kit contains (CR §10a caution 2). The Low value of 2,400 is a rounded placeholder below the observed span. Base and range: placeholder, replaced by an Orvex answer (Orvex purchase price) |
| IN-16 | OMK card lifetime | 48 months | 60 | 36 | `[ASSUMPTION]` | None. Placeholder, replaced by an Orvex answer (Orvex depreciation policy) |
| IN-17 | Card power draw, used as an upper bound | 72 W | 72 W | 150 W | `[ASSUMPTION]` | CR §10b max TDP: L4 72 W, A10 150 W. TDP is a design limit, not measured draw. Idle draw is `[NOT FOUND]` (§13) |
| IN-18 | PUE | 1.52 | 1.30 | 1.52 | `[ASSUMPTION]` | CR §10d: 1.52 industry average, 1.36 capacity weighted, "1.3 or lower" for new large sites |
| IN-19 | Electricity price | 0.0914 USD per kWh | 0.0851 | 0.0952 | `[ASSUMPTION]` | CR §10c US industrial: 2026 year to date, 2025 annual, September 2026. EIA marks the September 2026 value as preliminary. Orvex sites and tariffs are unknown |
| IN-20 | Maintenance, share of purchase price per year | 10% | 5% | 15% | `[GUESS]` | None. Placeholder, replaced by an Orvex answer (Orvex maintenance contract) |
| IN-21 | Host server, slot, rack and network for the OMK card | Not costed. The card is assumed to fit an existing OMK node | | | `[ASSUMPTION]` | `[OPEN]`. No reason. Placeholder, replaced by an Orvex answer (OMK node inventory, CM-Q2) |

### 4.5 Inference

| ID | Input | Base | Low | High | Label | Source |
|---|---|---|---|---|---|---|
| IN-22 | Incidents per cluster per month, I | 20 | 5 | 100 | `[GUESS]` | OQ-3 gives no value. Placeholder, replaced by an Orvex answer (OQ-3), then by FR-48 reports |
| IN-23 | Share of incidents L1 cannot diagnose, so they go to a model, q | 0.3 | 0.1 | 0.6 | `[GUESS]` | FR-49 gives no value. Placeholder, replaced by FR-48 model-call counts |
| IN-24 | Expected model calls per such incident, k = k2 + k3 | 2 | 1 | 3 | `[GUESS]` | FR-47. The FR-49 cap of 3 is the maximum, not the expected value `[RULING]`. Base: placeholder, equal to k2 + k3 at base, replaced by FR-48 model-call counts |
| IN-24a | L2 calls per such incident, k2. Local in both modes (CM-D1) | 1 | 0 | 2 | `[GUESS]`, provisional | No document gives the split between L2 and L3 calls (CM-Q8). Low 0 covers L2 not being used (OQ-8). Affects GPU time only, not cost. Base: placeholder, replaced by FR-48 model-call counts |
| IN-24b | L3 calls per such incident, k3. Local in local mode, hosted in hosted mode | 1 | 0.5 | 2 | `[GUESS]`, provisional | CM-Q8. Each high case, with the other split value at base, stays within the FR-49 cap of 3. Base: placeholder, replaced by FR-48 model-call counts |
| IN-25 | Hosted mode: share of those incidents on services in the D10 allowlist, a | 0.7 | 0.4 | 1.0 | `[GUESS]` | PRIV D10 gives no value. Placeholder, replaced by an Orvex answer (the allowlist content). Applies to hosted L3 calls. In hosted mode, no hosted request is built for incidents outside the allowlist `[ACCEPTED: PRIV]`. Whether local L2 still serves them under CM-D1 is CM-Q9 `[OPEN]`. Until Phase 7 this cell said that they get L1 diagnosis only (privacy-review D10, Farah's Phase 7 ruling) |
| IN-26 | Input tokens per call, Tin | 2,000 | 1,000 | 4,000 | `[GUESS]` | High equals the FR-82 cap. Base: placeholder. It is half the cap, which is not evidence for it, and FR-48 token counts would replace it. A sanitised structured summary `[RULING]`. The same value is used for local calls, for GPU time only |
| IN-27 | Output tokens per call, Tout | 500 | 200 | 1,000 | `[GUESS]` | None. Placeholder, replaced by FR-48 token counts. The same value is used for local calls |
| IN-28 | Price tier in the eight cells | Mid tier | Small tier | Mid tier | `[ASSUMPTION]` | The mid tier is the costlier one. It applies to hosted L3 calls |
| IN-29 | Single-request generation rate on the local GPU, R | 25 tokens per second | | | `[DERIVED]` from a third-party claim | CR §7 Claim B: 100 tokens per second aggregate across 4 concurrent requests, divided by 4. Qwen3-8B, FP16, **vLLM**, one NVIDIA **A10**. The architecture selects llama.cpp, not vLLM (TD §3.6). The A10 is not the A10G or the L4. Not a Nightshift benchmark. Concurrent serving capacity on the costed GPUs is unmeasured (NFR-9) |

Monitoring events never trigger a model call `[RULING]`. Only incidents that L1 cannot diagnose do (FR-49).

Under CM-D1, the model calls per such incident run as follows:
- **Local mode.** k2 + k3 calls, all on the local GPU, for every such incident (a = 1).
- **Hosted mode.** k2 calls on the local GPU, for every such incident or only for allowlisted ones (CM-Q9). k3 calls to the hosted vendor, only for incidents on allowlisted services (a).

### 4.6 Network and central storage

| ID | Input | Base | Low | High | Label | Source |
|---|---|---|---|---|---|---|
| IN-30 | Telemetry per cluster per month | 1 GB | 0.2 GB | 5 GB | `[GUESS]` | NFR-8 target is at most 1 GB. High tests a breach |
| IN-31 | EKS telemetry route and price | To Orvex central, priced at the P-9 internet rate as a **proxy** | | | `[ASSUMPTION]`, proxy | Where central runs is `[OPEN]` (ARCH §4). IN-37 places central in AWS US East, which would make the path AWS to AWS. CR has no price for that path (`[NOT FOUND]`, §16). The 0.09 figure is not a verified price for this path (CM-Q1) |
| IN-32 | Free tier | Already used by the cluster account's other traffic, so Nightshift's telemetry pays 0.09 | | Telemetry within the free tier, cost 0 | `[ASSUMPTION]` | P-9. AWS account structure is unknown. Reason: the paid case is the higher cost. Placeholder, replaced by an Orvex answer (CM-Q7) |
| IN-33 | Telemetry retention at central | 90 days, which is 90 × 24 ÷ 730 = 2.959 months | | | `[GUESS]` | privacy-review §4.1, "Telemetry at Orvex central": 90 days `[GUESS]`, with the deletion rule `[ACCEPTED: PRIV]` (D9). Draft 2 used 12 months with no source |
| IN-34 | Telemetry and anchor objects written at central | 8,760 of each per cluster per month, one every 5 min | | | `[GUESS]` | Anchor interval 5 min `[GUESS]` (ARCH §7). The telemetry interval has no source: placeholder, replaced by a TC measurement of telemetry batches |
| IN-35 | Anchor object size | 1 KB | | | `[GUESS]` | Hashes only (PRIV) |
| IN-36 | Customer anchor sink on EKS | S3 Standard, 8,760 PUTs per month, kept for the contract length L (IN-53) | | | `[RULING]` for costing, `[GUESS]` volumes | Object Lock as S3 Standard. Versioning cost unknown. The sink design is `[PROPOSED]` (AD-26, `deployment-models.md` §1). Customer-side by design. Which account holds it is `[OPEN]` (CM-Q7). The OMK sink, Ceph RGW, is not priced (CM-Q12) |
| IN-53 | Contract length L, for anchor retention at central and at the customer sink | 13 months | | 60 months | `[ASSUMPTION]` base, `[GUESS]` high | Under privacy-review §4.1 and D1 `[ACCEPTED: PRIV]`, anchors stay at least the life of the customer contract. The base equals the 13-month audit chain retention (NFR-18, §4.1), so the anchors cover at least the whole retained chain. The real contract length is `[OPEN]` (CM-Q14). Storage is taken at the end of the contract, when the stored volume is largest. Base and high: placeholders, replaced by an Orvex answer (CM-Q14) |

### 4.7 Central

| ID | Input | Base | Low | High | Label | Source |
|---|---|---|---|---|---|---|
| IN-37 | Central platform | One EKS cluster in US East (N. Virginia) | | | `[ASSUMPTION]` | Provider and environments are `[OPEN]` (ARCH §4). Reason: US East is the only region CR prices. Placeholder, replaced by an Orvex answer (CM-Q1) |
| IN-38 | Central worker nodes, m7i.2xlarge | 6 | 3 | 12 | `[GUESS]` | Fixed block. Placeholder, replaced by a fleet simulation |
| IN-39 | Central EBS gp3 | 500 GB | | | `[GUESS]` | Fixed block. Placeholder, replaced by a fleet simulation |
| IN-40 | Fixed central keys (release, rule, revocation, hold, detection-only and image signing) | 10 | | | `[GUESS]` | ARCH, TD §3.10. The row names 6 key types, and no source explains the other 4. Placeholder, replaced by an Orvex answer (key custody design, OQ-17) |
| IN-41 | Central compute that grows with clusters | 0.01 vCPU per cluster | 0.005 | 0.02 | `[GUESS]` | Usage collection, leases, approvals. Placeholder, replaced by a fleet simulation |
| IN-42 | Approval-token keys per tenant | 2, one for customer authority and one for Orvex authority | | | `[ASSUMPTION]` | ARCH §5: per-tenant keys, separate keys per authority |
| IN-43 | Clusters per tenant | 1 | | 5 | `[GUESS]` | A base of 1 gives the most keys. High of 5: placeholder, replaced by an Orvex answer (CM-Q4) |
| IN-44 | Signed approval tokens per cluster per month | 26: 13 Orvex and 13 customer | | | `[GUESS]` | SM-4 gives Orvex. Customer volume is unknown (SM-12, OQ-2). The 13 customer tokens are a placeholder that mirrors the Orvex count, replaced by an Orvex answer (OQ-2). Priced at P-11 `[ASSUMPTION]`, because the signing algorithm is not decided |

### 4.8 People

| ID | Input | Base | Low | High | Label | Source |
|---|---|---|---|---|---|---|
| IN-45 | Orvex approvals per incident, and minutes each | 0.65 at 2 min | 0.325 | 1.3 | `[GUESS]`, calibrated (CM-D2) | Calibrated so that the base I = 20 gives 13.0 approvals a month. That is the SM-4 ceiling of "fewer than 3" a week × 52 ÷ 12, used as an assumed count, not a measured or expected value. Low and high halve and double the rate. Draft 2 used a fixed 3 a week, independent of I |
| IN-46 | False-warning triage per cluster per week, and minutes each | 1 at 1 min | 0.5 | 2 | `[GUESS]`, set at the SM-4 ceiling | SM-4 says "fewer than 1". Kept fixed, independent of I: it follows false warnings, not incidents (CM-D2) |
| IN-47 | Escalations per incident L1 cannot diagnose (I × q), and minutes each | 0.144 at 12 min | 0.072 | 0.289 | `[GUESS]`, calibrated (CM-D2) | Calibrated so that I = 20 and q = 0.3 give 0.867 escalations a month. That is the SM-4 ceiling of "fewer than 0.2" a week × 52 ÷ 12. The exact rate is 13 ÷ 90 = 0.1444…, shown as 0.144. The model uses the exact rate, which keeps the base at 70.65 USD. The rounded 0.144 would give 70.59 USD. Draft 2 used a fixed 0.2 a week, independent of I |
| IN-48 | Fleet operator budget | 40 FTE at 10,000 clusters | | | `[GUESS]`, provisional | SM-4, accepted risk AR-CR-6 |
| IN-49 | Total compensation per year (salary, bonuses and perks, before taxes and deductions) | 166,500 USD, US SRE median | 99,099 USD, global SRE median | 166,500 USD | `[FACT: CR §8]` for the survey value. `[ASSUMPTION]` that it applies to Orvex operators | Stack Overflow 2024. Two years old, self reported, all experience levels. Orvex's location and pay market are unknown. High equals base, so the high rate case comes from the loading factor alone. CR §8's unit is total compensation, not salary. Because it already includes bonuses and perks, the IN-51 loading for employer costs may count part of them twice |
| IN-50 | Hours per year | 2,080 | | | `[RULING]` | |
| IN-51 | Loading factor for employer costs | 1.3 | 1.2 | 1.4 | `[ASSUMPTION]` | No source. Placeholder, replaced by an Orvex answer (Orvex employer cost rate). It may overlap with the bonuses and perks already in IN-49 |
| IN-52 | FTE for support, for the release and update pipeline, and for central operations (on-call, Security Owner duties) | No value | | | `[OPEN]` | FR-75. No staffing figure exists, and none is invented (CM-Q5) |

### 4.9 Audit store (PR-34)

The privacy review assigns to this document the audit storage volume that D8 records add (PR-34, privacy-review §3.2 and §13.1). The inputs below feed F-18, which gives IN-12. Each number is `[GUESS]` or `[ASSUMPTION]`, and none is measured. Bytes are decimal: 1 KB = 1,000 bytes and 1 GB = 10^9 bytes.

| ID | Input | Base | Label | Source |
|---|---|---|---|---|
| IN-54 | Retention of chained record headers and payload bytes | 13 months | `[GUESS]` | privacy-review §4.1 (NFR-18 minimum, D1, D9). Reason: the privacy review's default deletion point. Orvex or the customer may replace it (D9) |
| IN-55 | Retention of full telemetry batch bytes in the cluster | 30 days, which is 30 × 24 ÷ 730 = 0.986 months | `[GUESS]` | privacy-review §4.1, FR-34. Reason: the privacy review's default deletion point. Orvex or the customer may replace it (D9) |
| IN-56 | Size of one chained record header (previous hash, payload hash, size, schema) | 300 bytes | `[GUESS]` | No figure exists. SQLite page and index overhead are not added separately. Placeholder, replaced by a TC measurement |
| IN-57 | Read-record streams, one per source and signal type, each writing one record every 5 min | 3 per node + 20 per cluster, which is 80 at 20 nodes | `[GUESS]` | NFR-15, TD §3.3 (5 min `[GUESS]`). The mechanism is OD-06 `[OPEN]`, so the stream count has no source. Placeholder, replaced by a TC measurement |
| IN-58 | Gateway and inbound records per month, one header each | 55,480: telemetry 8,760 (IN-34), anchor sends to central and to the sink 2 × 8,760, lease renewals 2,920 (FR-79), watchdog, coverage and usage 8,760, revocation list and hold state 2 × 8,760 | `[GUESS]` | D8 and privacy-review §3.2 and §3.3. The 5-min watchdog, coverage and usage interval is `[GUESS]`. The revocation list and hold state follow their 5-min re-signing (AD-4, AD-17). Reason: the counts follow the stated intervals. The watchdog, coverage and usage interval is a placeholder, replaced by a TC measurement |
| IN-59 | Polling records | 0 at base | `[ASSUMPTION]` | Polling runs only while a push stream is down (privacy-review §3.2). The time spent polling is unknown. Reason: push streams are the normal path. Placeholder, replaced by a fleet simulation of push outages |
| IN-60 | Exact payload bytes of small flows | Anchors 1 KB each (IN-35). Lease, revocation-list and hold-state documents 2 KB each | `[GUESS]` sizes, `[ASSUMPTION]` that inbound documents keep exact bytes | D8 keeps the exact bytes of small flows. The size threshold is PR-20 `[OPEN]`. Placeholder, replaced by a TC measurement |
| IN-61 | Incident records | 20 headers and 10 KB of payload per incident: decision, refusal and execution records, snapshot bytes, approval messages, incident text and fleet description | `[GUESS]` | AD-26, FR-34, FR-69, privacy-review §4.1. Placeholder, replaced by a TC measurement |
| IN-62 | Hosted request payload, hosted mode only | (Tin + Tout) × 4 bytes per token, + 1 KB alias map, per hosted L3 call: 11 KB at base | `[GUESS]` | FR-34 exact bytes, privacy-review §4.1 alias maps. 4 bytes per token has no source. Placeholder, replaced by FR-48 token counts and a TC measurement of request bytes |
| IN-63 | Headroom on the estimate, and provisioning | × 2, rounded up to a whole GB | `[GUESS]` headroom, `[ASSUMPTION]` rounding | The headroom covers the unsourced inputs above and SQLite overhead. Headroom: placeholder, replaced by a TC measurement of the store. Rounding reason: a volume is provisioned in whole units |

**Base estimate `[DERIVED]`.**

| Part | Local mode | Hosted mode |
|---|---|---|
| Headers per month: (80 × 8,760 + 55,480 + 20 × 20) × 300 bytes | 756,680 records, 227.00 MB | Same |
| Payload per month: 17,520 × 1 KB + 20,440 × 2 KB + 20 × 10 KB | 58.60 MB | Same, + N_L3 × 11 KB = 4.2 × 11 KB = 0.046 MB |
| Chain over 13 months: 13 × (headers + payload) | 3.713 GB | 3.713 GB, + 0.0006 GB |
| Full telemetry bytes, 1 GB × 0.986 months | 0.986 GB | 0.986 GB |
| **Estimate** | **4.699 GB** | **4.700 GB** |
| IN-12: estimate × 2, rounded up | 10 GB | 10 GB |

- **Mode split.** At base, hosted mode adds 0.0006 GB per cluster. This falls inside the same whole-GB provisioned size, so both modes provision 10 GB.
- **Other cases.** IN-12 is 7 GB at 5 nodes and 47 GB at 200 nodes, because read-record streams grow with nodes. It is 8 GB at 0.2 GB of telemetry and 18 GB at 5 GB. Incident and token cases leave it at 10 GB.
- **Draft 2.** Draft 2 used 10 GB with no basis. The estimate gives the same base value by these inputs. This does not confirm the earlier figure, because every input above is `[GUESS]` or `[ASSUMPTION]`.
- **PR-34 stays open.** Several inputs have no source, and nothing is measured:
  - the read-record stream count (OD-06);
  - the D8 size threshold (PR-20);
  - the header and payload sizes;
  - the time spent polling while push streams are down;
  - SQLite overhead.

  The controller's buffer during an audit outage is held outside the audit store and is not included.

## 5. Formulas

All monthly, per cluster unless marked fleet. H = 730.

| ID | Quantity | Formula |
|---|---|---|
| F-1 | Node cost | nodes × (IN-5 + IN-6) × 0.0504 × H |
| F-2 | Cluster cost | (IN-7 + IN-8) × 0.0504 × H |
| F-3 | EKS GPU, both modes (CM-D1) | instance price × H |
| F-4 | OMK GPU, both modes (CM-D1) | purchase ÷ lifetime + (watts × PUE × H ÷ 1,000) × price per kWh + purchase × maintenance share ÷ 12 |
| F-5 | Model calls per cluster month | Local mode: N_loc = I × q × (k2 + k3), all on the local GPU. Hosted mode: N_L2 = I × q × k2 on the local GPU, or I × q × a × k2 if L2 serves allowlisted incidents only (CM-Q9). N_L3 = I × q × a × k3, hosted |
| F-6 | Hosted L3 inference | C = (N_L3 × Tin ÷ 10^6) × Pin + (N_L3 × Tout ÷ 10^6) × Pout = N_L3 × c, where c = (Tin × Pin + Tout × Pout) ÷ 10^6 |
| F-7 | Network, EKS | telemetry GB × 0.09, a proxy (IN-31). OMK and every other path: `[NOT FOUND]` |
| F-8 | In-cluster storage | Disk: (nodes × 2 GB + IN-12) × 0.08, with IN-12 from F-18. On EKS, plus the customer anchor sink: 8,760 × P-8 + (8,760 × L × 1 KB ÷ 10^6 KB per GB) × 0.023, with L = IN-53. At base L = 13: 0.0438 + 0.1139 GB × 0.023. 1 KB is taken as 1,000 bytes. Draft 2 used 12 months and 0.105 GB |
| F-9 | Central fixed block (fleet) | EKS fee 0.10 × H + 6 × 0.4032 × H + 500 × 0.08 + 10 × 1.00 |
| F-10 | Central per-cluster part | 0.01 × 0.0504 × H + (2 ÷ clusters per tenant) × 1.00 + 26 × 0.15 ÷ 10,000 |
| F-11 | Central storage (fleet) | S3 tiers applied to N × (telemetry GB × 90 × 24 ÷ 730 + 8,760 × L × 1 KB ÷ 10^6 GB of anchors), with tier boundaries of 50,000 and 500,000 GB `[ASSUMPTION]`, plus N × 17,520 × P-8 for 8,760 telemetry and 8,760 anchor PUTs per cluster. At base: N × (2.959 + 0.1139) GB. Draft 2 used N × (12 × telemetry GB + 0.105 GB) |
| F-12 | Fleet total | s × N × EKS cluster cost + (1 − s) × N × OMK cluster cost + F-9 + N × F-10 + F-11. Each cluster cost includes the GPU in both modes, and F-6 in hosted mode |
| F-13 | Cost per cluster | Fleet total ÷ N |
| F-14 | Operator cost | Minutes per cluster month = IN-45 × I × 2 + IN-46 × 52 ÷ 12 × 1 + IN-47 × I × q × 12 = 0.65 × I × 2 + 4.33 × 1 + 0.1444 × I × q × 12. Cost = minutes ÷ 60 × loaded hourly rate. Rate = total compensation (IN-49) ÷ 2,080 × loading. Draft 2 used fixed weekly counts, independent of I |
| F-15 | Share of reference cluster | cost per cluster ÷ reference cluster cost (§6) |
| F-16 | Other staffing per cluster | FTE_x × total compensation × loading ÷ 12 ÷ N, for x = support, release and update pipeline, central operations. FTE_x is IN-52, `[OPEN]` |
| F-17 | Payer subtotal | Sum of the lines that carry that payer class (§2 rule 13, §9.4) |
| F-18 | Audit store estimate (PR-34), per cluster | Headers: (IN-57 × 8,760 + 55,480 + 20 × I) × 300 bytes a month. Payload: 17,520 × 1 KB + 20,440 × 2 KB + I × 10 KB a month, plus N_L3 × 11 KB in hosted mode. Chain = 13 × (headers + payload). Telemetry bytes = telemetry GB × 30 × 24 ÷ 730. Estimate = chain + telemetry bytes. IN-12 = estimate × 2, rounded up to a whole GB (§4.9) |
| F-19 | Lease signatures, outside the eight cells | 4 renewals per hour × 730 = 2,920 per cluster a month (FR-79). Cost = 2,920 × request price ÷ 10,000 (§8) |

**Rounding.** Every line is computed from unrounded inputs. Values are rounded to 2 decimals for display only, and values under 0.01 USD are shown with more decimals. Totals add the unrounded lines. A total recomputed from displayed values can therefore differ by a few cents. For example, 50 × 587.50 + 50 × 94.80 = 34,115.00, while the unrounded 50 × 587.504 + 50 × 94.80206 = 34,115.30 (§9.1).

## 6. Reference cluster block

This is the customer cluster's own monthly infrastructure cost. It is not Nightshift's cost `[RULING]`. It exists so that Orvex can judge whether a cost is sensible (FR-46, OQ-22).

| Line | Base | Low | High | Label |
|---|---|---|---|---|
| EKS control plane, standard support | 0.10 × 730 = 73.00 | 73.00 | 73.00 | `[FACT: CR §2]` price, `[DERIVED]` |
| Worker nodes, 20 × node type × 730 | 20 × 0.4032 × 730 = 5,886.72 | 20 × 0.2016 × 730 = 2,943.36 | 20 × 0.8064 × 730 = 11,773.44 | `[FACT: CR §1]` price, `[GUESS]` node type and count |
| **Reference EKS cluster** | **5,959.72** | **3,016.36** | **11,846.44** | `[DERIVED]` |
| Reference OMK cluster | `[NOT FOUND]` | | | No Orvex hardware cost is in the research, by instruction |

The Low and High columns vary the node type only (IN-4). Two other scenarios are shown apart, because they are not node-type cases:

| Scenario | Formula | Monthly cost | Label |
|---|---|---|---|
| Extended Kubernetes version support | Add (0.60 − 0.10) × 730 to any column above | +365.00, for example 6,324.72 at base | `[FACT: CR §2]` price, `[DERIVED]` |
| PRD large cluster, 200 nodes (IN-3 high), m7i.2xlarge | 73.00 + 200 × 0.4032 × 730 | 58,940.20 | `[GUESS]` node type, `[DERIVED]` |

Draft 1 put extended support in the High column together with the larger node type. It is now a separate scenario, so that the Low and High columns vary the node type only.

- **Excluded from the reference:** customer storage, customer network, load balancers and any customer GPU. The reference cost is therefore a floor, and every share in §9 is an upper bound.
- **Fleet mix.** The EKS and OMK mix of the fleet is unknown (CM-Q6). The share s is input IN-2.

## 7. Nightshift incremental cost per cluster, by platform

Base inputs, USD per cluster per month. EKS and OMK are separate columns, so the GPU methods are never mixed in one cell `[RULING]`. Under CM-D1 both modes carry the in-cluster GPU, because L2 runs locally in hosted mode too (IN-14a).

| Line | EKS, local | EKS, hosted | OMK, local | OMK, hosted | Formula | Payer |
|---|---|---|---|---|---|---|
| Node | 110.38 | 110.38 | 110.38 | 110.38 | F-1: 20 × 0.15 × 0.0504 × 730. OMK by proxy (IN-10) | Open |
| Cluster | 73.58 | 73.58 | 73.58 | 73.58 | F-2: 2.0 × 0.0504 × 730. OMK by proxy | Open |
| GPU, local inference infrastructure (L2 and L3 in local mode, L2 in hosted mode) | 587.50 | 587.50 | 94.80 | 94.80 | F-3, F-4 | Open |
| Hosted L3 API calls | 0 | 0.0378 | 0 | 0.0378 | F-5, F-6 | Open. The vendor account and credential are open (PR-32) |
| Network | 0.09, proxy | 0.09, proxy | `[NOT FOUND]`, 0 in totals | `[NOT FOUND]`, 0 in totals | F-7, IN-31 | Open |
| In-cluster disk | 4.00 | 4.00 | 4.00 | 4.00 | F-8 | Open |
| Customer anchor sink | 0.0464 | 0.0464 | `[NOT FOUND]`, 0 in totals | `[NOT FOUND]`, 0 in totals | F-8 | Customer `[ASSUMPTION]`. Account open (CM-Q7) |
| **Subtotal before central, incomplete (§16)** | **775.60** | **775.64** | **282.76** | **282.80** | `[DERIVED]` | |

Working for the inference lines:

1. **EKS GPU.** 0.8048 × 730 = 587.50. The g5.xlarge high case is 1.006 × 730 = 734.38. The same GPU is used in hosted mode `[ASSUMPTION]` (IN-14a).
2. **OMK GPU, base.** The same card is used in hosted mode `[ASSUMPTION]`.
   - Capital: 3,000 ÷ 48 = 62.50.
   - Electricity: 72 × 1.52 × 730 ÷ 1,000 = 79.89 kWh, × 0.0914 = 7.30.
   - Maintenance: 3,000 × 0.10 ÷ 12 = 25.00.
   - Total: 94.80.
   - Low case: 40.00 + 5.81 + 10.00 = 55.81.
   - High case, with an A10-class card: 94.44 + 15.85 + 42.50 = 152.79.
   - Every OMK value is `[ASSUMPTION]`. The research ranges are context only.
3. **Hosted L3 calls (CM-D1).**
   - Calls: N_L3 = I × q × a × k3 = 20 × 0.3 × 0.7 × 1 = 4.2 per month.
   - Mid tier: (4.2 × 2,000 ÷ 10^6) × 2.00 + (4.2 × 500 ÷ 10^6) × 10.00 = 0.0168 + 0.0210 = 0.0378.
   - Small tier: (4.2 × 2,000 ÷ 10^6) × 0.10 + (4.2 × 500 ÷ 10^6) × 0.50 = 0.00084 + 0.00105 = 0.00189.
   - Draft 1 sent all 8.4 calls (k = 2) to the hosted vendor. CM-D1 rules that out: only the k3 L3 calls are hosted. Draft 1 also stated the small tier for 8.4 calls as 0.0042 + 0.0021 = 0.0063. The correct value for 8.4 calls was 0.00168 + 0.0021 = 0.00378. Both figures are superseded by the 4.2-call values above.
4. **Local GPU calls, for GPU time only.**
   - Local mode: N_loc = 20 × 0.3 × (1 + 1) = 12 per month.
   - Hosted mode: N_L2 = 20 × 0.3 × 1 = 6 per month, or 20 × 0.3 × 0.7 × 1 = 4.2 if L2 serves allowlisted incidents only (CM-Q9).
5. **EKS storage.**
   - Disk: (20 × 2 + 10) × 0.08 = 4.00. IN-12 = 10 GB comes from F-18 (§4.9) in both modes.
   - Anchor sink, kept for L = 13 months (IN-53): 8,760 × 0.000005 = 0.0438, plus 0.1139 GB × 0.023 = 0.0026. Total 0.0464. Draft 2 kept the anchors 12 months: 0.105 GB, 0.0024, total 0.0462.
   - The EKS subtotals stay 775.60 and 775.64 at display precision. The unrounded local value moves from 775.6002 to 775.6004.

**The EKS and OMK columns do not cover the same scope.**
- The OMK column is **incomplete**. Network and the customer anchor sink (Ceph RGW, CM-Q12) are `[NOT FOUND]`. Compute and disk use AWS proxy prices.
- The EKS column includes the customer anchor sink and a telemetry proxy price. The OMK column includes neither.
- Both columns also leave out the mode-specific and other items in §16.

## 8. Central cost

| Part | Formula | Base | Label |
|---|---|---|---|
| Fixed block: EKS control plane | 0.10 × 730 | 73.00 | `[FACT: CR §2]` price, `[ASSUMPTION]` central on EKS |
| Fixed block: worker nodes for the ARCH §4 central components: approval service, fleet rule pipeline and fleet rule channel, release pipeline, key custody, watchdog, lease service and usage collection, and the rollout orchestrator `[PROPOSED]`. The watchdog's own dead-man path and release build compute are not costed (below) | 6 × 0.4032 × 730 | 1,766.02 | `[GUESS]` count |
| Fixed block: EBS | 500 × 0.08 | 40.00 | `[GUESS]` size |
| Fixed block: fixed keys | 10 × 1.00 | 10.00 | `[GUESS]` count |
| **Fixed block total** | F-9 | **1,889.02 per month, whatever N is** | `[DERIVED]` |
| Per cluster: compute | 0.01 × 0.0504 × 730 | 0.37 | `[GUESS]` |
| Per cluster: tenant keys | 2 ÷ 1 × 1.00 | 2.00 | `[ASSUMPTION]`, `[GUESS]` |
| Per cluster: token signing | 26 × 0.15 ÷ 10,000 | 0.0004 | `[GUESS]` volume, `[ASSUMPTION]` P-11 rate |
| **Per-cluster part** | F-10 | **2.37** | `[DERIVED]` |
| Central storage at N = 100 | 307.28 GB × 0.023 + 1,752,000 PUTs × 0.000005 | 15.83 | `[DERIVED]` |
| Central storage at N = 10,000 | 30,727.84 GB × 0.023 + 175,200,000 PUTs × 0.000005 | 1,582.74 | `[DERIVED]`. Inside the first S3 tier |
| **Central per cluster, N = 100** | 1,889.02 ÷ 100 (fixed block) + 2.37 (per-cluster part) + 15.83 ÷ 100 (central storage, 0.16) | **21.42** | `[DERIVED]` |
| **Central per cluster, N = 10,000** | 1,889.02 ÷ 10,000 (fixed block) + 2.37 (per-cluster part) + 1,582.74 ÷ 10,000 (central storage, 0.16) | **2.72** | `[DERIVED]` |

**Central storage, Draft 2 and Draft 3 `[DERIVED]`.** Draft 3 keeps telemetry 90 days (IN-33) and anchors for L = 13 months (IN-53).

| N | Draft 2: telemetry 12 months, anchors 12 months | Draft 3: telemetry 90 days, anchors 13 months | Change |
|---|---|---|---|
| 100 | 1,210.51 GB, 36.60 USD a month | 307.28 GB, 15.83 USD a month | −20.77 USD, −0.21 per cluster |
| 10,000 | 121,051.20 GB, 3,589.13 USD a month | 30,727.84 GB, 1,582.74 USD a month | −2,006.39 USD, −0.20 per cluster |

The PUT line (8.76 and 876.00 USD) does not change. The Draft 2 audit estimated 15.90 and 1,590.18 USD with 3 months of telemetry and 12 months of anchors. These figures come from the Draft 2 audit. Its record was not kept, so they cannot be traced. Draft 3 uses 2.959 months and 13 months.

- **Spreading.** The fixed block is spread over N. It is never multiplied by N `[RULING]`.
- **Payer.** Every line in this section is *Orvex* `[ASSUMPTION]`, because ARCH §4 places these services at Orvex `[ACCEPTED]`. Who pays for them is not stated in any source.
- **Tier boundary.** CR §3 gives the S3 tiers as "first 50 TB" and "next 450 TB" without a GB value. This model applies them as 50,000 and 500,000 GB `[ASSUMPTION]`. At base inputs both N = 100 and N = 10,000 stay inside the first tier, so the boundary changes no base figure. It matters in the 5 GB telemetry case at N = 10,000 (149,084 GB): a 51,200 GB boundary would add 1.20 USD a month for the fleet. Neither reading is verified. In Draft 2 the boundary affected the base at N = 10,000.

Not costed. *Unknown* means a price or a volume is missing. *Computable* means CR has the price and only an input is missing.

| Item | Status | Why |
|---|---|---|
| Staging and other environments | `[OPEN]`, unknown | Environments are open (ARCH §4) |
| A second region | `[OPEN]`, unknown | Same |
| The release pipeline's build compute | `[OPEN]`, unknown | No resource figure |
| Central ingress and load balancing, including one long-lived gRPC stream per cluster (TD §8) | `[NOT FOUND]`, unknown | No price in CR. No design |
| High availability for the 99.9% `[GUESS]` lease and approval service targets | `[OPEN]`, unknown | No hosting design (ARCH §12). The fixed block is one cluster in one region |
| The watchdog and its own dead-man alert path | `[OPEN]`, unknown | ARCH §4 places the watchdog centrally. No separate infrastructure is costed |
| Central inbound transfer | `[NOT FOUND]`, unknown | No price in CR |
| S3 GET and other requests at central | `[OPEN]`, computable | CR §9 gives 0.0000004 USD per request. No read volume exists |
| KMS key-version charges | `[OPEN]`, computable | CR §5: each key version is billed at P-10. No rotation policy exists |
| KMS or HSM signing of the revocation list and hold state | `[OPEN]`, not computed | The frequency is known: each is re-signed every 5 min `[GUESS]` (AD-4, AD-17), 8,760 times a month. The algorithm is not: TD §3.10 specifies COSE signatures but no algorithm, and custody (KMS or HSM) is OQ-17. Without the algorithm the request price (P-11, the 0.03 RSA 2048 rate or an HSM) cannot be chosen |
| KMS requests for leases | `[OPEN]`, computed outside the eight cells | Under FR-79 each lease renews every 15 min `[GUESS]`, which is 2,920 signatures per cluster a month (F-19). The signing algorithm and custody are not decided (TD §3.10, OQ-17). At the CR §5 rates, a rate of 0.03 per 10,000 (symmetric or RSA 2048) gives 0.0088 USD per cluster a month, and 0.15 per 10,000 (other asymmetric) gives 0.0438. For the fleet that is 0.88 to 4.38 USD a month at N = 100, and 87.60 to 438.00 at N = 10,000 `[DERIVED]`. The KMS free tier is not applied. An HSM is not priced per request. Draft 2 said the renewal frequency was not stated |

## 9. The eight FR-46 cells

### 9.1 Infrastructure cost (FR-46 formula)

Monthly cost = node + cluster + central + inference + network + storage. Inference is the in-cluster GPU in both modes, plus hosted L3 calls in hosted mode (CM-D1). Base inputs, s = 0.5, mid tier.

**Every cell is incomplete.** It leaves out the items in §16, and its OMK half leaves out network and the customer anchor sink. The totals cover the priced lines only. They are not complete costs.

| Cell | Mode | N | Monthly total (USD) | Per cluster (USD) | Share of reference EKS cluster (5,959.72) | Status |
|---|---|---|---|---|---|---|
| 1, 2 | Local GPU | 100 | 55,059.80 | 550.60 | 9.24% | Incomplete (§16) |
| 3, 4 | Local GPU | 10,000 | 5,318,967.23 | 531.90 | 8.92% | Incomplete (§16) |
| 5, 6 | Hosted (local L2, hosted L3) | 100 | 55,063.58 | 550.64 | 9.24% | Incomplete (§16) |
| 7, 8 | Hosted (local L2, hosted L3) | 10,000 | 5,319,345.23 | 531.93 | 8.93% | Incomplete (§16) |

Line breakdown of the totals:

| Line | Local, 100 | Local, 10,000 | Hosted, 100 | Hosted, 10,000 |
|---|---|---|---|---|
| Node | 11,037.60 | 1,103,760.00 | 11,037.60 | 1,103,760.00 |
| Cluster | 7,358.40 | 735,840.00 | 7,358.40 | 735,840.00 |
| GPU, local inference infrastructure | 34,115.30 | 3,411,530.28 | 34,115.30 | 3,411,530.28 |
| Hosted L3 API calls | 0.00 | 0.00 | 3.78 | 378.00 |
| Network, EKS proxy | 4.50 | 450.00 | 4.50 | 450.00 |
| In-cluster disk | 400.00 | 40,000.00 | 400.00 | 40,000.00 |
| Customer anchor sink, EKS | 2.32 | 232.10 | 2.32 | 232.10 |
| Central, fixed plus per cluster | 2,125.85 | 25,572.12 | 2,125.85 | 25,572.12 |
| Central storage | 15.83 | 1,582.74 | 15.83 | 1,582.74 |
| **Total, incomplete** | **55,059.80** | **5,318,967.23** | **55,063.58** | **5,319,345.23** |

Draft 1 showed in-cluster disk and the sink as one storage line, 402.31 and 40,231.09. They are split here for the payer classes (§9.4).

To check one figure: the GPU line at N = 100 is 50 × 587.504 + 50 × 94.80206 = 34,115.30. With the rounded §7 values, 50 × 587.50 + 50 × 94.80 gives 34,115.00. The 0.30 difference is rounding only (§5).

### 9.2 With FR-75 operator time

Operator cost is 70.65 USD per cluster per month at base inputs (§10). Support, release pipeline and central operations staffing are **not included**, because their FTE inputs are open (IN-52). These totals are therefore also incomplete.

| Cell | Mode | N | Monthly total (USD) | Per cluster (USD) | Share of reference | Status |
|---|---|---|---|---|---|---|
| 1, 2 | Local GPU | 100 | 62,124.49 | 621.24 | 10.42% | Incomplete (§10, §16) |
| 3, 4 | Local GPU | 10,000 | 6,025,435.98 | 602.54 | 10.11% | Incomplete (§10, §16) |
| 5, 6 | Hosted (local L2, hosted L3) | 100 | 62,128.27 | 621.28 | 10.42% | Incomplete (§10, §16) |
| 7, 8 | Hosted (local L2, hosted L3) | 10,000 | 6,025,813.98 | 602.58 | 10.11% | Incomplete (§10, §16) |

**Share basis.** These shares divide a cost that includes labour by a reference that holds infrastructure only (§6). They are not like-for-like infrastructure ratios. Use the §9.1 shares for that.

### 9.3 Effect of the fleet mix

Per cluster cost, base inputs, infrastructure only. Incomplete, as in §9.1.

| Mode | N | All OMK (s = 0) | Base (s = 0.5) | All EKS (s = 1) |
|---|---|---|---|---|
| Local GPU | 100 | 304.18 | 550.60 | 797.02 |
| Local GPU | 10,000 | 285.48 | 531.90 | 778.32 |
| Hosted | 100 | 304.22 | 550.64 | 797.05 |
| Hosted | 10,000 | 285.52 | 531.93 | 778.35 |

The all-OMK column is the least complete: OMK network and the OMK sink are `[NOT FOUND]`.

Notes on the shares:
- **The reference.** Shares use the EKS reference only, because the OMK reference cost is `[NOT FOUND]`. With an all-EKS fleet, local mode at 10,000 clusters is 778.32 ÷ 5,959.72 = 13.06% of the reference.
- **Reference node type.** Against the low reference of 3,016.36 the base shares roughly double. Against the high reference of 11,846.44 they roughly halve.
- **OQ-22.** Orvex judges what is sensible. This document does not.

### 9.4 Subtotals by payer

Base inputs, s = 0.5, USD per month. Payer classes follow §2 rule 13 (F-17). They regroup the §9.1 lines and do not change them.

| Payer | Lines | Local, 100 | Local, 10,000 | Hosted, 100 | Hosted, 10,000 |
|---|---|---|---|---|---|
| Orvex platform infrastructure `[ASSUMPTION]` | Central fixed block, per-cluster part, central storage | 2,141.67 | 27,154.86 | 2,141.67 | 27,154.86 |
| Customer-side incremental infrastructure `[ASSUMPTION]` | EKS customer anchor sink | 2.32 | 232.10 | 2.32 | 232.10 |
| Open, payer not determined (CM-Q7) | Node, cluster, GPU, hosted L3 calls, EKS network proxy, in-cluster disk | 52,915.80 | 5,291,580.28 | 52,919.58 | 5,291,958.28 |
| **Infrastructure total, incomplete** | | **55,059.80** | **5,318,967.23** | **55,063.58** | **5,319,345.23** |
| Orvex operational labour | Operator time (§10) | 7,064.69 | 706,468.75 | 7,064.69 | 706,468.75 |
| Orvex operational labour | Support, release pipeline and central operations staffing (F-16) | `[OPEN]` | `[OPEN]` | `[OPEN]` | `[OPEN]` |
| Customer approval labour | Customer approver time (SM-12, OQ-2) | Not costed | Not costed | Not costed | Not costed |

- **Customer-paid costs.** No customer-paid line exists in this model except the EKS sink. If customers pay for in-cluster resources on their own accounts, most of the *Open* subtotal moves to the customer. If Orvex pays, it moves to Orvex. This document does not decide which.

## 10. FR-75 operational overhead

| Item | Formula or treatment | Base | Label |
|---|---|---|---|
| Orvex operator time, per cluster | F-14: (0.65 × I approvals × 2 + 4.33 triage × 1 + 0.1444 × I × q escalations × 12) ÷ 60 × 104.06 USD per hour. At I = 20 and q = 0.3: (13.0 × 2 + 4.33 × 1 + 0.87 × 12) ÷ 60 = 0.679 h | 70.65 USD per cluster month at base. 23.30 at I = 5, and 323.17 at I = 100 | `[DERIVED]` from `[GUESS]` rates calibrated to the SM-4 ceilings (IN-45 to IN-47). At base the counts equal the SM-4 ceilings used as assumed counts, not expected values |
| Loaded hourly rate | 166,500 ÷ 2,080 × 1.3 | 104.06 USD | `[FACT: CR §8]` total compensation, `[ASSUMPTION]` loading. The loading may overlap with bonuses and perks (IN-49) |
| Rate range | Low: 99,099 ÷ 2,080 × 1.2 = 57.17. High: 166,500 ÷ 2,080 × 1.4 = 112.07 | | `[DERIVED]` |
| Fleet check, 10,000 clusters | At base, 6,789 operator hours per month against the 40 FTE budget of 40 × 2,080 ÷ 12 = 6,933 hours. The gap is SM-4's 0.2 min per cluster week unallocated. Other incident rates are in the table below | 40 FTE cost 40 × 166,500 × 1.3 ÷ 12 = 721,500 USD per month | `[GUESS]`, provisional |
| Support staff | F-16: FTE_support × 166,500 × 1.3 ÷ 12 ÷ N | No value. FTE_support is `[OPEN]` (IN-52) | `[OPEN]` input, `[DERIVED]` formula |
| Release and update pipeline | Infrastructure sits in the central fixed block, with build compute not costed (§8). Staffing: F-16 with FTE_release | No value. FTE_release is `[OPEN]` (IN-52) | `[OPEN]` input, `[DERIVED]` formula |
| Central services | Central fixed block and per-cluster part (§8) | 1,889.02 fixed, 2.37 per cluster | `[DERIVED]` |
| Key custody | KMS lines in §8. CloudHSM in §14 | | `[DERIVED]` |
| Central operational staff (on-call, Security Owner duties) | F-16 with FTE_central. No staffing figure is invented | No value. FTE_central is `[OPEN]` (IN-52) | `[OPEN]` input, `[DERIVED]` formula |
| Unit cost for F-16 | One FTE at the base rate: 166,500 × 1.3 ÷ 12 = 18,037.50 USD per month. Spread over the fleet: 180.38 USD per cluster per FTE at N = 100, and 1.80 at N = 10,000 | Scale only, not an estimate | `[DERIVED]` |
| Customer approver time | SM-12 has no target (OQ-2). It is a customer cost, not an Orvex cost | Not costed | `[OPEN]` |

**FR-75 status: partially unmet.** Each FR-75 item now has a formula and a labelled input. Three inputs have no value: support, release pipeline and central operations staffing (IN-52). Their cost is therefore not quantified, and the §9.2 totals leave them out. Answering CM-Q5 completes FR-75.

**Operator time and the incident rate `[DERIVED]`.** Base q = 0.3, 10,000 clusters, from `[GUESS]` rates. Hours per FTE month: 2,080 ÷ 12 = 173.3.

| Incidents per cluster a month (I) | Approvals a month | Escalations a month | Triage a month | Minutes per cluster a month | Cost per cluster (USD) | Fleet operator hours a month | Share of SM-4 budget (6,933 h) | FTE |
|---|---|---|---|---|---|---|---|---|
| 5 | 3.25 | 0.22 | 4.33 | 13.43 | 23.30 | 2,238.9 | 32.3% | 12.9 |
| 20 (base) | 13.00 | 0.87 | 4.33 | 40.73 | 70.65 | 6,788.9 | 97.9% | 39.2 |
| 100 | 65.00 | 4.33 | 4.33 | 186.33 | 323.17 | 31,055.6 | 447.9% | 179.2 |

- **At 5 incidents** the fleet needs 2,239 operator hours a month. That is within the SM-4 budget of 6,933 hours.
- **At 20 incidents** it needs 6,789 hours. That is within the budget by 144 hours.
- **At 100 incidents** it needs 31,056 hours. That is about 4.5 times the budget, so SM-4 would be breached.
- **Where the budget is reached.** The SM-4 budget is 41.6 min per cluster month (6,933.3 h × 60 ÷ 10,000). Minutes per cluster month are 1.82 × I + 4.33 at base q, so the budget is reached at I = (41.6 − 4.33) ÷ 1.82 = 20.5 incidents per cluster a month `[DERIVED]`.
- **Calibration.** The rates are calibrated so that the base sits at the SM-4 ceilings. Incident rates above about 20.5 incidents per cluster a month therefore exceed SM-4 unless the rates per incident are lower than assumed. Until Phase 7 this sentence said that any rate above the base exceeds SM-4 (Phase 7 note, 26 November 2026).

- **Per cluster versus central.** Per-cluster operator cost scales with N. Central operational cost is fixed and stays unresolved.
- **Weekly to monthly.** Weekly SM-4 counts are converted with 52 ÷ 12 weeks per month `[ASSUMPTION]`.
- **Scaling with incidents.** Approvals scale with I, and escalations scale with I × q. Triage stays fixed (CM-D2). Draft 2 held all three fixed, so operator time did not move with the incident rate.
- **Same in both modes.** Operator time is assumed equal in local and hosted mode `[ASSUMPTION]`. No reason exists: placeholder, replaced by FR-48 reports and audit-trail counts (SM-4). D10 may raise escalations in hosted mode, because no hosted request is built for incidents outside the hosted allowlist, and whether local L2 serves them is open (CM-Q9). Until Phase 7 this sentence said that they get L1 diagnosis only.
- **Pay data.** The survey is two years old and self reported. It is history, not a current market rate.

## 11. FR-74 GPU sharing

- **One GPU per cluster.** Each cluster has one GPU with at most 24 GB, inside that cluster (NFR-9 `[ASSUMPTION]`, INT). Under CM-D1 it is present in local and hosted mode.
- **Never shared with another cluster.** A GPU outside the cluster it serves, or shared with another cluster, is out of scope (OOS-17) `[ACCEPTED]`. That this holds even for another cluster of the same customer is labelled `[ASSUMPTION]` in FR-74.
- **Costing reference, not a selection.** g6.xlarge, g5.xlarge and the L4 and A10 card prices are costing references only. They are not an approved hardware selection. The GPU and model choice stays open (AD-25, TD §3.6, OQ-21, OD-08).
- **Rejected comparison.** One GPU serving several clusters is a rejected option (OQ-7). It is not modelled.
- **Shared by L2 and L3.**
  - In local mode, L2 and L3 share one model server on that GPU. TD §3.6 records this under its llama.cpp selection, `[ACCEPTED: ARCH]` and provisional until a benchmark.
  - In hosted mode the GPU serves L2 only, and L3 goes to the hosted vendor (CM-D1, privacy-review D3).
- **No customer use.** Customer workloads cannot use the GPU `[ASSUMPTION]`. No reason exists: placeholder, replaced by an Orvex answer (CM-Q3). Under this assumption its full cost is Nightshift's. If customers could use it, Nightshift's share would fall, but no rule for splitting the cost exists `[OPEN]`.
- **Assumed utilisation, illustrative only.** Utilisation is U = N × Tout ÷ R ÷ (730 × 3,600).
  - Local mode: N_loc = I × q × (k2 + k3) = 20 × 0.3 × 2 = 12 calls a month. At 500 output tokens and R = 25 tokens per second, the GPU generates for 240 s a month. U = 0.009%.
  - Hosted mode: N_L2 = 6 calls a month, or 4.2 if L2 serves allowlisted incidents only (CM-Q9). That is 120 s or 84 s. U = 0.005% or 0.003%.
  - These use `[GUESS]` inputs and the single-request rate R. R comes from a vLLM claim on an A10, not from llama.cpp on the costed GPUs (IN-29). Prompt processing time is not included. Nothing has been measured.
- **Utilisation and cost.** Utilisation does not change the cost of a dedicated GPU. On EKS the rental is fixed. On OMK it changes only the electricity line. That line is at most 7.30 USD at base inputs, because it is computed at TDP, an upper bound. Idle draw is `[NOT FOUND]` (§13).

## 12. FR-76 break-even between local and hosted inference

**What is compared under CM-D1.** Both modes carry the in-cluster GPU. Local mode runs L3 on that GPU. Hosted mode runs L2 on it and pays the vendor for L3 calls. Let:
- G_loc be the local-mode GPU cost, for L2 and L3;
- G_hos be the hosted-mode GPU cost, for L2 only;
- ΔG = G_loc − G_hos, the GPU saving that hosted mode would get from needing L2 capacity only.

Local mode is cheaper than hosted mode whenever ΔG < N_L3 × c.

| ID | Break-even | Formula |
|---|---|---|
| BE-1 | L3 calls per cluster per month | N3* = ΔG ÷ c, where c = (Tin × Pin + Tout × Pout) ÷ 10^6 |
| BE-2 | Incident rate | I* = N3* ÷ (q × a × k3) |
| BE-3 | GPU utilisation, local mode | U* = (I* × q × (k2 + k3) × Tout ÷ R) ÷ (730 × 3,600). At I*, the local GPU serves every such incident, L2 and L3 (a = 1). Draft 1 used the hosted call count here. U* now uses the local-mode call count |
| BE-4 | Cluster count | None (see below) |

**Base result `[DERIVED]`.** The base uses the same GPU in both modes (IN-14a), so ΔG = 0. Then N3* = 0, I* = 0 and U* = 0. Local mode is never more expensive than hosted mode. It is cheaper by N_L3 × c: 0.0378 USD per cluster a month at base inputs on the mid tier. Draft 1's break-even values assumed a hosted mode with no GPU. CM-D1 rules that configuration out, so they no longer apply.

**If ΔG were positive.** ΔG has no price: no document sizes an L2-only GPU, and CR prices only 24 GB GPUs (CM-Q10). Break-even is linear in ΔG. Per 100 USD a month of ΔG, at base tokens and k3 = 1:

| Price row (§4.2a) | c per call | N3* per 100 USD of ΔG | I* per 100 USD of ΔG |
|---|---|---|---|
| Mid tier (Anthropic, OpenAI; Google Carbon until 30 Nov 2026) | 0.009 | 11,111 | 52,910 |
| Small tier (Anthropic, OpenAI) | 0.00045 | 222,222 | 1,058,201 |
| Google Gemini 4 Carbon, from 1 Dec 2026 | 0.018 | 5,556 | 26,455 |
| Google Gemini 3.8 Flash, until 31 Dec 2026 | 0.003375 | 29,630 | 141,093 |
| Google Gemini 3.8 Flash, from 1 Jan 2027 | 0.00675 | 14,815 | 70,547 |

**Upper bound only.** ΔG cannot exceed G_loc, the full GPU cost. That ceiling would mean an L2 that needs no GPU, which CM-D1 rules out. It is shown only as the largest break-even the model allows:

| Price tier | G_loc | N3* at most (L3 calls) | I* at most (incidents) | U* at that I*, illustrative |
|---|---|---|---|---|
| Mid | EKS g6.xlarge, 587.50 | 65,278 | 310,849 | 141.9% |
| Mid | EKS g5.xlarge, 734.38 | 81,598 | 388,561 | 177.4% |
| Mid | OMK base, 94.80 | 10,534 | 50,160 | 22.9% |
| Small | EKS g6.xlarge, 587.50 | 1,305,564 | 6,216,974 | 2,838.8% |
| Small | EKS g5.xlarge, 734.38 | 1,631,956 | 7,771,217 | 3,548.5% |
| Small | OMK base, 94.80 | 210,671 | 1,003,196 | 458.1% |

Reading the tables `[DERIVED]`:
- **Base incident rate.** At 20 incidents per cluster a month, local mode is cheaper than or equal to hosted mode in every case, because both carry the same GPU.
- **Capacity.** U* above 100% means the workload would need more generation time than a month holds **at the serial single-request rate R**. R comes from a vLLM claim on an A10 at concurrency 4. The architecture selects llama.cpp. Concurrent serving capacity on the costed GPUs is unmeasured (NFR-9, BENCH). These figures therefore do not show whether one GPU could or could not carry that workload.
- **Weakest input.** U* depends on R. Treat it as an order of magnitude only.
- **Capability.** Local mode serves all diagnosable incidents with L2 and L3 (a = 1). Hosted mode sends L3 only for allowlisted incidents (D10). The comparison counts cost, not capability.

**BE-4 and FR-76.**
- **No finite cluster-count break-even.** Under OOS-17 each cluster has its own GPU. Under CM-D1 both modes carry it, and the priced central costs are the same in both modes. So the per-cluster gap does not depend on N. This is the model's mathematical result. No finite cluster count is invented.
- **Unpriced or provisional mode-specific items.** BE-4 holds only for the priced lines. Some mode-specific costs are not priced, or are priced only provisionally (§16):
  - the hosted-mode redactor runtime and memory;
  - hosted vendor credential custody;
  - model-weight distribution, which differs in size between modes (L2 weights in hosted mode, L2 and L3 weights in local mode);
  - mode-dependent audit volume (PR-34, §4.9). Hosted mode keeps each hosted request's exact bytes and alias map for 13 months: N_L3 × 11 KB × 13, which is 0.0006 GB per cluster at base. F-18 absorbs this in the same whole-GB provisioned volume, so at base it adds no priced gap, and the base result above is unchanged. By F-18 it is per-cluster storage that does not depend on N. It could give the gap a part that depends on N only through a cost this model does not price, such as a central copy of hosted records, which no source designs. PR-34 is open.

  Any of these could make in-cluster or central costs differ between modes and give the gap a part that depends on N.
- **FR-76 acceptance.** FR-76 asks for break-even as a cluster count, a GPU utilisation and an incident rate. This model gives a utilisation and an incident rate of zero at base, and no finite cluster count. Whether that meets FR-76's acceptance test is CM-Q11 `[OPEN]`. FR-76 is not changed here.

## 13. FR-47 sensitivity analysis

Per-cluster cost at N = 10,000, including operator time, under CM-D1. Each input moves alone from low to high, and all others stay at base. Base: local 602.54 USD, hosted 602.58 USD. Every value is incomplete, as in §9. Draft 2's base was 602.74 and 602.78.

| Driver (FR-47) | Low case | High case | Local mode | Hosted mode |
|---|---|---|---|---|
| Incident frequency | 5 per month | 100 per month | 555.20 to 855.07, swing 299.87 | 555.20 to 855.26, swing 300.05 |
| GPU utilisation | U at base (0.009% local, 0.003% to 0.005% hosted), with idle draw 0 W (bound) | U = 100%, draw at the 72 W TDP | 598.89 to 602.54, swing 3.65 | 598.93 to 602.58, swing 3.65 |
| Telemetry volume | 0.2 GB | 5 GB | 602.29 to 603.63, swing 1.33 | 602.33 to 603.66, swing 1.33 |
| Cluster size | 5 nodes | 200 nodes | 517.12 to 1,627.69, swing 1,110.57 | 517.16 to 1,627.73, swing 1,110.57 |
| Model price, hosted L3 | Small tier | Mid tier | No effect | 602.55 to 602.58, swing 0.04 |
| Operator time | Half the IN-45 to IN-47 rates and counts | Double them | 567.22 to 673.19, swing 105.97 | 567.26 to 673.23, swing 105.97 |

- **Incident frequency.** This row now includes operator time, which scales with I (§10, CM-D2). Operator cost alone runs from 23.30 to 323.17 USD. In hosted mode the hosted L3 calls add the rest, as before. I also changes audit records, but the provisioned 10 GB stays the same (§4.9).
- **Telemetry volume and cluster size.** These rows now include the audit store, through F-18. IN-12 is 8 GB at 0.2 GB of telemetry and 18 GB at 5 GB. It is 7 GB at 5 nodes and 47 GB at 200 nodes. Telemetry also uses the 90-day central retention (IN-33).

**GPU utilisation as utilisation.** OMK electricity = (P_idle + U × (TDP − P_idle)) × PUE × 730 ÷ 1,000 × price per kWh.
- P_idle is `[NOT FOUND]`, so it is bounded by 0 W and the TDP.
- The low case puts P_idle at 0 W and U at its base value. That gives almost no electricity: 0.0007 USD at the local-mode base U.
- The high case is U = 100% at TDP. It equals the base, because the base is computed at the TDP upper bound.
- The swing is half the 7.30 USD electricity line, because s = 0.5. EKS rental does not depend on utilisation.
- U itself rests on R (IN-29) and is not measured.

Other inputs, for context:

| Input | Low to high | Local swing | Hosted swing |
|---|---|---|---|
| EKS share s | 0 to 1 | 492.84 | 492.84 |
| Other in-cluster CPU, IN-6 and IN-8 | Low to high | 128.77 | 128.77 |
| EKS GPU type | g6 to g5 | 73.44 | 73.44 |
| OMK GPU assumptions, IN-15 to IN-20 together | Low to high | 48.49 | 48.49 |
| Loaded rate | 57.17 to 112.07 USD per hour | 37.27 | 37.27 |
| Tokens per call, hosted L3 | Low to high | 0 | 0.06 |
| q, a and k3 together | Low to high | 30.06. Through escalations, which scale with I × q (IN-47) | 30.27 |
| k2, L2 calls per incident | 0 to 2 | 0 | 0. Changes GPU time only |
| Central worker nodes | 3 to 12 | 0.26 | 0.26 |
| Google later prices, by effective date (§4.2a) | Mid tier to Gemini 4 Carbon from 1 Dec 2026 (4.00/20.00) | 0 | 0.04. Hosted L3 rises from 0.0378 to 0.0756 per cluster |
| Google later prices, by effective date (§4.2a) | Mid tier to Gemini 3.8 Flash in Dec 2026 (0.75/3.75), then from 1 Jan 2027 (1.50/7.50) | 0 | Hosted L3 is 0.0142, then 0.0284 per cluster, both below the mid tier |
| Contract length L, anchor retention (IN-53) | 13 to 60 months | 0.01 | 0.01. Central storage rises from 1,582.74 to 1,677.44 for the fleet, and the EKS sink from 0.0464 to 0.0559 per cluster |

**Dominant driver `[DERIVED]`.** Among the six FR-47 drivers, cluster size moves the cost most in both modes.
- The node agent's NFR-5 limit and IN-6 are paid on every node.
- The reference cluster's own cost also grows with node count, so the share moves less than the cost does. At 200 nodes, local mode at N = 10,000 costs 1,557.04 USD per cluster before operator time, which is 2.64% of the 58,940.20 large-cluster reference (§6). This includes the larger audit store (IN-12 = 47 GB).
- Incident frequency is now the second-largest FR-47 driver, with a swing of about 300 USD, because operator time scales with it (§10).
- Outside FR-47, the fleet mix s matters most in both modes, because an EKS GPU costs about six times the base OMK card, and both modes now carry the GPU.

**Break-even movement.**
- **At base.** ΔG = 0, so break-even stays at zero for every driver above (§12). No FR-47 driver changes ΔG, because each one changes both modes' GPU cost equally.
- **If ΔG were positive (CM-Q10):**
  - Tokens, price tier and the Google later prices move N3* in inverse proportion to c (BE-1). The §12 per-100-USD table shows the size of the effect: Gemini 4 Carbon from 1 December 2026 halves N3* against the mid tier.
  - Incident frequency does not move N3*. q, a and k3 move I* in inverse proportion (BE-2).
  - U* also scales with (k2 + k3) ÷ k3 and with 1 ÷ R (BE-3).
  - GPU type and OMK assumptions move the ceiling of ΔG, which is G_loc.
  - GPU utilisation, cluster size, telemetry, operator time, s and contract length do not move break-even, because they are the same in both modes. The operator time that scales with incidents is also the same in both modes `[ASSUMPTION]`, so it does not move N3* or I*.

## 14. Key custody scenarios

| Scenario | Formula | Monthly cost | In the eight cells |
|---|---|---|---|
| KMS, base `[RULING]` | 10 fixed keys + 2 keys per tenant × tenants, × 1.00 | 10 + 2 × N at one cluster per tenant: 210 at N = 100, 20,010 at N = 10,000 | Yes |
| KMS, five clusters per tenant | Tenants = N ÷ 5 | 50 at N = 100, 4,010 at N = 10,000 | Sensitivity only |
| CloudHSM, optional | 1.60 × 730 per HSM | 1,168.00 per HSM. HSM count is `[OPEN]` (OQ-17) | No `[RULING]` |

The per-tenant key count line (FR-52) is 2 keys per tenant `[ASSUMPTION]`. Whether KMS or an HSM holds them is the Security Owner's choice (OQ-17) `[OPEN]`.

## 15. Local model and NFR-9

- **Model class.** The cost model assumes an 8B-class model or a quantised 14B model `[RULING]`.
- **Risk to NFR-9.** The vendor's published figure for Qwen3-14B in BF16 is 28,402 MB of GPU memory, which exceeds 24 GB (CR §7, Claim A). Running a 14B model unquantised therefore may not fit one 24 GB GPU.
- **Vendor setup.** Claim A was measured on a 96 GB H20 with a one-token input. Longer inputs and concurrent requests need more memory.
- **TrueFoundry figures.** These are a third-party claim on one A10 with Qwen3-8B, served by vLLM at concurrency 4 (CR §7, Claim B). They are used only for R in §11 and §12. They are not a Nightshift benchmark. The A10 differs from the A10G and the L4. The architecture selects llama.cpp, not vLLM (TD §3.6).
- **Not established.** No figure here shows that any model fits or performs on the GPUs costed. NFR-9 stays unmeasured (INT I-1) `[OPEN]`.

## 16. Inputs not found or unresolved

| Item | Status | Effect |
|---|---|---|
| OMK compute and disk price | `[NOT FOUND]`. AWS proxy used (IN-10) | OMK node, cluster and storage lines |
| OMK reference cluster cost | `[NOT FOUND]` | No OMK share |
| Network from OMK clusters | `[NOT FOUND]` | Left at 0 in totals |
| EKS telemetry to central, AWS-to-AWS path if central is in AWS (IN-37) | `[NOT FOUND]`. Internet rate used as a proxy (IN-31) | In totals as a proxy, 0.09 USD per EKS cluster month |
| AWS inbound, inter-region and intra-region transfer | `[NOT FOUND]` | Not costed |
| Hosted request traffic, approval traffic, lease fetches and anchor writes over the network | Excluded under the egress ruling. Their transfer is `[NOT FOUND]` | Not costed |
| Customer anchor sink on OMK, Ceph RGW | `[NOT FOUND]`. Product and price open (CM-Q12) | Not costed. The OMK and EKS scopes differ |
| S3 Object Lock versioning cost | Unknown (CR §3) | Not costed. CR warns against assuming zero |
| Local model-weight distribution as signed release artefacts (FR-54, TD §3.6). Both modes under CM-D1: L2 weights in hosted mode, L2 and L3 weights in local mode | `[NOT FOUND]`: no weight size or transfer price | Not costed. Differs by mode |
| Storage of local model weights, on in-cluster disk and in the central release store | `[NOT FOUND]`: no weight size and no price | Not costed |
| NAT gateway or VPC endpoint charges on the EKS telemetry path to central (IN-31, CM-Q1) | `[NOT FOUND]`: no price in CR, and the network path is open | Not costed |
| The GPU node's own node agent, actuator and root volume. On EKS the GPU instance may be an extra node; on OMK the card is assumed to fit an existing node (IN-21) | `[OPEN]` | Not costed. If the EKS GPU node is a 21st node, F-1 would add 5.52 USD a month for agent and actuator, plus 0.16 for 2 GB of disk `[DERIVED]`. Root volume size `[NOT FOUND]` |
| GPU device plugin on GPU nodes, and the NVIDIA GPU Operator on OMK | `[NOT FOUND]`: no resource figure | Not costed |
| Hosted-mode redactor runtime and memory in the gateway (TD §3.6) | `[NOT FOUND]`: no resource figure | Not costed. Hosted mode only |
| Hosted vendor credential and its custody (PR-32) | `[OPEN]` | Not costed. Hosted mode only |
| OMK GPU host server, rack, network | `[OPEN]` (IN-21) | Not costed |
| OMK model-server host CPU and RAM. On EKS they come with the GPU instance. On OMK only the card is costed (ARCH §4, TD §8) | `[NOT FOUND]`: no resource figure | Not costed |
| Nightshift Prometheus: storage for 7 days `[GUESS]` and memory, both growing with series count (privacy-review §4.1, TD §8) | `[NOT FOUND]`: no size | Not costed. IN-8 covers its CPU only |
| Controller bounded log buffer, 24 h `[GUESS]` (privacy-review §4.1, TD §8) | `[NOT FOUND]`: no size | Not costed |
| Fleet descriptions at Orvex central, 13 months `[GUESS]` (privacy-review §4.1) | `[NOT FOUND]`: no volume | Not costed |
| Approval records at Orvex central: names for 30 days `[GUESS]`, then 13 months without names (privacy-review §4.1) | `[NOT FOUND]`: no volume | Not costed |
| GPU idle power draw | `[NOT FOUND]` | TDP used as upper bound |
| Central items: ingress, high availability, watchdog path, inbound transfer, GET requests, key versions, re-signing | §8 "Not costed" | Not costed |
| KMS requests for lease signing | Frequency from FR-79 (2,920 per cluster a month). Algorithm and custody `[OPEN]` (OQ-17) | Outside the eight cells: 0.0088 to 0.0438 USD per cluster a month at the CR §5 rates (§8) |
| Audit storage volume per cluster, including D8 records and compact polling records (PR-34) | `[OPEN]`. Provisional estimate by F-18 from `[GUESS]` and `[ASSUMPTION]` inputs (§4.9). PR-34 stays open, because the read-record stream count (OD-06), the D8 size threshold (PR-20), the record and payload sizes, the time spent polling and SQLite overhead have no source, and nothing is measured | IN-12 = 10 GB at base in both modes. Hosted mode adds 0.0006 GB at base, inside the provisioned size (§12) |
| Contract length for anchor retention | `[OPEN]` (CM-Q14). 13 months `[ASSUMPTION]` used (IN-53) | Central and sink anchor storage. 60 months adds 0.01 USD per cluster (§13) |
| Central staffing, support staffing, release pipeline staffing | IN-52 `[OPEN]`. Not invented | FR-75 partially unmet (§10) |
| Customer approver time | OQ-2 | Not costed |
| Central environments, regions and build compute | `[OPEN]` | Not costed |
| HSM count | OQ-17 | CloudHSM scenario per HSM only |
| Measured resource use of every component | FR-48, NFR-5, NFR-6, NFR-9 unmeasured | All compute lines are `[GUESS]` |
| Incident rate | OQ-3 | `[GUESS]` range |
| Fleet mix (EKS share) | CM-Q6 | `[GUESS]` range |
| Cluster sizes | OQ-20 | `[GUESS]` range |
| L2 and L3 calls per incident | CM-Q8 | Provisional `[GUESS]` split, k2 = k3 = 1 |
| Whether local L2 serves non-allowlisted incidents in hosted mode | CM-Q9 | Changes GPU time only |
| A GPU sized for L2 only in hosted mode | CM-Q10 | Same GPU assumed. ΔG = 0 |
| GPU or hosted model named by Orvex | OQ-21, no reply recorded | `[ASSUMPTION]` used |

## 17. Limitations

- **No measurements.** Nothing in this document is measured. Every compute, token and incident figure is a `[GUESS]` or an `[ASSUMPTION]`.
- **Card prices.** The OMK card prices rest on reseller listings that the research marks *Unconfirmed*.
- **Research timing.** The research read prices on 24 and 25 November 2026, and prices change. The S3 storage prices in CR §3 came from a file version older than the one used for request prices in CR §9.
- **Units.**
  - GiB and GB are treated as equal for storage. For the NFR-7 node disk this understates cost by 0.24 USD per cluster month at 20 nodes (IN-11).
  - The S3 tier boundary is applied as 50,000 GB. At base inputs no figure crosses it. In the 5 GB telemetry case at N = 10,000, a 51,200 GB boundary would add 1.20 USD a month (§8).
  - The 90-day telemetry retention is converted to 2.959 months at 730 hours a month (IN-33).
  - 1 KB is taken as 1,000 bytes for anchor objects.
  - Throughput price units were not converted, because no extra throughput is costed.
- **Reference cluster.** It counts nodes and the control plane only, so the shares are upper bounds.
- **Hosted mode and D10.** Hosted mode sends L3 to the vendor only for allowlisted incidents (D10). The cells compare cost, not diagnostic coverage.
- **Hosted mode and CM-D1.** Hosted mode keeps the in-cluster GPU for L2. It is not a GPU-free configuration. The same GPU is assumed in both modes (IN-14a), so the two modes differ in priced cost only by the hosted L3 calls.
- **FR-50 not modelled.** FR-50 (Could), a monthly model budget per cluster, is not modelled. It would cap the hosted L3 cost (F-6).
- **Node incidents.** Whether hosted requests may be built for node incidents without excerpts is undecided (PR-39). It would raise a.
- **Payer.** Costs are counted as Nightshift incremental cost whoever pays them. §9.4 shows payer subtotals. Only the EKS anchor sink is customer-side `[ASSUMPTION]`, and the payer of most in-cluster lines is open (CM-Q7).
- **Audit store.** IN-12 comes from a provisional estimate (F-18) whose inputs are all `[GUESS]` or `[ASSUMPTION]`. PR-34 stays open.
- **Operator rates.** The rates per incident (IN-45, IN-47) are calibrated to the SM-4 ceilings at one base point. They are not observed rates.
- **Incomplete cells.** Every FR-46 cell leaves out the items in §16. Precise totals do not mean complete totals.

## 18. Open questions raised by this model

| ID | Question | Owner |
|---|---|---|
| CM-Q1 | Where does Orvex central run, and is EKS telemetry internet-bound or inside AWS? If inside AWS, what is the transfer price for that path? Until then the 0.09 rate is a proxy (IN-31). Owned by `architecture.md` section 14, item A-31 (Phase 7 note, 28 November 2026). The cost model uses this proxy only | Farah, ARCH |
| CM-Q2 | What does compute, disk and network cost on OMK? | Platform Owner |
| CM-Q3 | Can customer workloads use the local GPU, and if so how is its cost split? | Farah |
| CM-Q4 | How many clusters does a tenant hold on average? | Platform Owner |
| CM-Q5 | What support, release pipeline and central operations staffing does Nightshift need (IN-52)? Until answered, FR-75 is partially unmet | Product Owner |
| CM-Q6 | What share of the fleet runs on EKS and what share on OMK (IN-2)? It moves every cell by up to 492.84 USD per cluster | Platform Owner |
| CM-Q7 | Which account holds EKS clusters and the customer anchor sink, and who pays for in-cluster Nightshift resources: Orvex or the customer? It decides the *Open* subtotal in §9.4 | Product Owner |
| CM-Q8 | How many L2 and L3 calls does an incident that L1 cannot diagnose make (IN-24a, IN-24b)? No document gives the split | Farah |
| CM-Q9 | Under CM-D1, does local L2 serve incidents on services outside the D10 allowlist in hosted mode? Privacy-review §3.4 and D10 build no hosted request for them and leave this open. Until Phase 7 they said "L1 diagnosis only" | Farah |
| CM-Q10 | Can hosted mode use a cheaper GPU sized for L2 only (ΔG > 0)? Without one, local mode is never more expensive than hosted mode (§12). Depends on OQ-8 and OQ-21 | Farah |
| CM-Q11 | Does "no finite cluster-count break-even" under OOS-17 meet FR-76's acceptance test? | Farah |
| CM-Q12 | Which product or provider will the OMK Ceph RGW anchor sink use, and at what cost? | Platform Owner |
| CM-Q13 | Architecture text for CM-D1. **Resolved** on 25 November 2026 at Farah's instruction: the architecture documents, the three architecture diagrams, the privacy review and the threat model now place the model server and GPU in local and hosted mode, with L2 only in hosted mode (see §2.1) | Farah, ARCH |
| CM-Q14 | How long is a customer contract? Anchors at central and at the customer sink are kept at least that long (D1). 13 months is assumed (IN-53) | Product Owner |
| PR-34 | Privacy-review open item: what audit storage volume do D8 records add, including compact polling records? This document gives a provisional estimate (F-18, §4.9). It stays open until the inputs listed in §16 have a source or a measurement | This document, as assigned by privacy-review §13.1 |

## 19. Recommendations `[PROPOSED]`

- **Measure first.** FR-48 measurements of CPU, tokens and GPU time should replace IN-5 to IN-8 and IN-22 to IN-27 first. Cluster size and per-node CPU drive the result most.
- **Settle the fleet mix.** CM-Q6 should be answered before the cells are used, because the fleet mix moves both modes by up to 493 USD per cluster.
- **Size the hosted-mode GPU.** CM-Q10 decides whether hosted mode can ever be cheaper than local mode. A benchmark of the L2 model alone (NFR-9, BENCH) would answer it.
- **Confirm card prices.** A person should confirm the card prices before the OMK GPU assumptions are relied on.

## 20. How to reproduce a figure

1. Take the inputs from §4 and the formulas from §5.
2. Compute the per-cluster lines for EKS and OMK (§7) and the central block (§8). Under CM-D1, include the GPU in both modes and the hosted L3 calls (F-5, F-6) in hosted mode. Take IN-12 from F-18 for the chosen nodes, telemetry, incidents and mode.
3. Combine them with F-12 at the chosen s and N, then divide by N (F-13).
4. Add operator cost from §10 for §9.2.
5. Keep every intermediate value unrounded, and round only for display (§5).

Changing one input and repeating these steps reproduces the totals (FR-46 acceptance criterion).

**Validator.** `research/cost-validation/validate.py` is a standard-library verification aid. It is not part of Nightshift. It reads most of the inputs of this document from §4 and recomputes the figures with the formulas of §5. A few constants are typed into the script instead, and its docstring lists them. It then compares each recomputed figure with the value displayed here and prints PASS or FAIL (run `python3 research/cost-validation/validate.py`). A figure passes when the recomputed value rounds to the displayed value. The validator does not check the prices P-1 to P-14 against `cost-research.md`: it takes them as this document states them. AI agents checked those prices against `cost-research.md` twice: first in the Draft 2 audit, whose record was not kept, and then in the Phase 6 final audit, which found no mismatch for P-1 to P-14 and the §4.2a rows.
