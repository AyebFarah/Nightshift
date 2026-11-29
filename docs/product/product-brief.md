---
title: "Product Brief: Nightshift"
status: final
---

# Product Brief: Nightshift

| Status | |
|---|---|
| Proposed for production | Everything in this brief |
| Built | Nothing. No prototype is built in this package (PRD section 0) |
| Tested | Nothing yet |
| Still assumed | Everything tagged `[ASSUMPTION]` or `[GUESS]` |

Labels: `[FACT]` comes from the Orvex brief. `[ASSUMPTION]` is my inference or choice. `[GUESS]` is a number with no data behind it.

## Executive summary

Nightshift is an operations agent that runs inside every Quornex cluster. It watches the hardware, Kubernetes and Orvex's platform services. It warns before slow build-ups turn into outages and fixes a short list of well-understood problems on its own. It asks a person before anything risky, and it records everything it reads and changes where the customer can see it.

Orvex plans to run 10,000 clusters `[FACT]`, either on its own bare metal with Orvex Managed Kubernetes (OMK) or on hosted Kubernetes such as EKS. One operations team cannot watch that many clusters by hand. The usual answer, a DevOps team per company, is the cost Quornex promises to take away. Orvex's answer is a strict, tuned configuration on every cluster, with Nightshift looking after it.

This brief does not start from a real incident. It starts from a premise set by the Orvex brief: clusters fail in many small ways. How often they fail at Quornex is not yet known (see Open questions).

## The problem

- **Scale.** Without automation, operations headcount grows with the number of clusters `[ASSUMPTION]`. At 10,000 clusters, that breaks the economics of a managed cloud.
- **Small failures add up.** The Orvex brief names hung network cards and full memory, disks and links `[FACT]`. Most of these build up slowly and could be caught hours early, but nobody is watching each cluster closely enough to notice.
- **Customers feel it last and worst.** When a node's disk fills or a network card hangs, the customer sees a stalled database or queue. They do not see the cause.

## Who this serves

| Who | Role | What they need |
|---|---|---|
| Quornex customers | **Buyers.** They pay for the service `[FACT: "We charge for this service"]` | Workloads stay up. Nothing touches their production without consent. They can see everything Nightshift read and changed, and anything that left the cluster |
| Orvex operators | **First users.** They receive warnings and approve risky changes | Fewer things to watch by hand. Short explanations with evidence. Approval requests they can decide quickly |
| Orvex business (sponsor) | Sponsor | A service with a known, sensible cost per cluster that can be priced |

## The solution

Every problem Nightshift knows about sits in one of three states `[FACT: Orvex brief legend]`: **being watched**, **fixed on its own** or **waiting for a person**.

**One incident, end to end.** The numbers are illustrative.

1. **Monitor.** Disk use on a node is at 82%.
2. **Detect.** That is above the warning threshold and still rising.
3. **Predict.** It is growing about 2% per hour, so the disk will be full in about 9 hours.
4. **Diagnose.** One Orvex platform service is writing logs that are never rotated.
5. **Remediate.** Rotating those logs is on the allowlist and touches only an Orvex platform service, so Nightshift does it alone. If the growth were in a customer's database volume, it would wait for a person.
6. **Verify.** Usage falls and the growth stops. If it does not, Nightshift undoes what it can, stops and calls a person.

The operator and the customer then read: *"Disk on node X would have filled in about 9 hours because service Y's logs were not rotated. Nightshift rotated them, and usage fell from 82% to 61%. No customer workload was touched."*

*v1 note (Phase 7, 28 November 2026).* This walkthrough illustrates the product. In v1, A-1 compresses rotated, closed log files of an Orvex platform service. It frees space but cannot stop an active log from growing, so verification checks that use falls and holds (`docs/reliability/failure-catalogue.md` §4 and TN-5).

**What it may do**

| On its own | Waiting for a person | Never |
|---|---|---|
| Small allowlisted repairs on nodes, hardware and Orvex platform services, such as rotating logs, restarting a stuck platform pod or clearing a full cache | Any change to **customer production**, meaning any workload the customer deploys, including their databases and queues | Run a general shell or any action outside the allowlist |
| Tuning within the limits set by the tested release `[FACT]` | Any risky change | Change configuration beyond those limits. That goes to Orvex as a proposal `[FACT]` |
| | Anything after a failed verification or rollback | Hide or rewrite its own record |
| | | Send raw customer logs to a hosted model |

*v1 note (Phase 7, 28 November 2026).* These examples describe the product. In v1, only A-1, compressing rotated and closed platform log files, runs on its own. A-2 (restart a stuck platform pod) and A-3 (clear a platform cache) are not offered. A-4 on Orvex temporary files, A-5 and A-6 need approval, and A-5 and A-6 stay blocked until IB-1 and IB-2 are solved. A-4 on a customer volume is forbidden (`docs/reliability/failure-catalogue.md` §4 and §10). Farah accepted these classes in the failure catalogue round. PRD revision 8 carries the A-4 and A-6 changes only as proposals in FR-60, whose requirement text is unchanged. Every approval-required action, A-4 on Orvex temporary files included, stays blocked until IB-1 is solved, because no component yet verifies approval signatures. A-6 is cordon and drain. Orvex has not validated any of these classes.

