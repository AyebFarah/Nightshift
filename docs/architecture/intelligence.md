# Nightshift intelligence

| Status | |
|---|---|
| Source | The spine, `ARCHITECTURE-SPINE.md`, in the IR1 architecture folder under `_bmad-output/planning-artifacts/architecture/`, kept in the repository. Status draft |
| Built | Nothing |
| Tested | Nothing. Every test named here is planned |
| Labels | As defined in `architecture.md` §1. None of the accepted items is validated by Orvex |

IB-1, IB-2 and IB-3 are open implementation blockers `[ACCEPTED]`. Nothing here solves any of them `[ACCEPTED]`.

This document holds AD-25 and how intelligence sits in the loop. The enforcement boundary is in `architecture.md`.

## 1. Place in the loop

- Nightshift is an observe, decide and act loop `[ACCEPTED: ARCH]`.
- Decide is the controller with its advisory policy engine and the L1 to L3 intelligence levels `[ACCEPTED]`.
- Decide never overrules an enforcement refusal, whatever observe and decide conclude `[ACCEPTED: ARCH]`.
- The controller's policy class is advisory. The executor's evaluation of the same signed bundle is authoritative. A disagreement is a refusal plus an Orvex alert (AD-10) `[ACCEPTED]`.
- Model output stays inside decide. The loop cannot cross the enforcement boundary without the consent of the credential issuer, the executor, the executor write gate and the node actuator (AD-10) `[ACCEPTED: ARCH]`.

## 2. AD-25: Intelligence stays behind L1

- **Binds:** FR-27, FR-28, FR-31, FR-35, FR-49, FR-50, FR-67, FR-72, FR-77, NFR-4, NFR-9, NFR-12
- **Prevents:** a model deciding or blocking an action.
- **Rule:**
  - L1 is rules and statistics, in Nightshift Go code with `gonum/stat` and CEL. Detection, prediction, warning and recording never wait on a model, a GPU or Orvex central `[ACCEPTED]`. The libraries are `[PROPOSED]`.
  - Model output is constrained to a JSON schema with an action ID and target from the L1 candidate set, and per-action parameters. The controller validates it again itself (FR-35, FR-67) `[ACCEPTED]`. For hosted requests, HR-1 returns one label from its candidate labels, and HR-2 returns one action ID and one target alias from its candidates, with per-action parameters (privacy-review §6.1, D13) `[ACCEPTED: PRIV]`.
  - Model input, in every mode, is limited to fields L1 selects, with a cap of 4,000 `[GUESS]` tokens (FR-35) `[ACCEPTED]`.
  - Every model call has a 30 s `[GUESS]` timeout. On timeout, error or budget exhaustion, L1 handles the incident and the fallback is audited (NFR-4, FR-77) `[ACCEPTED]`.
  - **Decision budget.** The L1 decision budget is 5 s `[GUESS]`. A model call is capped at 30 s `[GUESS]` and never blocks detection or L1 `[ACCEPTED: ARCH]`.
  - Within 5 min `[GUESS]` of a detected leak, hosted mode for that cluster falls back to local or L1-only mode, an incident is opened, and the customer is notified (FR-72) `[ACCEPTED]`.
  - Local serving is llama.cpp `llama-server`, provisional until a benchmark. vLLM is the alternative if a benchmark requires it `[ACCEPTED: ARCH]`.
  - Local mode is the default. Hosted mode stays off until FR-72's redaction gate passes. L1-only mode is a customer choice (FR-31, FR-72) `[ACCEPTED]`.
  - The cost model uses one 24 GB data-centre-class GPU `[ASSUMPTION]` and one 7B to 14B model class under Apache-2.0 `[ASSUMPTION]`, with no vendor selected `[ACCEPTED: ARCH]`. The cost model uses costing references only, not selections (`docs/economics/cost-model.md` §4.2). Until Phase 7 this read "no vendor and no price" (Phase 7 note, 26 November 2026). No model is claimed to fit 24 GB. NFR-5, NFR-6 and NFR-9 are unmeasured (TD §9.2) `[OPEN]`.

## 3. Modes and where they run

