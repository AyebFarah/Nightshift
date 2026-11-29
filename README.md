# Nightshift

An AI-assisted operations agent for Quornex Kubernetes clusters, designed to watch the stack, warn before failures, fix a short allowlist of safe problems and ask a person before anything risky.

> **This is a design package, not a working prototype.** Nothing is built, deployed or tested. No PT-n verification scenario has run, and no measurement exists. The PRD (revision 8) has a **CONDITIONAL PASS** exit gate. It is not final and not approved for v1. Its review conditions are not all satisfied, and v1 sign-off is also blocked by 11 open questions. Orvex has validated no decision, and no question has been sent to Orvex.

## Contents

- [The problem](#the-problem)
- [How Nightshift works](#how-nightshift-works)
- [Architecture and deployment models](#architecture-and-deployment-models)
- [Safety, security, privacy and human approval](#safety-security-privacy-and-human-approval)
- [Cost model](#cost-model)
- [Documentation](#documentation)
- [Document checks](#document-checks)
- [Status and limitations](#status-and-limitations)
- [License](#license)
- [Open questions](#open-questions)

## The problem

Orvex plans to run 10,000 Quornex clusters, on its own bare metal with Orvex Managed Kubernetes (OMK) or on hosted Kubernetes such as EKS. Clusters fail in many small ways, such as hung network cards and full memory, disks and links. Companies keep DevOps teams to handle this, and removing that need is the Quornex pitch. One operations team cannot watch 10,000 clusters by hand, so without automation operations headcount grows with the fleet.

Nightshift is the proposed answer: one agent in every cluster, running the same tested release everywhere. It serves three groups:

- **Quornex customers** (buyers) need workloads to stay up, nothing to touch production without consent, and a record of everything Nightshift read, changed or sent out.
- **Orvex operators** (first users) need fewer things to watch and approval requests they can decide quickly from short evidence.
- **The Orvex business** (sponsor) needs a known, sensible cost per cluster.

Full context: [product brief](docs/product/product-brief.md) and [PRD §1–2](docs/product/PRD.md).

## How Nightshift works

Every known problem is in one of three states: **being watched**, **fixed on its own** or **waiting for a person**. Each incident follows one loop: monitor, detect, predict, diagnose, remediate, verify. If verification fails, Nightshift undoes what it can, stops and calls a person.

**Rules first, models second.** Intelligence is tiered, and a model never decides or blocks an action ([intelligence.md](docs/architecture/intelligence.md), AD-25):

- **L1:** rules and statistics. Detection, prediction, warning and recording never wait on a model, a GPU or Orvex central (NFR-12).
- **L2:** a small model, used only where text is messy and the cause is unknown.
- **L3:** a larger local or hosted model.

The model proposes. A fixed, signed policy decides, and a separate executor checks that policy again before acting.

**Model modes.**

| Mode | Where models run | Status |
|---|---|---|
| Local (default) | L2 and L3 on a GPU inside the cluster. No log content leaves the cluster | Accepted as design |
| Hosted | L2 still runs on the in-cluster GPU. Only eligible L3 requests go to a hosted model, as minimised, redacted text through the privacy gateway. **Hosted mode is not GPU-free** (CM-D1, PRD DC-9) | Disabled until the FR-72 redaction gate passes. Also blocked by OQ-4 and OQ-10 |
| L1-only | No model and no GPU. A customer choice (FR-31) | Accepted as design |

Running with no GPU means L1 only: detection, prediction, warnings and the audit trail continue, and there is no model diagnosis. Hosted mode does not remove the GPU.

**What v1 may do on its own.** The product examples are broader. Under the current v1 restrictions in the [failure catalogue](docs/reliability/failure-catalogue.md) (§4 and §10), only allowlist candidate A-1 is automatic: compressing rotated, closed log files of an Orvex platform service.

- A-2 and A-3 are not offered.
- A-4 on Orvex temporary files, A-5 (grow a volume) and A-6 (cordon and drain a node) are approval-required. None of them can run until IB-1 is solved, because no component yet verifies approval signatures. A-5 and A-6 stay blocked until IB-1 and IB-2 are both solved.
- A-4 on a customer volume is forbidden.

Farah accepted these classes in the failure catalogue round. PRD revision 8 carries the A-4 and A-6 changes only as proposals in FR-60, whose requirement text is unchanged. Orvex has not validated any of them.

Most of the 20 catalogued failures are reported, not fixed, in v1. Warning and critical levels are open (OQ-12).

## Architecture and deployment models

![System context](docs/architecture/diagrams/system-context.svg)

The design separates proposing from acting ([architecture.md](docs/architecture/architecture.md)):

- **Per node:** a read-only node agent, the node actuator for host-level actions, a SMART pod on OMK only, and the GPU device plugin on GPU nodes.
- **Per cluster:** the controller (proposes), the executor and credential issuer (enforce policy), at least two executor write gates (an admission webhook that gates only the executor's writes), the audit service, the privacy gateway (the single exit for every byte that leaves the cluster) and, in local and hosted mode, the model server.
- **Central at Orvex:** the approval service, fleet rule and release pipelines, key custody, the lease service and a watchdog that alerts when an agent goes quiet. Central hosting is open.

When Nightshift itself fails, it fails closed. Without the audit service, the executor or the issuer, every action stops. Without a valid remediation lease (4 h `[GUESS]`), no automatic action runs. No failure widens permissions.

**OMK and EKS run one stack** ([deployment-models.md](docs/architecture/deployment-models.md)). The differences are limited to hardware signals, host access and cloud services:

| | OMK | EKS |
|---|---|---|
| Supported nodes | OMK nodes. That every OMK cluster meets Kubernetes 1.30 is an assumption | Managed node groups on EC2 with Amazon Linux only. Fargate, Auto Mode and Bottlerocket are not supported |
| Hardware | Watched and explained. Some confirmed hardware failures have an approval-only candidate action (A-6), blocked until IB-1 and IB-2 are solved | AWS owns the hardware, so hardware faults are reported, not fixed (FR-3). No SMART |
| Host actions (A-1, A-4) | Through the node actuator | Untested on Amazon Linux. Not offered where the actuator does not work |
| Open | CNI, storage class, Kubernetes versions, audit-log access | Egress enforcement depends on the CNI |

The Kubernetes floor is 1.30 on both platforms. Below it, no API-write action runs.

Technology choices and rejected alternatives are in [technology-decisions.md](docs/architecture/technology-decisions.md). Diagrams are in [docs/architecture/diagrams/](docs/architecture/diagrams/) as Mermaid source with SVG and PNG renders.

## Safety, security, privacy and human approval

- **Allowlist only.** Nightshift never runs a general shell or any action outside the allowlist, never tunes beyond the tested release's limits and never hides or rewrites its own record.
- **Customer approval for customer production.** Any change that can affect customer production, including the customer's databases and queues, needs a proof of approval from a customer-designated approver (FR-21, FR-23, UA-4). A cross-boundary action needs the customer's approver plus an Orvex approver or a consent-sufficient policy grant. Every grant starts as co-approval-required, and no grant can be promoted until IB-3's evidence threshold is defined and met.
- **Nightshift waits.** A denied, expired or cancelled request never runs. The incident stays *waiting for a person* and monitoring continues (FR-24). Who answers overnight is OQ-2.
- **Blast-radius limits.** One lock per resource, cooldowns, attempt caps, at most one automatic action per cluster at a time, and staged fleet rollout ([safety-and-fleet-learning.md](docs/architecture/safety-and-fleet-learning.md)).
- **Kill switches.** The customer switch stops all remediation in one or all of their clusters. The Orvex switch covers a cluster, a rule or the fleet. Monitoring and the audit trail keep running.
- **Signed authority.** Releases, rules, leases and revocations are signed. Revocations need 2-of-3 signatures. Who holds those keys is OQ-17.
- **Privacy.** Every outgoing byte passes the privacy gateway. The customer-visible audit trail records what was read, decided, done and sent. Raw customer logs never go to a hosted model ([privacy review](docs/security/privacy-review.md)).
- **Threats.** The [threat model](docs/security/threat-model.md) gives a proposed, untested candidate design for IB-1. IB-2 and IB-3 stay open. Anyone with cluster-admin can bypass the gate (OQ-23).

Every control above is design intent. None is implemented, tested or enforced.

## Cost model

[docs/economics/cost-model.md](docs/economics/cost-model.md) prices the eight FR-46 cells. At base inputs and 10,000 clusters, Nightshift's incremental infrastructure cost is **531.90 USD per cluster a month in local mode and 531.93 USD in hosted mode**. At 100 clusters it is 550.60 and 550.64 USD.

- The in-cluster GPU is about 64% of that cost and runs about 0.009% of the time, a derived figure from `[GUESS]` inputs. It is kept for privacy, not for cost.
- Hosted mode costs about the same as local mode because it keeps the same GPU for L2.
- At the `[GUESS]` base of 20 incidents per cluster a month, operator time is 97.9% of the SM-4 budget. Above about 20.5 incidents it exceeds the budget.

**Limitations.** These are not verified costs. Nothing is measured, and the inputs are `[GUESS]` or `[ASSUMPTION]` values. Every cell is incomplete: known costs such as OMK network, model-weight distribution, the hosted-mode redactor and central high availability are not priced (§16). Some OMK card prices are unconfirmed, prices were read on 24–25 November 2026, the 50/50 EKS/OMK mix is assumed, and who pays most lines is open. GPU and model selection is open (OQ-21). See §17 for the full list.

## Documentation

| Area | Document |
|---|---|
| Product | [Product brief](docs/product/product-brief.md), [PRD](docs/product/PRD.md) (requirements, traceability, verification plan, assumptions, open questions) |
| Architecture | [Architecture](docs/architecture/architecture.md), [deployment models](docs/architecture/deployment-models.md), [intelligence](docs/architecture/intelligence.md), [safety and fleet learning](docs/architecture/safety-and-fleet-learning.md), [technology decisions](docs/architecture/technology-decisions.md), [diagrams](docs/architecture/diagrams/) |
| Reliability | [Failure catalogue](docs/reliability/failure-catalogue.md): 20 failures, allowlist candidates, risky actions, safe states |
| Security | [Privacy review](docs/security/privacy-review.md), [threat model](docs/security/threat-model.md) |
| Economics | [Cost model](docs/economics/cost-model.md) |
| Brief coverage | [COVERAGE.md](docs/COVERAGE.md) maps each question and capability of the Orvex brief to the document that answers it |
| Open items | [research/open-questions.md](research/open-questions.md): open questions, unvalidated assumptions, implementation blockers, deferred design questions |
| AI usage | [AI_LOG.md](AI_LOG.md): how Claude Code and BMAD were used, and which decisions Farah made or overruled |
| Planning record | `_bmad-output/planning-artifacts/`: BMAD working files (reviews, the IR1 architecture decision, cost research, correction reports). Kept as a historical record and not maintained |

The Orvex AI Intern Design Brief is supplied separately and is not kept in this repository.

## Document checks

Two scripts check the documents. Both use the Python standard library only and exit with status 0 when every check passes.

```
python3 research/cost-validation/validate.py   # cost-model arithmetic: 527 checks
python3 research/prd-checks/check_prd.py       # PRD IDs, traceability and the open-questions table
```

- **`validate.py`** recomputes the cost model's figures from its stated inputs and formulas and compares them with the displayed values.
- **`check_prd.py`** checks that every requirement has one trace row with a matching priority, that cited PT and other IDs are defined, that §13 *Blocks* matches §9 *Blocked by*, and that the OQ rows in the PRD and `research/open-questions.md` are identical.

**What they do not prove.** They are verification aids, not part of Nightshift. They show that the documents are internally consistent. They do not show that any requirement is correct, implemented or tested, that the design works, or that the input prices and estimates are right. `validate.py` takes the unit prices as stated and does not check them against their sources.

## Status and limitations

- **Phase.** The design package is complete for review. Phase 7, final consistency and delivery, is in progress ([AI_LOG.md](AI_LOG.md) §2).
- **Built and tested.** Nothing. No prototype or PoC was built (PRD §0, *Scope decision: no prototype*). The PT-n items are scenarios for a future build.
- **PRD.** Revision 8, exit gate CONDITIONAL PASS, not approved for v1. 104 requirements (85 Must, 18 Should, 1 Could).
- **Validation.** Decisions marked accepted are Farah's design decisions. None is validated by Orvex or seen by a customer.
- **Assumptions.** Every `[ASSUMPTION]`, `[GUESS]` and `[OPEN]` label stays in force until measured or decided.
- **Reviews.** Reviews and consistency audits were AI-assisted and done within the same project, so they are not independent.

## License

Copyright 2026 Orvex AI. Licensed under the Apache License 2.0. The full license text is in [LICENSE](LICENSE).

## Open questions

The full list, with owners, affected requirements and status, is in [research/open-questions.md](research/open-questions.md). It has 23 questions: 11 block v1 sign-off, 2 block hosted mode only, and 10 are later investigations that v1 proceeds without (OQ-3, OQ-5 to OQ-9, OQ-19 to OQ-22). No question was sent to Orvex, and no answer is assumed. Each stays open until its named owner decides.

**Questions that block v1 sign-off**

- **OQ-1.** If a fleet rule learned from one customer's incident misfires on another customer's cluster, who is responsible, and how do customers consent?
- **OQ-2.** Who answers approval requests overnight, for Orvex and for each customer, and do customers accept that Nightshift waits?
- **OQ-11.** Who marks an action as risky: Orvex or the failure catalogue?
- **OQ-12.** What are each signal's warning and critical levels, and its warning horizon, in the tested release?
- **OQ-13.** Where do customers read the audit trail and daily summary and use the kill switch: an API, a CLI or a Quornex console page?
- **OQ-14.** Do customers accept the read record, the hash-and-schema recording of telemetry and the structured-only fleet descriptions?
- **OQ-15.** Is a Quornex-managed database, queue or storage instance that serves one customer customer production or an Orvex platform service? Farah decided it is customer-owned, and Orvex has not validated that.
- **OQ-16.** Does Orvex accept that two rows of its illustration, the node-3 drain and the Kafka volume growth, need approval in some cases?
- **OQ-17.** Who at Orvex authorises remediation rules and releases, holds the 2-of-3 signing keys and is on the Orvex approver key roster?
- **OQ-18.** Who is responsible for Orvex platform services while a customer's kill switch is on?
- **OQ-23.** Who holds cluster-admin on Quornex clusters: Orvex staff, the customer or both (OMK and EKS may differ)? The customer-key guarantee holds only against parties without cluster-admin.

**Questions that block hosted mode only**

v1 can ship in local and L1-only modes without these answers, but hosted mode stays disabled.

- **OQ-4.** What catch rate does redaction reach on real logs, and what threshold makes hosted mode acceptable?
- **OQ-10.** What audit evidence will customers require for hosted-model requests?

**Implementation blockers**

Nothing that depends on a blocker may be implemented until it is resolved.

- **IB-1.** How the signed approval message becomes a WebAuthn challenge, and which assertion checks each component applies. No component ships signature verification until this is solved.
- **IB-2.** How the executor write gate links one API write to the exact credential behind it.
- **IB-3.** What evidence a grant needs before it can move from co-approval-required to consent-sufficient. No grant is promoted until this threshold is defined and met.