Most customer-visible repairs therefore need approval. When it acts alone, Nightshift mainly works on nodes, hardware and Orvex's platform layer. This is deliberate. The cost is that the time a person takes to approve becomes part of the time to fix.

**How it thinks.** Rules and statistics come first: thresholds, trends and known fixes. A language model is used only where text is messy and the cause is unknown. The model proposes and a fixed policy decides. The model runs either on a GPU inside the cluster, which keeps private data inside, or as a trusted hosted model that sees only redacted text `[FACT]`. Orvex has not named a GPU or a hosted model, so the ones used in the cost model are my choices `[ASSUMPTION]`.

*v1 note (Phase 7, 28 November 2026).* Hosted mode keeps the in-cluster GPU. L2 runs on it, and only eligible L3 requests go to the hosted model (CM-D1, PRD §15 DC-9). Hosted mode is therefore not a GPU-free v1 mode. Running with no GPU means L1-only mode: rules and statistics, with no model (FR-31, NFR-12). Decided by Farah, not validated by Orvex.

**When Nightshift itself fails.** The cluster keeps running without it, and Nightshift never acts on partial information. A watchdog outside the cluster tells Orvex when an agent goes quiet. The customer has a switch that stops all repairs `[ASSUMPTION: design direction, detailed in the architecture]`.

**Ground rules** `[FACT]`. One tool covers both OMK and EKS, including the hardware on bare metal. On EKS, AWS owns the hardware, so hardware problems there are reported, not fixed. Every cluster runs the same tested release. Nightshift holds only the rights it needs.

## What makes this different

The approach is honest about what is borrowed. The landscape notes are in `_bmad-output/planning-artifacts/briefs/brief-nightshift-2026-11-08/addendum.md`. Three of the fourteen rows there are verified, and the rest still have to be checked against their sources.

- **The repair loop is prior art.** Several existing systems already detect a problem, act from an allowlist, verify, limit the damage and escalate to a person: Meta's FBAR, EKS node auto-repair, Medik8s, and the guardrailed remediation in Datadog Bits AI and Komodor. Nightshift reuses that pattern and does not claim to have invented it.
- **Prediction is classic time-series work**, not an AI breakthrough.
- **Keeping data in the cluster** already exists in open source (k8sgpt supports local models). The commercial tools in the landscape notes send logs to their own cloud. Nightshift makes keeping data in the cluster the default.
- **Two bets**, both unproven:
  1. **Fleet learning.** When one cluster meets a new problem, a signed rule makes every cluster ready for it, including other customers' clusters. The landscape search found no public equivalent.
  2. **Plain-language explanations of bare-metal hardware faults**, from the same agent that runs on EKS. Today's hardware tools on bare metal detect faults but explain nothing, and the language-model tools ignore hardware.

## Success criteria

No baseline exists, so every target is a guess to be tested.

| Measure | Target | Label | How to check |
|---|---|---|---|
| Disk and memory build-ups warned at least 1 hour before the critical level | 80% | `[GUESS]` | Replay simulated build-ups in a future build. In production, look at build-ups that reached the critical level |
| Repairs made without a verification step | 0 | `[GUESS]` (a design rule) | Audit trail: every repair record has a verification result |
| Error in the estimated cost per cluster per month | Within 20% | `[GUESS]` | Compare the cost model with measured agent footprint and model usage |
| Load on operators, per cluster per week | Fewer than 3 approval requests and fewer than 1 false alarm | `[GUESS]` | Count approval requests and the warnings operators mark as false in the audit trail |

## Scope

**In.** A design for all eight capabilities on OMK and EKS, a catalogue of 20 failures, and a cost model at 100 and 10,000 clusters with a GPU and with a hosted model. Hosted mode keeps the in-cluster GPU for L2 (see the v1 note under *How it thinks*). No prototype is built in this package (PRD section 0).

**Out.**
- A general shell.
- Changing customer production without approval.
- Configuration changes beyond the tested release.
- Fixing customers' own application bugs. Nightshift reports these `[ASSUMPTION]`.
- Fixing hardware on EKS.

## Vision

If both bets hold, a new kind of incident met by one cluster becomes a signed rule that protects all 10,000. Operations headcount then stops growing with the number of clusters, and customers get a record of every action instead of a black box `[ASSUMPTION]`.

## Open questions

1. **Liability across customers.** If a fleet rule learned from customer A's incident misfires on customer B's cluster, who is responsible? How do customers consent to their incidents feeding shared rules?
2. **Approvals at night.** Who answers approval requests overnight, and what does Nightshift do while it waits? `[ASSUMPTION: raised in drafting]`
3. **Incident rate.** How many incidents happen per cluster per month? This number drives the cost model.
4. **Redaction.** Does redaction catch enough customer data for a hosted model to be acceptable?

The full list is in `research/open-questions.md`.