| Mode | Where the model runs | Status |
|---|---|---|
| Local, the default | L2 and L3 on the model server, on the cluster's GPU | `[ACCEPTED: ARCH]` |
| Hosted | L2 on the model server, on the cluster's GPU. Eligible L3 requests go to a hosted model, reached only through the privacy gateway. Off until FR-72's redaction gate passes | Hosted mode `[ACCEPTED]`. Local L2 and the GPU in hosted mode: CM-D1 `[RULING]` (`docs/economics/cost-model.md` §2.1) |
| L1 only | No model. A customer choice | `[ACCEPTED]` |

- **Hosted mode is not GPU-free (CM-D1).** The model server and its GPU stay in the cluster for L2. Only L3 requests leave the cluster, and only for incidents on services on the hosted allowlist (privacy-review D3, D10). Every hosted request is an L3 request. No hosted L2 exists.
- **Local model inference and hosted API inference are distinct.** Local inference runs on the cluster's GPU and sends nothing out. Hosted inference is an API call to the hosted vendor through the privacy gateway, under the §6 field lists of the privacy review (FR-32, FR-33).
- Whether local L2 also serves incidents outside the hosted allowlist in hosted mode is CM-Q9 `[OPEN]`. The privacy review builds no hosted request for those incidents and leaves this open (D10). Until Phase 7 this sentence said that the privacy review gives them L1 diagnosis only (Phase 7 note, 28 November 2026). The per-incident split between L2 and L3 calls is CM-Q8 `[GUESS]`.
- The local model server has no egress `[PROPOSED]`.
- The GPU device plugin runs on the GPU nodes that serve the model server, in local and hosted mode `[PROPOSED]` (CM-D1).

## 4. What leaves the cluster

- Every byte Nightshift sends outside the cluster leaves through the privacy gateway, including calls to a hosted model (AD-22) `[ACCEPTED]`.
- Approval requests and notifications that leave the cluster carry only L1-generated fields and links back to the in-cluster audit trail. Model text is untrusted. It appears only in the in-cluster view, marked as untrusted, and never in a message that leaves the cluster (FR-67, FR-80) `[ACCEPTED]`.

## 5. Latency

All values are `[GUESS]`, and none is measured `[ACCEPTED: ARCH]`.

| Stage | Budget | Source |
|---|---|---|
| Detection | 2 min p95 | NFR-1 |
| Decision | 5 s for L1. A model call is capped at 30 s and never blocks detection or L1 | Farah, ARCH round |

The full latency table is in `architecture.md` §12.

## 6. When the model server fails

| What stops | What keeps running | Detection | Recovery |
|---|---|---|---|
| L2 and L3 `[ACCEPTED]` | L1 handles the incident, fallback audited (FR-77, NFR-4) `[ACCEPTED]` | Fallback recorded in the audit trail and coverage report (FR-77) `[ACCEPTED]` | `[OPEN]` (`architecture.md` A-19) |

In hosted mode, a privacy gateway outage makes hosted L3 unavailable. L1 and local L2 on the in-cluster model server keep running, because the model server needs no egress. FR-77's L3 fallback applies: the summary comes from the template (FR-28), and an incident L1 cannot diagnose is escalated. No request bypasses the gateway (CM-D1, Farah's gateway-outage decision, 25 November 2026) `[ACCEPTED]`. This is distinct from a model-server failure above, where L2 is also unavailable and L1 handles the incident. Which incidents local L2 serves in hosted mode stays CM-Q9 `[OPEN]`. The earlier text read "hosted mode falls back to L1 (FR-77)".

## 7. Open items owned by this document

| # | Item | Section | Status |
|---|---|---|---|
| I-1 | NFR-9, whether a local model fits one 24 GB GPU. No model is claimed to fit | AD-25 | `[OPEN]`, unmeasured |
| I-2 | OD-07, Drain implementation (technology-decisions §9.1) | `technology-decisions.md` §9.1 | `[OPEN]` |
| I-3 | OD-08, the L2 and L3 models (technology-decisions §9.1) | `technology-decisions.md` §9.1 | `[OPEN]` |

NFR-5 and NFR-6 are open items of `architecture.md` (A-16). The model server's recovery is `architecture.md` A-19.
