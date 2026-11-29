---
title: Nightshift technology decisions
status: draft
baseline: docs/product/PRD.md revision 7 (exit gate CONDITIONAL PASS), the revision this document was written against. Phase 7 notes align it with revision 8
---

# Nightshift technology decisions

| Status | |
|---|---|
| Proposed for production | Every selection in §5. Selections labelled `[ACCEPTED]` are decided. All others are `[RECOMMENDATION]` and stay open under OD-01 |
| Built | Nothing. No prototype or PoC is built in this package (PRD §0, *Scope decision: no prototype*) |
| Tested | Nothing. No technology named here has been installed, benchmarked or run for Nightshift. Every resource, latency and fit statement is unmeasured |
| Verified | Only the external claims marked `[FACT: S-n]`. Every S-n source in §10 was checked at the time of the research |
| Still assumed | Everything marked `[ASSUMPTION]`, every open decision in §9, and every PRD assumption this document inherits (PRD §12) |
| Design assumptions | Cost model inputs in §3.6 and key custody roles in §3.10 are design assumptions |

This document answers the Orvex brief's **Technology** question (`docs/COVERAGE.md`, row 1): *"Which open-source projects would you build on to collect signals, store them, spot trouble and act? What did you reject, and why?"* It covers collection, storage, detection, reasoning, execution, security and observation.

It does not change the PRD. Where a technology cannot meet a PRD requirement as written, §9 records the gap. The requirement is not reworded.

**Labels used in this document**

| Label | Meaning |
|---|---|
| `[FACT: S-n]` | Stated in external source S-n (§10) |
| `[PRD]` | Stated in `docs/product/PRD.md` revision 8, or in a document the PRD cites (ADR-IR1, `research/open-questions.md`) |
| `[ACCEPTED]` | A design decision Farah has already accepted, as recorded in the PRD, ADR-IR1, the IR1 architecture spine's confirmation list or `AI_LOG.md`. This document reuses it and does not reopen it. A label covers only the decision named, not the library, test or wording around it |
| `[ACCEPTED: ARCH]` | A decision of the technology and architecture rounds, recorded in this document, the spine memlog, PRD §15 DC-1 to DC-8, or `research/open-questions.md` UA-8 to UA-11. It covers only the decision named. Values inside it keep their own `[ASSUMPTION]` or `[GUESS]` label |
| `[ACCEPTED: FC]` | A decision of the failure catalogue round, recorded in `docs/reliability/failure-catalogue.md` |
| `[ACCEPTED: PRIV]` | A decision of the privacy review round, D1 to D14, recorded in `docs/security/privacy-review.md` |
| `[ACCEPTED: TM]` | A decision of the threat model round, T1 to T7, recorded in `docs/security/threat-model.md` |
| `[RECOMMENDATION]` | This document's proposal. Not accepted |
| `[ASSUMPTION]` | A reading or choice taken as a basis until confirmed |
| `[OPEN]` | Not decided. Listed in §9 |
| `[NOT VERIFIED]` | A claim the research did not confirm from an official source. It must not be relied on |

A tag names a round of decisions and carries no date. None of these decisions is validated by Orvex. Accepted means decided as design, not implemented or tested.

---

## 1. Purpose and decision principles

### 1.1 Purpose

This document picks the technologies for each Nightshift component named in PRD §3 (*Components*). For each one it:
- says which PRD requirements constrain the choice.
- names a selected option and the alternatives weighed.
- says why the selected option fits the PRD, and what it does not solve.

It is an input to `docs/architecture/architecture.md`, `docs/security/threat-model.md`, `docs/security/privacy-review.md` and `docs/economics/cost-model.md`. These documents now exist. This document was written before them (Phase 7 note, 26 November 2026). Mechanisms the PRD leaves to the architecture (for example IB-2 and DQ-5) stay open here. R5-5 is decided `[ACCEPTED: ARCH]`. The floor is 1.30. Below it, no API-write action runs. Monitoring and host actions continue, and the coverage report says so. Only the assumption that OMK meets 1.30 stays open (§3.9). Where a technology offers a *candidate* mechanism, this document says so, and says that the mechanism is not yet designed or accepted.

### 1.2 Decision principles

These principles are this document's own. They are `[RECOMMENDATION]`, derived from the PRD as cited.

| # | Principle | Why (PRD source) |
|---|---|---|
| P1 | **Fit the separation of duties.** No technology may merge the controller, executor, credential issuer, admission gate and node actuator, or give one of them another's rights | PRD §3 *Components*, FR-38, FR-53, FR-55, FR-68, FR-78, C06 trust-boundaries table |
| P2 | **Small and maintainable.** Prefer one technology that serves several components over one per component. Every in-cluster component is multiplied by 10,000 clusters, and every central component must serve 10,000 | PRD §1, NFR-5, NFR-6, FR-75 |
| P3 | **Write the safety-critical path. Reuse the rest.** The policy check, the classifier, credential issue, the gate and the actuator are small, Nightshift-specific code. Collection, storage, transport and model serving reuse established open-source projects | FR-13, FR-15, FR-51, FR-52, FR-68, FR-78, PRD §11 *Open source* |
| P4 | **Open source is not the same as safe.** Every project is pinned, signed, scanned and run with least privilege. A project's popularity is never a reason in this document | FR-38, FR-54, FR-57 |
| P5 | **Prefer permissive licences** (Apache-2.0, MIT, BSD, MPL-2.0) for anything shipped into 10,000 clusters. A project under AGPL-3.0 or a source-available licence (for example BUSL-1.1) is not selected where a permissive alternative fits. This is an engineering preference, not legal advice. Orvex's legal review decides licence policy | PRD §11 *Open source*, Orvex brief *Ownership* (Apache 2.0 publication) |
| P6 | **No egress except through the privacy gateway.** A technology that phones home, downloads models or ships telemetry by itself must have that behaviour disabled and blocked | FR-31, FR-71 |
| P7 | **Same stack on OMK and EKS.** Differences are limited to what the platform forces: hardware signals, host access and cloud services (§6) | Orvex ground rule *Two kinds of cluster, one tool*, FR-1 to FR-3 |
| P8 | **Degrade to L1.** Nothing in detection, prediction, warning or recording may depend on a model, a GPU or Orvex central | NFR-4, NFR-12, FR-28, FR-77 |
| P9 | **Do not over-claim.** No technology here is said to solve IB-1, IB-2, IB-3, OQ-19 or R5-5. Where a technology is a candidate building block for one of them, that is stated with its limits | Project instructions, PRD §15 |

---

## 2. Requirements that constrain technology choices

This table lists the PRD requirements that most narrow the choices. The baseline is PRD revision 7. Phase 7 note, 28 November 2026: this document was written against revision 7, and its Phase 7 notes align it with PRD revision 8, which records CM-D1 as clarification DC-9 (PRD §0, §15). References to revision 7 are kept as history. The Phase 1 closure changed no requirement ID (PRD §0). §2.1 lists what it changed and where this document reflects it. Revision 7 records the design decisions of the ARCH round as clarifications DC-1 to DC-8 (PRD §15). It changes no requirement text.

| Area | Requirements | Constraint on technology |
|---|---|---|
| Collection | FR-1, FR-2, FR-3, FR-4, FR-5, FR-6 | Disk, inode, memory, CPU and network-link usage on every node, on OMK and EKS. SMART, NIC errors and hangs, ECC and temperature on OMK only. Kubernetes state and events. Metrics and logs from Orvex platform services. A per-node coverage report |
| Node agent limits | NFR-5, NFR-7, NFR-21, FR-55 | At most 100 m CPU and 128 MiB per node `[GUESS]`, enforced as limits. At most 2 GiB of Nightshift disk per node `[GUESS]`. Guaranteed resources and a non-preempting priority class. Read-only |
| Controller limits | NFR-6, NFR-22 | At most 1 CPU and 1 GiB `[GUESS]` without a local model. One acting instance at a time, with fencing tokens |
| Store | NFR-15, NFR-16, NFR-17, NFR-18, NFR-19, FR-34 | Append-only, hash-chained audit trail, anchored outside the cluster every 5 min `[GUESS]`. Customer read within 1 min `[GUESS]`. 13-month retention `[GUESS]`. No action if a record cannot be durably written. Exact payload bytes kept |
| Detect | FR-7, FR-8, FR-9, FR-10, NFR-1, NFR-2, OOS-9 | Linear trend with the PRD's confidence formula (R², point count, fraction present), level-shift restart and the 7-case table. No seasonal or ML forecasting in v1 |
| Reason | FR-27, FR-28, FR-35, FR-49, FR-67, FR-77, NFR-4 | L1 first. Model output in a strict structured format, limited to an L1-built candidate set. 30 s `[GUESS]` timeout. Template fallback |
| Model modes | FR-31, FR-32, FR-33, FR-36, FR-72, FR-74, FR-82, NFR-9, OOS-10, OOS-11, OOS-17 | Local mode by default, on 1 GPU of at most 24 GB `[ASSUMPTION]`, inside the cluster and never shared. Hosted mode only behind the redaction gate. L1-only mode. No training on customer data |
| Act | FR-13, FR-16, FR-19, FR-51, FR-53, FR-61, FR-68, FR-78, NFR-14 | Allowlisted actions only, with no shell. The executor is the only API writer, and the actuator the only host writer. Per-action credentials of at most 15 min `[GUESS]`. Intent records, locks, caps and cooldowns |
| Admission | FR-68, PT-35, R5-5, UA-6 | A validating webhook selected by `matchConditions` for the executor identity only. Match `*` and `*/*` for CREATE, UPDATE, DELETE and CONNECT `[ACCEPTED]`. Fails closed for that identity. Kubernetes floor 1.30 `[ACCEPTED: ARCH]`. That every OMK cluster meets it stays a PRD `[ASSUMPTION]` |
| Sign and verify | FR-41, FR-52, FR-54, FR-56, FR-57, FR-79 | Hardware-backed keys outside every cluster. 2-of-3 `[GUESS]` signatures for releases and remediation rules. Version and expiry on every signed artefact, with rollback refused. Per-tenant approval-token keys. A lease and a remove-only revocation list. Approver signatures over the snapshot hash. Deterministic CBOR snapshot `[ACCEPTED]` (ADR-IR1 §4.2) |
| Egress | FR-71, FR-80, FR-34, NFR-8 | One exit point, enforced by network policy. Schema-only telemetry of at most 1 GB per month `[GUESS]` |
| Fleet | FR-39 to FR-45, FR-56, FR-61, FR-65 | Signed, staged distribution to 10,000 clusters. Withdrawal reaching 99% of online clusters within 15 min `[GUESS]`. Orvex kill switch within 5 min `[GUESS]` |
| Watch Nightshift | FR-6, NFR-11, NFR-13, NFR-20 | An external watchdog with synthetic checks and its own dead-man alert. Reconciliation against the Kubernetes API audit log where readable (OQ-19) |
| Open source | PRD §11 *Open source* | Collection, storage, detection and action building blocks are open source `[FACT: Orvex brief]`. The hosted model is the allowed exception |

Implementation blockers that bound this document `[PRD]`:
- **IB-1.** How the approval message becomes a WebAuthn challenge, and which assertion checks apply. Until it is resolved, no component ships signature verification.
- **IB-2.** How the gate links one API write to the exact issuer credential behind it.
- **IB-3.** The grant promotion threshold. It is undefined, so no grant is promoted.

### 2.1 Phase 1 closure alignment

The Phase 1 closure (PRD §0) applied seven decisions by Farah and a set of alignment fixes. No requirement ID, priority or PT number changed. This table records how each change bears on technology. "Not yet addressed" means that this document does not yet reflect the change. It is not a claim that the change is satisfied.

| Phase 1 closure change `[PRD]` | Requirements | Effect on technology | Where in this document |
|---|---|---|---|
| A rule held for firing on more than 10% of canary clusters never overrides the safety halts | §3 Misfire, FR-43 | Rollout logic only. No technology selected for it | §3.12 *Staged rollout*, OD-21 |
| A grant's promotion to *consent-sufficient* follows staged rollout like other policy changes, plus IB-3, human authorisation and 2-of-3 signatures | FR-56, FR-14, IB-3 | TUF signs and versions the grant. It does not run the stages. The rollout mechanism is not selected | §3.12 *Staged rollout*, TD-16, §9.2, OD-21 |
| The release test runs once per rollout stage | §3 Misfire | Part of the rollout mechanism. Not selected | OD-21 |
| A rule held at 7 days has its attributed actions require approval | FR-43, SM-4 | Needs the hold state in each cluster (R5-3). A signed rule-state document carries it `[ACCEPTED: ARCH]` | §3.10 *Hold state*, §3.11, TD-17, OD-25 |
| FR-72's 95% confidence applies per category | FR-72, OQ-4 | Redactor recall is unmeasured | §3.6, TD-11 (unchanged) |
| *Hosted-mode-only* blocker classification for OQ-4 and OQ-10 | PRD §13 | Hosted mode stays off. No technology change | TD-10 (unchanged) |
| Acted-on warnings are reported per rule. The treatment of unjudged detection-only warnings is unresolved (R5-8) | §3 False warning, R5-8 | Detection reporting only. R5-8 stays open | Not yet addressed (R5-8 belongs to `docs/architecture/safety-and-fleet-learning.md`) |
| Alignment fix: who may release a held rule (a person authorised under FR-40), the three decisions, and the hold SIM | FR-43 | The hold release needs an authenticated signer (R5-3). The authorised person's own signature plus 2-of-3 signatures `[ACCEPTED: ARCH]` | §3.10 *Hold state*, TD-17, OD-25 |
| Alignment fix: no escalation at the canary stage | FR-40 SIM | None | — |
| Alignment fix: the issuer and the executor refuse, and audit, any action that cites a detection-only rule as its trigger | FR-53, FR-68, FR-40 | Needs a trusted way to know a rule is detection-only, and a trigger field on action requests | §3.7 *Detection-only rule enforcement*, §3.8, §3.9, TD-12, TD-14, OD-22 |
| Alignment fix: simulated runs for the release test | FR-56 SIM | Verification method only | — |
| Alignment fix: break-glass use of cluster-admin is anchored | FR-66 TC | Needs a detector for break-glass use. None is selected, and the likely source is the API audit log (OQ-19) | Not yet addressed |
| Alignment fixes: §3 release false-halt figures, §9 row for FR-79, §15 CL-7 row | §3, FR-79, CL-7 | None | — |
| §13 note: no question is sent to Orvex. The design uses the labelled assumption | PRD §13 | ODs that depend on Orvex need a labelled working assumption | Not yet addressed (§9.1) |

---

## 3. Technology stack by component

Each subsection gives: the PRD constraint, the selection (`[RECOMMENDATION]`), why it fits, and what it leaves open. Alternatives are compared in §4, and the summary is in §5.

**Cross-cutting selection: implementation language `[RECOMMENDATION]`.** Every Nightshift-written in-cluster component (node actuator, controller, executor, credential issuer, admission gate, privacy gateway, audit service) and every central service is written in **Go**.
- *Fit.* The Kubernetes client libraries (`client-go`) and the leader-election and admission tooling are Go. Go builds single static binaries, which suit small, signed, minimal images (FR-54). The deterministic CBOR snapshot encoding is `[ACCEPTED]` (one snapshot encoding, confirmed by Farah at IR1, ADR-IR1 §4.2). Separately, ADR-IR1 §4.2 records a one-off encoding test in which the Go library `fxamacker/cbor` v2.10.0 and Python `cbor2` produced the same bytes. That test is evidence for the library, not an accepted decision. The choice of library is `[RECOMMENDATION]`.
- *Limit.* One language for every checking component means one bug in shared code can affect every layer at once (a *common-mode* failure). Only part of this sharing is required:
  - **Accepted for sharing.** The shared impact classifier and the single snapshot encoding (confirmed by Farah at IR1, ADR-IR1 AD-1, AD-7, §4.2). Their common-mode risk is inherent in that decision.
  - **Accepted (ARCH).** The rest of the checking logic goes into the same shared policy core library: authority-class computation, grant lookup and duplicate-key refusal, the effective-mode rule and the detection-only check (§3.7) `[ACCEPTED: ARCH]`. This closes OD-23.
  - The accepted mitigation is the independent second encoder that PT-38 requires (ADR-IR1 used Python `cbor2`) and the grant-hash test vectors that DQ-7 asks for `[ACCEPTED: ARCH]`. Both are test-time checks. They reduce the risk. They do not remove it, and they add no independence at run time. §7 states the effect on the independent checks.
- *Rejected.* Python for in-cluster components: a larger runtime and dependency surface per image. Rust: memory-safe and small, but it would split the shared classifier and snapshot code across two languages, which DQ-7 and PT-38 would then have to keep consistent.

### 3.1 Node-level collection and monitoring

**Constraint.** FR-1, FR-2, FR-3, FR-6, NFR-5, NFR-7, NFR-21, FR-55. The node agent is read-only and runs as a DaemonSet on every node `[PRD]`.

**Selection `[RECOMMENDATION]`.** The node agent is one DaemonSet pod with `node_exporter` and Fluent Bit. SMART runs in a separate pod (see *Privilege model*). All these containers are read-only:

| Container | Signals | Platform | Licence |
|---|---|---|---|
| **Prometheus `node_exporter`** | Disk (`filesystem`, including inode counts `node_filesystem_files` and `node_filesystem_files_free`), memory (`meminfo`), CPU (`cpu`), network link (`netdev`), ECC/EDAC (`edac`), temperature (`hwmon`), NIC statistics (`ethtool`) | OMK and EKS. `edac`, `hwmon` and `ethtool` matter on OMK only | Apache-2.0 `[FACT: S-20]` |
| **`smartctl_exporter`** (prometheus-community), which wraps `smartctl` from smartmontools | SMART disk health | OMK only | Exporter Apache-2.0. smartmontools GPL-2.0-or-later `[FACT: S-21, S-22]` |
| **Fluent Bit** (`tail` and `systemd` inputs, `kubernetes` filter) | Logs of Orvex platform services and node system services (§3.3) | OMK and EKS | Apache-2.0 `[FACT: S-26]` |

- `cpu`, `edac`, `filesystem`, `hwmon`, `meminfo` and `netdev` are enabled by default in `node_exporter`. `ethtool` is disabled by default and must be enabled explicitly for NIC error counters `[FACT: S-20]`.
- `smartctl_exporter` needs smartmontools 7.0 or later for JSON output `[FACT: S-21]`.

**Privilege model `[ACCEPTED: ARCH]`.** Telemetry needs only read access. Host writes belong to the node actuator alone (FR-78, §3.8).
- `node_exporter` and Fluent Bit run unprivileged. Each has a read-only root filesystem, `seccomp: RuntimeDefault`, all capabilities dropped and only read-only mounts. Fluent Bit keeps its position database in an `emptyDir` volume, not on a host path.
- SMART runs in its own minimal pod on OMK. The pod has its own ServiceAccount and mounts no token. It has no egress, and it accepts only the Prometheus scrape. It gets only the device access and the capability that SMART reads need. It never runs with `privileged: true`.
- If SMART cannot work without `privileged: true` on some hardware, SMART is switched off on that hardware. The coverage report shows it as not available. The FR-2 gap is recorded in §9.2, under the PRD §14 rule that a capability is switched off when its Must cannot be met. FR-2 is not changed.
- Redfish and other out-of-band sources stay a later option (OQ-5).
- Which device access and capability SMART reads need per disk type is not yet established `[OPEN]`. Whether the `ethtool` and `netdev` collectors work with all capabilities dropped is not established either `[OPEN]`.

**Why it fits.**
- These are the standard read-only collectors for the Linux `/proc` and `/sys` signals FR-1 and FR-2 name. Nightshift writes no hardware-reading code of its own.
- One collector set on both platforms (P7). On EKS the hardware collectors are simply not deployed, and the coverage report marks hardware *not available* (FR-3, FR-6).
- The coverage report (FR-6) is built from the in-cluster Prometheus's own scrape status (`up` per target), so a removed exporter shows as *missing* without extra code.

**What it does not solve.**
- **NFR-5 is unmeasured.** Whether three containers fit within 100 m CPU and 128 MiB per node `[GUESS]` is unknown. This document states no resource figure for any of them. BENCH or TC must measure it (§8, OD-02).
- **NIC "hangs" (FR-2) are not a single exporter metric.** A hang has to be inferred from counters (resets, TX timeouts, link flaps) and kernel log lines. Whether the inference is reliable per NIC model is part of OQ-5 and `docs/reliability/failure-catalogue.md`.
- **The `edac` collector's ECC coverage** depends on the kernel EDAC driver for each memory controller. The README does not say it covers ECC on every platform `[NOT VERIFIED]`. This is part of OQ-5.
- **Privilege.** The `smartctl_exporter` README's minimal example runs it `privileged: true` as root, and states no narrower requirement `[FACT: S-21]`. A privileged container can write to the host, which would break FR-55 and FR-78. The privilege model above therefore forbids `privileged: true`. Whether SMART works on Orvex hardware without it is unknown until tested (OQ-5, §9.2).
- **Out-of-band hardware data (BMC, IPMI, Redfish)** is not selected. It is a possible later source for OMK hardware signals, and it needs per-vendor work (OQ-5).

### 3.2 Kubernetes API and cluster-state collection

**Constraint.** FR-4 (node conditions, pod restarts, OOM kills, PV status, certificate expiry, etcd latency where visible), FR-51 (live impact), FR-63 (other controllers), NFR-1.

**Selection `[RECOMMENDATION]`.** The cluster controller uses **`client-go` shared informers** (watch and cache) for Nodes, Pods, PersistentVolumes, PersistentVolumeClaims, Events and the owner and annotation metadata FR-63 needs. The executor, credential issuer and gate each read the same objects with their own read-only identities, because each judges live impact itself (FR-51, FR-53, FR-68).

**Controller RBAC `[ACCEPTED: ARCH]`.** The controller has read-only RBAC. It holds `get`, `list` and `watch` on the objects above, plus the owner kinds FR-63 needs. It holds no write verb and no Lease. It reads no Secrets (OD-05). Its single-acting rule uses a fencing epoch from the audit service, not a Kubernetes Lease (§3.8).

**Why it fits.**
- The controller needs live object state anyway, to judge impact and blast radius (FR-51). A separate state-to-metrics exporter would add a component without removing that need.
- Watches give event-driven detection in seconds, which leaves margin within NFR-1's 2 min `[GUESS]`.

**Rejected or deferred.** `kube-state-metrics` (Apache-2.0) generates metrics about object state `[FACT: S-25]`. It is not selected for v1 because the controller already watches those objects (P2). It remains an option if the failure catalogue needs long histories of object state in the metrics store.

**What it does not solve.**
- **Certificate expiry.** Reading TLS Secrets would give Nightshift private keys. That breaks least privilege (FR-38). The source for certificate expiry (for example kubelet or API server metrics, or cert-manager status where present) is `[OPEN]` (OD-05).
- **etcd latency.** It is readable on OMK only if OMK exposes etcd or API server storage metrics to Nightshift. On EKS the control plane is AWS-owned (FR-3). Visibility on both platforms is `[OPEN]`.
- **API audit log (NFR-20, OQ-19).** See §3.13 and §6.

### 3.3 Metrics, logs and event storage

**Constraint.** FR-5, FR-8 (a 6 h `[GUESS]` fit window), NFR-7, NFR-18, NFR-19, FR-34, NFR-15 (read records). Logs carry customer data (C06).

**Selection, metrics `[RECOMMENDATION]`.** A **Nightshift-owned Prometheus server** per cluster (Apache-2.0) scrapes the node agents, Nightshift's own components and the platform services' metrics endpoints. It is separate from any Prometheus that Orvex or the customer already runs.
- It is a full server, not Agent mode. Agent mode "disables querying, alerting, and local storage" `[FACT: S-23]`, and the controller must query recent points to fit trends.
- Retention is short and bounded: at least the 6 h fit window `[GUESS]` plus margin for evidence and replay. The value is set by the architecture within NFR-18's privacy decision `[OPEN]`. Phase 7 note, 26 November 2026: `privacy-review.md` §4.1 sets Nightshift Prometheus to 7 days `[GUESS]`.

**Selection, logs `[RECOMMENDATION]`.** **Fluent Bit** on each node tails only:
- the container log files of Orvex platform-service pods, matched by path and namespace.
- node system services through the `systemd` input.

It forwards them to the controller's **bounded log buffer**, a size- and time-capped store inside the controller's volume. **No general log database is deployed in v1.**
- *Why.* L1 needs recent platform-service logs for detection and diagnosis, and L2/L3 need short excerpts selected by L1 (FR-35). None of the requirements needs searchable long-term log history. Every stored log line is customer-data exposure (C06), so the smallest store that works is chosen.
- *Retention.* Set by the privacy review (NFR-18) `[OPEN]`. Phase 7 note, 26 November 2026: `privacy-review.md` §4.1 sets the controller log buffer to 24 h `[GUESS]`.

**Selection, events `[RECOMMENDATION]`.** Kubernetes Events are consumed live by the controller's informer (§3.2). They are not stored separately. Incidents built from them go to the audit trail (§3.11).

**Rejected.**
- **Grafana Loki** (AGPL-3.0) `[FACT: S-28]`: a full log store is not needed (above), and its licence is AGPL (P5).
- **Promtail**: end of life, per the Grafana documentation `[FACT: S-29]`.
- **VictoriaMetrics single-node** (Apache-2.0) `[FACT: S-30]`: a credible alternative to Prometheus for metrics. It is kept as the fallback if BENCH shows that Prometheus does not fit NFR-6 at the reference or large cluster size.
- **VictoriaLogs** (Apache-2.0) `[FACT: S-30]`: kept as the option if the failure catalogue shows that diagnosis needs log history beyond the buffer.
- **OpenTelemetry Collector** (Apache-2.0, `hostmetrics` and `filelog` receivers, both beta) `[FACT: S-31]`: one binary could replace both `node_exporter` and Fluent Bit. It is not selected because its hostmetrics receiver does not cover the OMK hardware signals (EDAC, hwmon, ethtool, SMART), so `node_exporter` and `smartctl_exporter` would still be needed. Its receivers are beta. Revisit if NFR-5 cannot be met with separate containers.
- **Vector** (MPL-2.0) `[FACT: S-33]`: a viable alternative to Fluent Bit. It is not selected because Fluent Bit's `kubernetes` filter covers the need `[FACT: S-26]` and it adds nothing the PRD requires.

**What it does not solve.**
- **Read records (NFR-15).** Neither Prometheus nor Fluent Bit writes audit records. Nightshift must emit one read record per source and signal type per 5 min `[GUESS]` interval. The proposed sources are Prometheus's scrape-target state and the Fluent Bit forwarder's per-source counters. The mechanism is `[OPEN]` (OD-06).
- **Node-level log access is broad.** To tail platform-service logs, Fluent Bit mounts the node's container log directory. That directory also holds customer pods' logs. Path filters limit what is read, but the mount gives *access* to everything there. This is a privacy-review and threat-model item (§7).
- **Audit-outage buffering.** NFR-19 buffers read records within NFR-7's cap. Sizing is `[OPEN]`.

### 3.4 Detection and prediction

**Constraint.** FR-7 to FR-11, NFR-1, NFR-2, NFR-4, NFR-12, OOS-9, PRD §3 (*Confidence*, *Low confidence*, *Severity*).

**Selection `[RECOMMENDATION]`.**
- **L1 detection and prediction are Nightshift Go code in the controller.** The code implements the PRD's definitions exactly: threshold crossing (FR-7), a linear trend with time to critical = (critical − current) ÷ growth rate (FR-8), prediction confidence = R² × min(1, n ÷ 30) × fraction of expected points present, the level-shift restart, and the 7 cases of FR-9.
- **Statistics library: `gonum/stat`** (BSD-3-Clause), which provides `LinearRegression` and `RSquared` `[FACT: S-42]`.
- **Rule expressions: CEL (`cel-go`, Apache-2.0).** Allowlist preconditions, L1 detection rules and fleet-rule detections are written as CEL expressions over typed signal values. CEL is "not Turing-complete" and "evaluates in linear time" `[FACT: S-43]`. Kubernetes uses it for validation and policy rules `[FACT: S-44]`.
- **Log signals for L1: template mining with the Drain algorithm.** Drain turns a log stream into templates (clusters) with a fixed-depth parse tree `[FACT: S-41]`. New, rare or bursting templates become L1 signals without a model. The reference implementation, Drain3, is MIT-licensed Python. Whether to port the algorithm to Go or run Drain3 in a sidecar is `[OPEN]` (OD-07).

**Why it fits.**
- FR-10 needs the evidence points, and the PRD's confidence formula needs R², the point count and the fraction of points present. Owning the fit code makes all three visible and testable against PT-15.
- CEL lets fleet rules carry *data* (expressions) instead of code, with bounded cost. That suits signed rules received from Orvex central (FR-41, FR-42).
- Nothing here needs a model, a GPU or Orvex central (NFR-12, P8).

**Rejected.**
- **PromQL `predict_linear` as the decision engine.** It uses simple linear regression `[FACT: S-24]`, but returns no R², point count or missing-point fraction. It therefore cannot produce the PRD's confidence value, the FR-9 level-shift behaviour or FR-10's evidence.
- **Seasonal or ML forecasting** (for example Prophet-style models): out of scope for v1 (OOS-9). It is revisited only through OQ-6.
- **Prometheus alerting rules plus Alertmanager as the incident engine.** They cannot apply the PRD's severity, confidence and escalation rules. Alertmanager would also send notifications outside the privacy gateway (FR-71).
- **Rego or a general scripting language (Lua, JavaScript) for rules.** See §3.7. A Turing-complete rule language in signed fleet rules gives a malicious or faulty rule unbounded cost.

**What it does not solve.** Accuracy. Whether linear prediction meets NFR-2 is OQ-6. Thresholds and horizons are OQ-12. CEL does not by itself enforce FR-42's narrowing-only rule. That is a schema check at the pipeline and at load (§3.7).

### 3.5 L1, L2 and L3 intelligence

**Constraint.** FR-27, FR-28, FR-35, FR-49, FR-67, FR-77, NFR-4, PRD §3 (*Intelligence level*, *Diagnosis confidence*).

**Selection `[RECOMMENDATION]`.**

| Level | What it is | Technology |
|---|---|---|
| L1 | Rules and statistics | §3.4 (Go, `gonum/stat`, CEL, Drain-style templates). Summaries from fixed templates (Go `text/template`) for FR-28 |
| L2 | A small model for log understanding | A small open-weight model served by the in-cluster model server (§3.6). Its use depends on OQ-8 |
| L3 | A larger model | A larger open-weight model on the same GPU (local mode), or the hosted model through the privacy gateway (hosted mode) |

- **Model output contract.** The model server is required to produce output constrained to a JSON schema. The schema allows only an action ID and a target drawn from the L1 candidate set, and per-action parameters (FR-35, FR-67). The controller then validates the output again against the same schema and the candidate set, and does not rely on the server's constraint. Model-written text is stored only for the in-cluster view, marked untrusted (FR-67, FR-80).
- **Timeout and fallback.** Every model call is wrapped with the 30 s `[GUESS]` timeout (NFR-4). On timeout, error or budget exhaustion (FR-50), L1 handles the incident and the fallback is audited (FR-77).

**Why it fits.** Constrained decoding reduces malformed output. The controller's own validation is the actual control, as FR-35 requires, so the design does not depend on any model server's constraint being correct.

**What it does not solve.**
- Whether a small local model is good enough for L2 is OQ-8. PT-27 (optional) and an evaluation answer it, and neither has run.
- Prompt injection is limited by design (FR-67: candidate set, schema, L1-generated outgoing fields), not by the model or the server. PT-25 tests it, and it has not run.

### 3.6 Model serving: local GPU and hosted model

**Constraint.** FR-31, FR-32, FR-33, FR-36, FR-72, FR-74, FR-82, NFR-9 (1 GPU of at most 24 GB `[ASSUMPTION]`), OOS-10, OOS-11, OOS-17, OQ-7, OQ-8, OQ-21.

**Selection, local serving `[ACCEPTED: ARCH]`, provisional until BENCH.** **llama.cpp `llama-server`** (MIT) `[FACT: S-36]`. vLLM is the alternative if a benchmark requires it.
- It provides OpenAI-compatible chat-completion routes, and constrains output with a JSON schema (`json_schema`, `response_format`) or a GBNF grammar `[FACT: S-36]`.
- *Why it fits.* FR-49 caps model calls at 3 `[GUESS]` per incident, so the expected request rate per cluster is low. The throughput features of batch-serving engines are then of little value, and a single small server process is easier to run on 10,000 clusters (P2).
- It runs one or more models on the cluster's own GPU. L2 and L3 share it, as FR-74 describes.

**Alternative kept: vLLM** (Apache-2.0) `[FACT: S-34]`. It supports structured outputs with a JSON schema and an OpenAI-compatible server.
- It replaces llama.cpp only if a benchmark requires it, for example because the chosen models need it or request concurrency is higher than assumed `[ACCEPTED: ARCH]`.
- Its documented default `gpu_memory_utilization` is "1.0 with the extensible KV cache … and 0.92 otherwise" `[FACT: S-35]`. That matters if customer workloads are to share the GPU (FR-74).

**Rejected: Ollama** (MIT) `[FACT: S-37]`. It wraps the same class of runtime with a model-management layer Nightshift does not need. Model weights must arrive only as signed release artefacts (FR-54), never by pull from the internet (P6).

**GPU enablement.**
- *OMK.* NVIDIA GPU Operator and `k8s-device-plugin`, both Apache-2.0 `[FACT: S-48, S-49]`.
- *EKS.* The EKS-optimised accelerated AMIs include the NVIDIA driver. The AL2023 NVIDIA AMIs need the NVIDIA device plugin installed separately, and the Bottlerocket NVIDIA AMIs include it `[FACT: S-18]`. v1 supports managed node groups on EC2 with Amazon Linux only (§6). Nightshift therefore installs the device plugin on AL2023 GPU nodes.

**Model weights `[RECOMMENDATION]`.** Only open-weight models under a permissive licence are candidates (P5). Licences as stated on the official model cards `[FACT: S-52]`:

| Candidate family | Licence | Status here |
|---|---|---|
| Qwen3 | Apache-2.0 | Candidate |
| Mistral Small 3.2 | Apache-2.0 | Candidate |
| IBM Granite 3.3 / 4.0 | Apache-2.0 | Candidate |
| Microsoft Phi-4 | MIT | Candidate |
| OpenAI gpt-oss-20b | Apache-2.0, plus a usage policy file | Candidate |
| Google Gemma 4 | Apache-2.0 (Hugging Face metadata only, model card text `[NOT VERIFIED]`) | Candidate, licence to re-check |
| Google Gemma 3 | Gemma Terms of Use (custom, with a prohibited-use policy) | Not preferred (P5) |
| Meta Llama 3.1 / 4 | Custom Llama licences (attribution requirement, acceptable-use policy, separate licence above 700 million monthly active users) | Not preferred (P5) |

No candidate is selected. **This document makes no claim that any of them fits 24 GB, meets L2 or L3 quality, or runs at a given speed.** The choice depends on OQ-8, PT-27 and BENCH (NFR-9). None has run.

**Cost-model inputs `[ACCEPTED: ARCH]`.** The cost model uses one 24 GB data-centre-class GPU per cluster `[ASSUMPTION]` and one model class of 7B to 14B parameters under Apache-2.0 `[ASSUMPTION]`. No vendor and no price is named here. These inputs select no model and no GPU product. OQ-21 stays open.

**Selection, hosted model `[OPEN]`.** No hosted-model vendor is selected. Orvex has not named one (OQ-21). The selection criteria are `[RECOMMENDATION]`:
1. Contractual terms on no training on inputs and on data retention (OOS-10). These must be read in the contract, not taken from marketing pages.
2. Processing region and sub-processors acceptable to customers (OQ-10).
3. Structured-output support, so that FR-35 and FR-67 hold with the same validation as local mode.
4. Reachability from the privacy gateway only, by a fixed endpoint (FR-71).
5. The audit evidence customers will require (OQ-10).

Hosted mode stays off until FR-72's redaction gate passes (OQ-4).

**Redactor in the privacy gateway (hosted mode only) `[RECOMMENDATION, candidate]`.** The first control is field minimisation: only the fields of each request type's approved list are sent (FR-33). Redaction is the second control. Candidates:
- **Presidio** (MIT): detects and anonymises PII with NER, regular expressions, rule logic and checksums. It uses spaCy or Stanza `[FACT: S-38]`.
- **gitleaks** (MIT) rule sets for secrets and keys `[FACT: S-39]`.
- **trufflehog** is AGPL-3.0 `[FACT: S-40]` and is not selected for embedding (P5).

Presidio is Python with NLP models, which adds a runtime and memory to the gateway. Whether any combination reaches FR-72's 99% lower-bound recall per category is OQ-4, and nothing is measured.

### 3.7 Policy engine and allowlist

**Constraint.** FR-13, FR-14, FR-15, FR-42, FR-51, FR-52, FR-56, FR-58, FR-60, FR-64, PT-32, PT-38, PT-39, DQ-1, DQ-7. The controller's evaluation is advisory. The executor's evaluation of the same signed bundle is authoritative. The issuer, gate and actuator check independently `[PRD]`.

**Selection `[RECOMMENDATION]`.**
- **Policy data** is one signed, versioned bundle: the allowlist entries (every FR-14 field), the policy grants (schema `nightshift.policy-grant.v1`: Farah approved the AD-3 direction for PRD revision 4, ADR-IR1 §4.2, so the schema is not an accepted decision), the signed ownership map, the thresholds and tuning limits, and the CEL precondition expressions.
- **Policy logic** is one Go library ("policy core"), compiled into the controller, executor, credential issuer, gate and actuator. Changing it is a release change (FR-56 lists the impact classifier and snapshot schema as release content). Its contents have two different statuses:
  - `[ACCEPTED]`: the shared impact classifier and the snapshot encoder and decoder (shared classifier and one snapshot encoding, confirmed by Farah at IR1, ADR-IR1 AD-1, AD-7, §4.2).
  - `[ACCEPTED: ARCH]`: the authority-class computation, the grant lookup and duplicate-key refusal, the effective-mode rule and the detection-only check below. The PRD requires each checker to make these checks itself (FR-53, FR-68, FR-78). It does not require one shared implementation. The shared library is accepted, with PT-38's second-language encoder and DQ-7's grant-hash test vectors as the mitigation. OD-23 is closed.
- **Encoding.** Deterministic CBOR under the ADR-IR1 §4.2 profile `[ACCEPTED: ADR-IR1 §4.2]`, using `fxamacker/cbor` (MIT) with `CoreDetEncOptions()` `[RECOMMENDATION]` `[FACT: S-63, S-64]`. Snapshot and grant hashes are SHA-256.
- **Detection-only rule enforcement (FR-40, FR-53, FR-68).** FR-53 and FR-68 require the credential issuer and the executor each to refuse, and audit, any action that cites a detection-only rule as its trigger.
  - *Identifying a detection-only rule `[ACCEPTED: ARCH]`.* A rule's class comes from its TUF path, never from a field inside the rule. One TUF repository has two terminating delegated roles on paths that never overlap: `rules/detection` and `rules/remediation` (§3.10). A rule under `rules/detection` is detection-only. A rule under `rules/remediation` is a remediation rule and needs 2-of-3 signatures (FR-40, FR-57).
  - *Schema by path `[ACCEPTED: ARCH]`.* TUF does not read the content of a target file. It checks only hashes and lengths `[FACT: S-53]`. The cluster loader therefore enforces a strict detection-only schema on every rule under `rules/detection`. That schema allows no action reference, no severity raise, no escalation and no precondition hook. The loader refuses and audits any rule that breaks it.
  - *Rule ID conflicts `[ACCEPTED: ARCH]`.* Each checker builds its own set of detection-only rule IDs from the metadata it has verified itself. The loader refuses a rule ID that appears under both paths, and audits the refusal.
  - *Trigger field `[ASSUMPTION: mechanism]`.* Every action request carries a trigger field: either *L1's own detection*, which cites no fleet rule (FR-40), or one fleet-rule ID. The PRD does not define this field. The ADR-IR1 snapshot schema has no trigger field. How the trigger is carried is OD-22.
  - *Refusal `[RECOMMENDATION]`.* The library returns a refusal when the cited trigger is in the detection-only set. It also refuses when the cited rule ID is unknown to the checker, because an unknown rule cannot be shown to be a remediation rule.
  - *What it does not cover.* The check catches an action that **cites** a detection-only rule. It cannot catch a compromised controller that omits the citation and presents the action as L1's own. Such an action is not blocked by this check. It gets the full normal checks that FR-40 requires for any L1 action: policy class and impact (FR-51), the executor's, issuer's and actuator's own checks, the lease and, where needed, approval.
- **Schema validation at load** rejects any entry missing an FR-14 field, an *irreversible* entry marked automatic, and any fleet rule that would relax a threshold, precondition, verification check, cooldown or cap, or move an action to a less strict class (FR-42, PT-32).

**Why it fits.**
- One library means one classifier, as ADR-IR1 requires, and removes disagreements caused by two implementations of the same rule. The cost is that the checkers then also share every bug in that library (§7, *Common-mode failure*). A remaining disagreement between controller and executor (for example from different bundle versions) is still a refusal plus an Orvex alert (PRD §3).
- Keeping logic in versioned release code and policy in signed data matches FR-56: changes to the classifier go through a release, while thresholds and grants are policy data.

**Rejected.**
- **Open Policy Agent / Rego** (Apache-2.0, CNCF graduated, signed bundles supported) `[FACT: S-45, S-46]`. A strong general engine. Not selected because:
  - it adds a second policy language and runtime to five components, while the classifier must stay in release-controlled code anyway.
  - OPA's bundle signing applies only if signing is configured ("unsigned bundles still activate" without a `signing` configuration) and "delta bundles do not support bundle signing" `[FACT: S-45]`, so Nightshift's own signature check (§3.10) would be needed in any case.
- **Cedar** (Apache-2.0) `[FACT: S-47]`. An authorisation language for principal-action-resource permissions. Nightshift's decision is about live impact and blast radius, not about who may call what, so the model does not fit.
- **Kyverno or OPA Gatekeeper as the policy engine.** Both are admission-time engines for Kubernetes objects. Nightshift's policy also governs host actions and approvals outside the API path.

**What it does not solve.** DQ-1 (whether the grant hash covers the selector definition), DQ-2 (which bundle the approval service uses during rollout) and DQ-7 (grant-hash test vectors across languages) remain open. The common-mode risk of one shared library is a stated limitation (§3 *Cross-cutting*, §7). The library holds all the checking logic listed above `[ACCEPTED: ARCH]`. How the trigger of an action is carried is open (OD-22).

### 3.8 Executor and node actuator

**Constraint.** FR-13, FR-16, FR-19, FR-26, FR-53, FR-55, FR-58, FR-61, FR-68, FR-78, FR-79, NFR-10, NFR-14, NFR-21, NFR-22, DQ-5.

**Selection `[RECOMMENDATION]`.**
- **Executor.** A Go Deployment with its own ServiceAccount. It calls the Kubernetes API through `client-go`. It has no standing write credential (FR-53).
- **Executor login to the Kubernetes API `[ACCEPTED: ARCH]`.**
  - The Kubernetes API server accepts only its own authentication methods, such as X.509 client certificates and bearer tokens. It does not accept a COSE credential.
  - The executor logs in with a short-lived service account token from the TokenRequest API. The credential issuer mints it for the executor ServiceAccount, one per action. A TokenRequest token lives at least 600 s `[FACT: S-5]`, within FR-53's 15 min `[GUESS]`.
  - The executor pod does not auto-mount a token (`automountServiceAccountToken: false`).
  - The issuer holds `create` on `serviceaccounts/token`, limited by `resourceNames` to the executor ServiceAccount.
  - Authentication says who calls. The executor ServiceAccount's RBAC limits what it may do to the allowlisted verbs and resources. The executor write gate checks each write against its approval or automatic credential (FR-68).
  - A token carries the whole RBAC of the ServiceAccount and can be used more than once in its life. The gate, not the token, must scope it to one action. Linking a write to the exact credential behind it is IB-2, which stays open (§3.9).
- **Node actuator.** A Go DaemonSet, separate from the node agent, with its own identity. Each allowlisted host action is a Go function. A-1, for example, uses the Go standard library for compression and checksums. **No `sh`, no `bash` and no generic `exec` call exist in the actuator image or code path** (FR-13, FR-78, checked by INS).
- **Executor-to-actuator transport.** gRPC (Apache-2.0) over mutual TLS `[FACT: S-81]`. Each request carries one single-action command, the issuer's credential and, for approved actions, the snapshot bytes. That last point is `[ASSUMPTION: mechanism]`, as in FR-78 (g) and DQ-5.
- **Nightshift authorisation record.** The issuer also signs a COSE_Sign1 structure (RFC 9052) over deterministic CBOR `[FACT: S-65]`, with `veraison/go-cose` (MPL-2.0) `[FACT: S-66]`. It is Nightshift's internal authorisation record for one action `[ACCEPTED: ARCH]`. The executor, the node actuator and the gate read it. It is not an API login. This keeps every signed in-cluster object in the same encoding family as the snapshot.
- **Intent records (NFR-14)** are written to the audit service (§3.11) before each step, so that the record and the audit trail share one durable store, and NFR-19 applies to both.
- **Locks and fencing (FR-19, FR-61, NFR-22) `[ACCEPTED: ARCH]`.** This is a design to be specified in `docs/architecture/architecture.md` and tested by the NFR-22 failover test. It is not proven. Phase 7 note, 26 November 2026: `architecture.md` now exists.
  - The controller uses no Kubernetes Lease. `client-go` leader election would need write rights on a Lease. Its package also states: "This implementation does not guarantee that only one client is acting as a leader (a.k.a. fencing)" `[FACT: S-7]`.
  - At most one controller acts, through a fencing epoch from the audit service. The audit service stores epochs durably and issues them in strictly increasing order.
  - Each epoch has a time to live. A new controller waits for the previous epoch to expire, unless the old pod is confirmed gone.
  - The audit service rejects writes from a non-current epoch. NFR-19 forbids any action without an acknowledged audit record, so a stale controller cannot act.
  - The executor and the issuer also reject any request carrying an epoch lower than the highest they have accepted.
  - Per-resource locks are held by the executor in the same durable store.
- **RBAC exceptions for FR-38 inspection `[ACCEPTED: ARCH]`.** FR-38's inspection allows these permissions. Each is listed in the RBAC matrix:
  - `create` on `tokenreviews` and `subjectaccessreviews`, for the components that check callers. These requests store nothing.
  - The issuer's `create` on `serviceaccounts/token`, limited by `resourceNames` to the executor ServiceAccount. It is the credential-issue function.
- **Refusing an action that cites a detection-only rule (FR-68 for the executor, FR-53 for the issuer) `[RECOMMENDATION]`.**
  - **Order.** The executor runs the detection-only check (§3.7) before its other FR-68 checks and before it asks the issuer for a credential.
  - **Executor.** If the cited trigger is a detection-only rule or an unknown rule ID, the executor refuses the action. It writes an audit record naming the action, the target, the cited rule ID and the reason, and it does not call the issuer.
  - **Issuer.** The issuer runs the same check again, from its own verified copy of the rule metadata. It does not trust the executor's result. It refuses and audits in the same way, and issues no credential.
  - **Audit records.** Both are written to the audit service (§3.11). If a refusal record cannot be written durably, no action follows in any case (NFR-19).
  - **Traceability.** FR-53 (issuer), FR-68 (executor) and FR-40 (the SIM: such a request "is refused by the executor and by the issuer, and audited").
- **Priority (NFR-21).** A dedicated PriorityClass with `preemptionPolicy: Never` (stable since Kubernetes 1.24). Pods of such a class "cannot preempt other pods" `[FACT: S-6]`. Requests equal limits for guaranteed resources.

**Why it fits.** The executor and actuator are deliberately small and Nightshift-specific (P3). Every check FR-68 and FR-78 list is code that can be inspected. The transport and credential format reuse standards, not new protocols.

**What it does not solve.**
- **NFR-21 is not fully met by a PriorityClass.** `preemptionPolicy: Never` prevents Nightshift from pre-empting customer pods. However, "non-preempting pods may still be preempted by other, high-priority pods" `[FACT: S-6]`. Whether node-pressure eviction ordering keeps Nightshift ahead of customer pods is not established here. The PRD already labels this `[ASSUMPTION: mechanism]`.
- **Host access differs by node OS.** On Bottlerocket and EKS Auto Mode the root filesystem is read-only (§6). v1 does not support those node types on EKS `[ACCEPTED: ARCH]`. OD-11 is closed. Whether each host action works on Amazon Linux managed node groups is still to be tested.
- **DQ-4** (a grant change mid-step) and **DQ-5** (snapshot delivery to the actuator) remain open.

### 3.9 Admission control (executor write gate)

**Constraint.** FR-68, FR-54, PT-35, PT-36, PT-39, UA-6, R5-5, IB-2, ADR-IR1 §6 (accepted in part, as listed below).

**Selection `[RECOMMENDATION]` for the technology. The gate's scope and checks are `[ACCEPTED]` as recorded in FR-68 and ADR-IR1 §6.** Farah confirmed the widened gate (R2-3, R2-4, R2-6) at IR1, and decided the match scope later (FR-68). The other round-2 fixes in ADR-IR1 §6, including the availability measures (R2-7), are not confirmed by Farah (IR1 architecture spine, status).
- A **Nightshift-written Go validating admission webhook**, with at least 2 replicas `[ACCEPTED: ARCH]`. The replica count comes from ADR-IR1 §6 round-2 fix R2-7.
- `failurePolicy: Fail`, `matchConditions` selecting only the executor identity, rules `*` and `*/*` for CREATE, UPDATE, DELETE and CONNECT, cluster and namespaced scope `[ACCEPTED: FR-68]`.
- `matchConditions` "is a stable feature in Kubernetes, and has been since the 1.30 release" `[FACT: S-1]`.
- It links the policy core library (§3.7), so it uses the same classifier, ownership map and grant rule as the other checkers.
- **Detection-only triggers.** FR-68 does not list a detection-only check among the gate's checks. FR-53 and FR-68 place the refusal on the issuer and the executor.
  - *What already blocks such a write `[PRD]`.* The gate "rejects a write that has no consumed approval set or automatic credential for that action and target" (FR-68). When the issuer refuses an action that cites a detection-only rule (§3.8), no credential exists, and the gate rejects the write. This holds even if the executor is compromised and skips its own check.
  - *Independent check at the gate `[RECOMMENDATION]`.* The gate itself could refuse a write whose credential or snapshot cites a detection-only rule, using its own verified rule metadata. This needs the trigger to be bound into what the gate sees. Neither the issuer credential nor the ADR-IR1 snapshot schema carries it today. Whether to add this, and how, is OD-22. The same question applies to the node actuator for host actions (FR-78 does not list the check either).
  - Without a solution to IB-2, the gate cannot tie a write to the exact credential behind it. Its use of credential content is therefore bounded by IB-2.

**Why it fits.** The gate must verify signatures, recompute a CBOR hash, and consult the issuer's single-use record and a signed bundle. That requires general code in a webhook.

**Rejected.**
- **ValidatingAdmissionPolicy (CEL, in-process)**, stable since 1.30 `[FACT: S-2]`. Its documented CEL inputs are `object`, `oldObject`, `request`, `params`, `namespaceObject`, `authorizer` and policy variables `[FACT: S-2]`. No documented function verifies signatures or consults the issuer's state. *This document's reading* (not stated on the page) is that it cannot perform FR-68's checks.
- **Kyverno and OPA Gatekeeper.** General admission engines with a much larger rule surface. They would add a second fail-closed policy engine in the API path for no requirement the custom gate does not already meet (P2).

**IB-2: candidate building block, not a solution.** IB-2 needs the gate to link a write to the exact issuer credential behind it. Kubernetes now records a JTI in service-account tokens, and exposes it to authentication as the user extra `authentication.kubernetes.io/credential-id: JTI=<uuid>` `[FACT: S-4]`. The `ServiceAccountTokenJTI` feature is beta from 1.30 (on by default) and stable from 1.32 `[FACT: S-3]`. Bound tokens from the TokenRequest API must live at least 600 s `[FACT: S-5]`, which fits under FR-53's 15 min `[GUESS]`.

The executor already logs in with a TokenRequest token minted by the issuer (§3.8). A candidate design for IB-2 builds on that: the issuer records the token's JTI against the one action and target, and the gate checks the JTI on every write. This binding is a candidate only. It is not accepted. Its known limits are:
- a token carries the ServiceAccount's whole RBAC, not one action, so the gate (not the token) must do the scoping.
- one token may be used for several writes during its lifetime, so the gate must count and limit its use per action step.
- the JTI feature is stable from 1.32, and beta and on by default from 1.30 `[FACT: S-3]`. The floor stays 1.30 (OD-19).

**IB-2 stays open.** `docs/architecture/architecture.md` must design and accept the link. Until then the gate claims only the checks in ADR-IR1 §6.

**Kubernetes floor and fallback (R5-5) `[ACCEPTED: ARCH]`.** R5-5 is decided. The floor is 1.30. Below it, no API-write action runs. Monitoring and host actions continue, and the coverage report says so. Only the assumption that OMK meets 1.30 stays open. ADR-IR1 §6 records that on 1.28 or 1.29 the match-conditions gate can be switched off, and the `Fail` webhook would then be called for kubelet too. The fallback follows PRD §14: the capability that the Must guards is switched off.

**Image signature verification at admission (FR-54).** This is a different gate. See §3.10.

### 3.10 Identity, authentication, signing and key management

**Constraint.** FR-41, FR-52, FR-53, FR-54, FR-56, FR-57, FR-66, FR-79, IB-1, OQ-17, OQ-23.

**Selection `[RECOMMENDATION]`.**

| Need | Selection | Fit and source |
|---|---|---|
| In-cluster component identity | Kubernetes ServiceAccounts with audience-bound projected tokens, checked by the receiving component through the TokenReview API. TLS between components from a Nightshift-internal CA created at install | No extra per-node agent (NFR-5). Audience binding: "a recipient … should reject the token" if it does not match `[FACT: S-5]` |
| Executor login to the Kubernetes API | A per-action TokenRequest token for the executor ServiceAccount, minted by the issuer. No auto-mounted token `[ACCEPTED: ARCH]` (§3.8) | FR-53. The COSE authorisation record is not an API login. IB-2 stays open |
| Cluster-to-central identity | A per-cluster mTLS client certificate. Its private key is generated in the cluster and never leaves it. The certificate is issued by Orvex central at enrolment | It proves the cluster's identity only. It confers no signing authority, so FR-57 holds |
| Releases, policy bundles, fleet rules, ownership map, approver key roster | **The Update Framework (TUF)** metadata, using **`go-tuf` v2** (Apache-2.0) in clusters `[FACT: S-53, S-54]` | TUF roles have k-of-n signature thresholds. Clients "MUST NOT replace a metadata file with a version number less than the one currently trusted" and "MUST NOT trust an expired file" `[FACT: S-53]`. This is FR-57's version, expiry and rollback rule, and FR-56's 2-of-3 `[GUESS]` signatures. TUF is CNCF graduated `[FACT: S-85]` |
| Fleet-rule repository layout | One TUF repository with two terminating delegated roles on paths that never overlap: `rules/detection` (the detection-only key) and `rules/remediation` (2-of-3 signatures). The top-level targets role needs 2-of-3 signatures. The release pipeline tests that the two paths do not overlap `[ACCEPTED: ARCH]` | A delegated role can sign only targets on its trusted paths, and clients check the paths of every role in the delegation chain. A terminating delegation stops the search for matching paths. TUF does not read target content `[FACT: S-53]`. The cluster loader therefore enforces the detection-only schema by path (§3.7). FR-40 limits the detection-only key to 5 `[GUESS]` rules per day at the signing service. *Enforcing the rate limit on the cluster side is `[OPEN]` (OD-20)* |
| Remediation leases | COSE_Sign1 (RFC 9052) over deterministic CBOR, signed by the central lease key `[FACT: S-65]` | Leases are per cluster and frequent, so they do not fit TUF's repository model. Same encoding family as the in-cluster authorisation records |
| Revocation list | Each entry is a COSE_Sign signed by at least two distinct keys of three pinned revocation keys. The whole list is wrapped in a COSE_Sign1 by the list key, for order and freshness. The same 2-of-3 rule applies to grant revocations and to Orvex approver key revocations `[ACCEPTED: ARCH]` | FR-57 requires 2-of-3 signatures on a key revocation entry. One COSE_Sign1 carries one signature, so it cannot meet that alone. Every checking component verifies two distinct pinned keys per entry, a higher list version, that every earlier entry is kept, and freshness (15 min `[GUESS]`, ADR-IR1 AD-4). The list travels in every lease and is also pushed (FR-79) |
| Hold state | A signed rule-state document in deterministic CBOR with COSE. It travels in every lease and is also pushed. Placing a hold may use one pipeline hold key. Releasing a hold needs the authorised person's own signature plus 2-of-3 signatures, the same threshold as signing a remediation rule. Freshness bound 15 min `[GUESS]`, as for the revocation list. A stale state means the rule is held `[ACCEPTED: ARCH]` | FR-43, R5-3. The controller, executor, issuer and node actuator each check it. A disconnected cluster in practice runs no rule-triggered action, because approval needs a connection to Orvex central |
| Container images | **cosign** (Apache-2.0), key-based, with the key in a KMS or HSM `[FACT: S-56, S-57]`. SBOM with **Syft**, vulnerability scans with **Grype** or **Trivy** (all Apache-2.0) `[FACT: S-71]`. Build provenance in **SLSA v1.2** format `[FACT: S-72]` | FR-54: signed images, pinned dependencies, SBOM `[ASSUMPTION in PRD]` |
| Image verification before run | **Sigstore policy-controller** (Apache-2.0), enforcing only in namespaces labelled `policy.sigstore.dev/include: "true"`, which are the Nightshift namespaces `[FACT: S-59]` | FR-54 "signature-checked before it runs", without gating customer namespaces |
| Customer approver assertions | **WebAuthn** (passkeys), verified with **`go-webauthn/webauthn`** (BSD-3-Clause) `[FACT: S-67, S-68]` | FR-52 names passkeys as an example `[ASSUMPTION: mechanism]` |
| Orvex approver signatures | `[OPEN]`. The same WebAuthn path is the simplest option, and it inherits IB-1 | FR-52, UA-3 |
| Approver login (single sign-on with MFA) | An OIDC identity broker at Orvex central. **Keycloak** (Apache-2.0, CNCF incubating) `[FACT: S-74]` is the candidate if Orvex has no existing IdP. Customers federate their own IdPs | FR-66. Orvex's existing identity system is unknown `[OPEN]` |
| Central key custody | Hardware-backed keys: HSMs through PKCS#11, or a cloud KMS. The choice is the Security Owner's (OQ-17). The Orvex Security Owner role holds the signing, revocation, hold and detection-only keys in hardware-backed storage `[ACCEPTED: ARCH]`, as a design `[ASSUMPTION]`. No individual is named | FR-57. No key in any cluster or image. OQ-17 stays open |
| Central secrets service, if needed | **OpenBao** (MPL-2.0). It supports PKCS#11 HSM auto-unseal through a plugin or HSM-enabled build `[FACT: S-62]` | HashiCorp Vault is rejected: BUSL-1.1 since August 2023 (P5) `[FACT: S-61]` |

**What it does not solve.**
- **IB-1 is not solved.** A WebAuthn assertion signature is over `authenticatorData` concatenated with SHA-256 of `clientDataJSON`. `clientDataJSON` contains `type`, `challenge` and `origin` `[FACT: S-67]`. So every checking component (executor, issuer, gate, actuator) needs the authenticator data and client data, not only a signature over the snapshot hash, and must check the challenge, origin and flags. How `["nightshift.approval.v1", half, snapshot_hash]` becomes the challenge, and which checks apply, is IB-1 in `docs/security/threat-model.md`. **No component ships signature verification until then** `[PRD]`.
- **cosign transparency log.** cosign documents signing without uploading to the public Rekor log (`--tlog-upload=false`), and verification then needs `--insecure-ignore-tlog` `[FACT: S-58]`. The current reference may have deprecated that flag `[NOT VERIFIED]`. Publishing image signatures to the public log, running a private log, or using none is `[OPEN]` (OD-13).
- **cosign PKCS#11 support** is not in the standard release, and needs a build with `-tags=pkcs11key` `[FACT: S-57]`.
- **Per-tenant approval-token keys at 10,000 clusters (FR-52).** The number of keys an HSM or KMS must hold, and its cost, go to `docs/economics/cost-model.md` `[OPEN]`.
- **OQ-23.** A cluster admin can remove the policy-controller, the gate and the pinned keys. No technology here changes that residual risk (PRD §4 C06).

### 3.11 Audit trail and central communication

**Constraint.** NFR-15 to NFR-20, FR-34, FR-37, FR-65, FR-66, FR-69, FR-70, FR-71, FR-79, FR-80, NFR-8, OQ-13, OQ-14, OQ-19.

**Selection, in-cluster audit store `[RECOMMENDATION]`.**
- An **audit service** in Go, one replica, with **SQLite** on a PersistentVolume. SQLite is public domain `[FACT: S-50]`.
- The service alone holds the database. Other components append through its API, and no API exists to update or delete records (NFR-16). Each record carries the SHA-256 of the previous record, which forms the hash chain the PRD specifies. The audit trail keeps this SQLite hash chain `[ACCEPTED: ARCH]`.
- It also stores intent records (NFR-14). It issues and stores the controller's fencing epochs, and rejects writes from a non-current epoch (§3.8).
- It serves the customer read API (NFR-17). The customer-facing form is OQ-13.

**Selection, anchors `[RECOMMENDATION]`.** Every 5 min `[GUESS]` the chain head is sent through the privacy gateway to:
- Orvex central.
- the customer's sink. The recommended sink is S3-compatible object storage with **Object Lock**: a write-once-read-many model whose compliance mode prevents overwrite or deletion "by any user, including the root user" `[FACT: S-78]`. On OMK the equivalent is **Ceph RGW**, which implements S3 Object Lock in governance and compliance modes `[FACT: S-79]`, if Orvex or the customer runs Ceph `[OPEN]`.

**Why it fits.** A single small process with an embedded database is the smallest durable append-only store per cluster (P2). The anchors, not the local store, give the outside check NFR-16 requires.

**Availability trade-off.** With one replica, an audit-service outage stops every action (NFR-19). That is the safe failure the PRD requires, and its cost is stated here. A replicated store would reduce outages and add footprint at 10,000 clusters.

**Rejected or deferred.**
- **PostgreSQL in every cluster** (for example with CloudNativePG, Apache-2.0) `[FACT: S-85]`. More capable, but it is a database server per cluster for a modest append-only write rate (P2). Reconsider if V3-5's availability work demands a replicated audit store.
- **Trillian Tessera** (Apache-2.0), a Go library for tile-based transparency logs with inclusion and consistency proofs `[FACT: S-76]`. It would give stronger tamper evidence than a linear chain. **It is not adopted for v1.** The audit trail keeps the SQLite hash chain that NFR-16 requires, and Tessera stays a later option `[ACCEPTED: ARCH]`. OD-14 is closed.
- **Trillian.** "In maintenance mode", and its maintainers recommend that new log operators try Tessera `[FACT: S-75]`.
- **immudb.** Business Source License 1.1, not open source at release `[FACT: S-77]` (P5).
- **bbolt** (MIT) `[FACT: S-51]`: a viable embedded alternative to SQLite. SQLite is preferred for its query support on the customer read path.

**Selection, central communication `[RECOMMENDATION]`.**
- Every connection is **opened by the cluster, outbound, through the privacy gateway**. No inbound port is opened in customer clusters.
- **gRPC bidirectional streaming over mutual TLS** carries pushes from central to clusters: the kill switch (FR-65), rule revocations (FR-45), the revocation list and the hold-state document (§3.10) and lease renewal (FR-79). The lease also carries the revocation list and the hold-state document, so a cluster that misses a push still receives them with its next lease. gRPC supports "bidirectional streaming RPCs where both sides send a sequence of messages" `[FACT: S-81]`. If a stream is down, the cluster falls back to polling, and the lease remains the backstop (FR-79).
- **Telemetry** to central uses Nightshift's own schema-allowlisted message (FR-71), not Prometheus remote-write. Remote-write would carry arbitrary labels, which may hold customer-chosen names (FR-71 `[ASSUMPTION]`).
- **Central state** (approval requests, rule pipeline, lease records, anchors) is held in **PostgreSQL** at Orvex central `[RECOMMENDATION]`. Tenant-scoped authorisation is enforced on every API (FR-37).

**Rejected or deferred.** **NATS** (Apache-2.0), with leaf nodes that open "an outbound connection to a remote NATS system" `[FACT: S-80]`, is an alternative for fan-out to 10,000 clusters. It is not selected because gRPC already covers the need without a messaging tier (P2). Revisit if a load simulation shows that per-cluster streams do not scale. **Kafka and MQTT:** not considered further, for the same reason.

**What it does not solve.**
- **NFR-20 reconciliation against the Kubernetes API audit log depends on OQ-19** (§6).
- **Egress enforcement depends on the CNI** (§3.12, §6).
- **V3-5.** Availability targets for the lease and approval services are still to be set in `docs/architecture/architecture.md`. Phase 7 note, 26 November 2026: `architecture.md` now exists.

### 3.12 Packaging, deployment and upgrades

**Constraint.** FR-54, FR-56, FR-57, FR-31, FR-71, NFR-21, the Orvex ground rule *The same configuration everywhere*.

**Selection `[RECOMMENDATION]`.**
- **Images.** Minimal images built from pinned Go modules, with an SBOM, provenance and cosign signatures (§3.10). Model weights ship as signed OCI artefacts in the release, never as downloads at run time.
- **Package.** One Helm chart, published as an OCI artefact, versioned with the release. The tested release (thresholds, allowlist, policy) is TUF-signed data (§3.10), not chart values a cluster operator can edit.
- **Delivery to clusters `[ACCEPTED: ARCH]`.**
  - Nightshift verifies its own TUF metadata and image signatures, whatever tool delivers it.
  - **Flux** (Apache-2.0, CNCF graduated) is the reference design. Its `OCIRepository` can verify "Cosign or Notation signatures" before applying `[FACT: S-73]`.
  - Flux reconciles only the Nightshift source. It impersonates a dedicated installer ServiceAccount with limited rights.
  - The rollout orchestrator pins every artefact by digest per stage. Flux therefore cannot apply an older signed artefact before Nightshift's own TUF check runs.
  - Orvex's existing platform delivery mechanism is unknown to this document. It may replace Flux only if it meets the same conditions (OD-15).
- **Installer identity `[ACCEPTED: ARCH]`.** The installer identity is a separate declared class. Its use is audited, anchored and notified to the customer. Installing Nightshift means creating RBAC objects and the webhook configuration, so the installer holds rights equivalent to cluster-admin. That is a residual risk next to OQ-23 (§7). Flux's default installation binds `kustomize-controller` and `helm-controller` to `cluster-admin`. The exact rights of a locked-down installer are open (OD-30).

  Nightshift must **not update itself**. A self-updating component would need rights on RBAC, admission configuration and its own Deployments, which the PRD denies the executor (FR-68). The same concentration of rights in another Nightshift component would undo the separation (P1).
- **Emergency patches `[ACCEPTED: ARCH]`.** An emergency patch never bypasses signing or the 2-of-3 rule. Only the stage minimums may be shortened, and only with a recorded human decision. OD-18 is closed. AD-18 in `safety-and-fleet-learning.md` decides the rollback signing rule (DQ-3) `[ACCEPTED: ARCH]`. Until Phase 7 this read "DQ-3 stays open" (Phase 7 note, 26 November 2026).
- **Network isolation.** A default-deny egress NetworkPolicy on every Nightshift namespace, with one exception: the privacy gateway may reach the listed central endpoints and, in hosted mode, the hosted-model endpoint (FR-31, FR-71). The local model server has no egress at all.

**What it does not solve.**
- **Core NetworkPolicy has no DNS-name peers.** Its peer types are `podSelector`, `namespaceSelector` and `ipBlock` `[FACT: S-15]`. Restricting the gateway to named endpoints therefore needs fixed IP ranges or a CNI with FQDN rules, for example Cilium's `toFQDNs` `[FACT: S-16]`.
- **Policy enforcement depends on the cluster's CNI.** On EKS, the Amazon VPC CNI enforces NetworkPolicy (version 1.21.0 or later in current documentation) on EC2 Linux nodes only, not on Fargate `[FACT: S-14]`. OMK's CNI is unknown. **FR-31's and FR-71's TC criteria cannot be met on a cluster whose CNI does not enforce egress policy** (OD-16).
- **Staged rollout mechanics** (FR-43, FR-56, R5-1 to R5-3) belong to `docs/architecture/safety-and-fleet-learning.md`.
  - **FR-56 since the Phase 1 closure `[PRD]`.** "A grant's promotion to consent-sufficient is subject to staged rollout like other policy changes." It additionally requires the IB-3 evidence threshold, human authorisation and 2-of-3 signatures. Its SIM requires that a grant promotion meeting every other condition "is distributed in stages and is halted and rolled back like any other policy release". Rollback restores the previous content on every cluster that received it, re-published under a new, higher version (FR-56, FR-57).
  - **What TUF provides.** Signed metadata with roles and k-of-n signature thresholds, version numbers, expiry, and refusal of a version older than the one trusted `[FACT: S-53]`. It also provides delegated roles, used here for the detection-only key (§3.10). With these, a grant promotion is signed like any other policy content, and a rollback is a new, higher version, not a reverted one.
  - **What TUF does not provide.** TUF does not decide which clusters are in each stage, enforce stage timing, evaluate halt conditions, promote between stages, stop distribution beyond a stage, or trigger a rollback. The release test once per stage (§3 Misfire) is also outside TUF. These belong to a **rollout orchestrator** at Orvex central. It decides which clusters receive which signed version, and it pins every artefact by digest per stage (*Delivery to clusters* above).
  - **The rollout mechanism is not selected `[OPEN]` (OD-21).** Candidate patterns, none evaluated: one TUF repository per stage, per-cohort delegated targets, or one repository with stage targeting done by the central distribution service. OD-21 must also cover how DQ-2 and DQ-3 interact with a staged grant promotion.
  - **No promotion can happen yet.** No technology changes IB-3. The threshold is undefined, so promotion stays blocked whatever rollout mechanism is chosen.

### 3.13 Observability and watchdog

**Constraint.** FR-6, FR-48, NFR-11, NFR-13, NFR-20, US-OP-5.

**Selection `[RECOMMENDATION]`.**
- **Self-metrics.** Every Nightshift component exposes Prometheus metrics, scraped by the in-cluster Nightshift Prometheus (§3.3). The subset defined in the telemetry schema (FR-71), including FR-48's usage counts and the coverage report, goes to central through the gateway.
- **Central metrics store.** **Thanos** (Apache-2.0, CNCF incubating) `[FACT: S-83, S-85]` or VictoriaMetrics (single-node licence Apache-2.0 `[FACT: S-30]`, cluster version's licence `[NOT VERIFIED]`). The choice depends on fleet-scale load, which is unmeasured `[OPEN]`, OD-17. **Grafana Mimir** is AGPL-3.0 `[FACT: S-84]` and not preferred (P5).
- **Watchdog.** A Nightshift-written Go service at Orvex central. Every 5 min `[GUESS]` it injects a synthetic signal and expects the synthetic incident record back. It also checks heartbeat, coverage and anchor arrival (NFR-11). Its Orvex alerts are routed by **Alertmanager** (Apache-2.0) `[FACT: S-85]`. Alertmanager is used **only** at central for Orvex's internal alerts. It never handles customer notifications, which go through the approval service and the gateway.
- **Watchdog dead-man alert (NFR-11).** A self-hosted **Healthchecks** instance (BSD-3-Clause, self-hostable `[FACT: S-82]`), run in a separate failure domain from the watchdog. Healthchecks describes itself as a cron-job monitoring service that listens for pings. Its use as the watchdog's dead-man alert (the watchdog pings it, and it alerts when the pings stop) is this document's `[RECOMMENDATION]`.

**NFR-20 and OQ-19: what the platforms offer.** Facts, not an answer to OQ-19:
- **Kubernetes** writes API audit events only if the API server has an audit policy (`--audit-policy-file`, and "If the flag is omitted, no events are logged"), to a log file backend or a webhook backend `[FACT: S-8]`. On OMK, whether this is configured, and whether Nightshift may read it, depends on OMK's control-plane setup, which is unknown.
- **EKS** can deliver API server audit logs to CloudWatch Logs (log type `audit`). The log type is off by default, and delivery is "best effort" `[FACT: S-12]`. Reading it needs AWS API access, either from the cluster through the gateway or from Orvex central. Neither path is designed.

**OQ-19 stays open.** Where neither source is readable, the PRD's statement applies: a compromised executor could act unrecorded (NFR-20).

---

## 4. Candidate technologies and alternatives

This section lists the candidates considered for each need, and why each was or was not selected. Licences and capabilities are `[FACT]` with the source in §10, unless marked otherwise.

| Need | Candidate | Licence | Considered for | Outcome | Main reason |
|---|---|---|---|---|---|
| Node metrics | Prometheus `node_exporter` | Apache-2.0 | FR-1, FR-2 | **Selected** | Covers the FR-1 signals and OMK `edac`, `hwmon` and `ethtool` (§3.1) |
| Node metrics | OpenTelemetry Collector `hostmetrics` | Apache-2.0 | FR-1 | Not selected | Beta, and no SMART/EDAC/hwmon/ethtool coverage |
| SMART | `smartctl_exporter` plus smartmontools | Apache-2.0, GPL-2.0-or-later | FR-2 | **Selected (OMK)** | The standard SMART reader. Own minimal pod, never `privileged: true` `[ACCEPTED: ARCH]` (§3.1) |
| Logs | Fluent Bit | Apache-2.0 | FR-5 | **Selected** | `tail`, `systemd` and `kubernetes` filter. Part of the graduated Fluentd ecosystem `[FACT: S-27]` |
| Logs | Vector | MPL-2.0 | FR-5 | Alternative | No requirement it meets better |
| Logs | OTel Collector `filelog` | Apache-2.0 | FR-5 | Alternative | Beta. Reconsider if merging collectors is needed for NFR-5 |
| Logs | Promtail | — | FR-5 | Rejected | End of life, per the Grafana documentation |
| Metrics store | Prometheus server | Apache-2.0 | FR-8, FR-6 | **Selected** | Queryable local TSDB. Scrape status feeds FR-6 |
| Metrics store | Prometheus Agent mode | Apache-2.0 | — | Rejected | No local queries |
| Metrics store | VictoriaMetrics single-node | Apache-2.0 | FR-8 | Fallback | Kept if BENCH shows Prometheus exceeds NFR-6 |
| Log store | Grafana Loki | AGPL-3.0 | — | Rejected | Not needed. AGPL |
| Log store | VictoriaLogs | Apache-2.0 | — | Deferred | Only if diagnosis needs log history |
| Cluster state | `client-go` informers | Apache-2.0 `[NOT VERIFIED in this pass]` | FR-4, FR-51 | **Selected** | Live state needed for impact anyway |
| Cluster state | kube-state-metrics | Apache-2.0 | FR-4 | Deferred | Duplicates the informers (P2) |
| Prediction | Own Go code plus `gonum/stat` | BSD-3-Clause | FR-8, FR-9, FR-10 | **Selected** | Implements the PRD's confidence formula and evidence |
| Prediction | PromQL `predict_linear` | Apache-2.0 | FR-8 | Rejected | No R², point count or evidence |
| Rules | CEL (`cel-go`) | Apache-2.0 | FR-14, FR-40, FR-42 | **Selected** | Not Turing-complete, linear-time evaluation |
| Rules / policy | OPA / Rego | Apache-2.0 | FR-15 | Rejected | Second language in five components. Signing optional |
| Policy | Cedar | Apache-2.0 | FR-15 | Rejected | Permission model, not impact over live state |
| Log templates | Drain (Drain3) | MIT | FR-5, FR-49 | **Selected (algorithm)** | L1 log signals without a model. Implementation open (OD-07) |
| Model server | llama.cpp `llama-server` | MIT | FR-35, NFR-9 | **Selected, provisional** `[ACCEPTED: ARCH]` | Schema-constrained output. Low call rate |
| Model server | vLLM | Apache-2.0 | FR-35, NFR-9 | Alternative | If BENCH or the model choice needs it |
| Model server | Ollama | MIT | — | Rejected | Model-management layer not needed. Weights only from the signed release |
| GPU stack | NVIDIA GPU Operator, device plugin | Apache-2.0 | FR-74, NFR-9 | **Selected (OMK)** | EKS: accelerated AMIs (§3.6) |
| Redaction | Presidio | MIT | FR-32, FR-72 | Candidate | Python and NLP. Recall unmeasured (OQ-4) |
| Redaction | gitleaks rules | MIT | FR-32 | Candidate | Secrets patterns |
| Redaction | trufflehog | AGPL-3.0 | — | Rejected | AGPL (P5) |
| Admission | Custom Go webhook | — | FR-68 | **Selected** | Must verify signatures and consult issuer state |
| Admission | ValidatingAdmissionPolicy | Kubernetes | FR-68 | Rejected | No documented signature or external-state function |
| Admission | Kyverno, Gatekeeper | Apache-2.0 | FR-68 | Rejected | Large general engine in the API path |
| Image admission | Sigstore policy-controller | Apache-2.0 | FR-54 | **Selected** | Namespace opt-in, so customer namespaces are not gated |
| Image admission | Kyverno `verifyImages` | Apache-2.0 | FR-54 | Alternative | Heavier general engine. CNCF graduated `[FACT: S-85]` |
| Signed metadata | TUF / `go-tuf` v2 | Apache-2.0 | FR-41, FR-56, FR-57 | **Selected** | Thresholds, versions, expiry and rollback rules match FR-57 |
| TUF repository | RSTUF | MIT | FR-56 | Candidate | Repository service for TUF. OpenSSF status partly verified |
| Image signing | cosign | Apache-2.0 | FR-54 | **Selected** | KMS and PKCS#11 keys. Transparency-log choice open |
| Encoding | Deterministic CBOR, `fxamacker/cbor` | MIT | FR-52, PT-38 | **Encoding accepted (ADR-IR1 §4.2), library selected `[RECOMMENDATION]`** | The library passed a one-off encoding test in ADR-IR1 §4.2 (evidence, not a decision) |
| Encoding | JCS (RFC 8785), Protobuf | — | FR-52 | Rejected (ADR-IR1) | — |
| Signed envelope | COSE_Sign1, `go-cose` | MPL-2.0 | FR-53, FR-79 | **Selected** | Same encoding family as the snapshot |
| Approver auth | WebAuthn, `go-webauthn` | BSD-3-Clause | FR-52, FR-66 | **Selected, blocked by IB-1** | Passkeys. Mapping undefined |
| Workload identity | ServiceAccount tokens plus TokenReview | Kubernetes | FR-38 | **Selected** | No extra per-node agent |
| Workload identity | SPIFFE/SPIRE | Apache-2.0 | FR-38 | Rejected for v1 | Needs a server and an agent on every node `[FACT: S-69]` (NFR-5) |
| Certificates | cert-manager | Apache-2.0 | — | Not required | May already exist in a cluster. Nightshift does not depend on it |
| Secrets (central) | OpenBao | MPL-2.0 | FR-57 | Candidate | PKCS#11 seal via plugin |
| Secrets (central) | HashiCorp Vault | BUSL-1.1 | — | Rejected | Not open source since 1.15 |
| IdP | Keycloak | Apache-2.0 | FR-66 | Candidate | Only if Orvex has no IdP |
| Audit store | Go service plus SQLite | Public domain | NFR-15, NFR-16 | **Selected** | Smallest durable store. SQLite hash chain `[ACCEPTED: ARCH]` |
| Audit store | bbolt | MIT | NFR-16 | Alternative | Fewer query features |
| Audit store | PostgreSQL / CloudNativePG | Apache-2.0 | NFR-16 | Deferred | Footprint per cluster |
| Audit store | Trillian Tessera | Apache-2.0 | NFR-16 | Later option `[ACCEPTED: ARCH]` | Stronger proofs. Changes the PRD's chain form. OD-14 closed |
| Audit store | Trillian | Apache-2.0 | — | Rejected | Maintenance mode |
| Audit store | immudb | BUSL-1.1 | — | Rejected | Not open source (P5) |
| Anchor sink | S3 Object Lock, Ceph RGW Object Lock | Service, LGPL `[NOT VERIFIED]` | NFR-16 | **Selected (customer sink)** | WORM retention |
| Transport | gRPC over mTLS | Apache-2.0 | FR-65, FR-79 | **Selected** | Bidirectional streams, cluster-initiated |
| Transport | NATS leaf nodes | Apache-2.0 | FR-65 | Alternative | Messaging tier not needed yet |
| Delivery | Flux | Apache-2.0 | FR-54, FR-56 | **Reference design** `[ACCEPTED: ARCH]` | Cosign verification on `OCIRepository`. Impersonates a limited installer ServiceAccount. Digests pinned per stage |
| Delivery | Argo CD | Apache-2.0 | FR-56 | Not preferred | No requirement it meets better than Flux. Not evaluated in depth |
| Central metrics | Thanos | Apache-2.0 | NFR-11, FR-48 | Candidate (OD-17) | CNCF incubating |
| Central metrics | Grafana Mimir | AGPL-3.0 | — | Not preferred | AGPL |
| Alert routing | Alertmanager | Apache-2.0 | NFR-11 | **Selected (central only)** | Orvex internal alerts |
| Dead-man | Healthchecks | BSD-3-Clause | NFR-11 | **Selected** | Self-hosted |
| Language | Go | BSD-3-Clause `[NOT VERIFIED in this pass]` | All | **Selected** | §3 *Cross-cutting* |

---

## 5. Decision table

Every row is `[RECOMMENDATION]` unless marked `[ACCEPTED]`. "Limitations" lists what the selection does not do.

| ID | Component | Selected option | Alternatives weighed | Rationale (PRD fit) | Limitations |
|---|---|---|---|---|---|
| TD-01 | All in-cluster and central code | Go | Rust, Python | `client-go` and admission tooling are Go. The CBOR library that passed the ADR-IR1 §4.2 encoding test is Go. Static, signable binaries (FR-54) | Common-mode bugs across checkers (§7): one bug in shared code affects the issuer, executor, gate and actuator at once. The shared policy core library is `[ACCEPTED: ARCH]`. Its mitigation is PT-38's second-language encoder and DQ-7's grant-hash test vectors, which are test-time checks only |
| TD-02 | Node collection | `node_exporter` (+ `ethtool` enabled), `smartctl_exporter` (OMK). `node_exporter` and Fluent Bit unprivileged, SMART in its own minimal pod, never `privileged: true` `[ACCEPTED: ARCH]` | OTel `hostmetrics`, own code, privileged agent | FR-1, FR-2 signals with no own hardware code. FR-55, FR-78 | NFR-5 unmeasured. SMART device access per disk type unknown. SMART is off on hardware that needs `privileged: true`, which is an FR-2 gap. NIC-hang inference and ECC coverage per platform unproven (OQ-5) |
| TD-03 | Cluster state | `client-go` informers in the controller, own reads in executor, issuer, gate. Controller RBAC read-only, no Lease `[ACCEPTED: ARCH]` | kube-state-metrics | FR-4, FR-51, FR-63 from one live view. FR-38 | Certificate-expiry and etcd sources open. No control-plane view on EKS |
| TD-04 | Metrics store | Nightshift-owned Prometheus server, short retention | VictoriaMetrics single-node, Agent mode | Queryable points for FR-8. Scrape status for FR-6 | Writes no read records (NFR-15). Retention and footprint unset |
| TD-05 | Logs | Fluent Bit, platform-service paths and `systemd` only, into a bounded controller buffer. No log database | Vector, OTel `filelog`, Loki, VictoriaLogs | FR-5 with the smallest store of customer data (C06) | Log-directory mount exposes customer logs to the agent. Buffer and retention unset |
| TD-06 | Detection and prediction | Own Go code, `gonum/stat`, CEL rules, Drain-style log templates | `predict_linear`, Rego, scripting languages, seasonal models | Exact PRD confidence, level-shift and evidence rules. Bounded rule cost. No model dependency | Accuracy is OQ-6. Drain implementation open (OD-07) |
| TD-07 | L1/L2/L3 | L1 templates, L2/L3 via one model server, schema-constrained output re-validated by the controller | Free-text model output | FR-35, FR-67, FR-77, NFR-4 | L2 adequacy is OQ-8. Injection resistance untested (PT-25) |
| TD-08 | Local model serving | llama.cpp `llama-server`, provisional `[ACCEPTED: ARCH]`. vLLM if a benchmark requires it | vLLM, Ollama | Low call rate (FR-49). JSON-schema constraint. One process | No BENCH. No model chosen. 24 GB fit unproven (NFR-9) |
| TD-09 | Model weights | Permissive open-weight families only (§3.6 list). Cost model uses one 24 GB data-centre-class GPU `[ASSUMPTION]` and one 7B to 14B model class under Apache-2.0 `[ASSUMPTION]` `[ACCEPTED: ARCH]` | Llama, Gemma 3 (custom licences) | P5. No training on customer data (OOS-10) | No model or GPU product selected. No vendor or price. OQ-8, OQ-21, PT-27, BENCH |
| TD-10 | Hosted model | **Not selected** `[OPEN]`. Criteria in §3.6 | — | OQ-21 is Orvex's decision | Hosted mode off until FR-72 (OQ-4, OQ-10) |
| TD-11 | Redaction | Field minimisation first, Presidio + gitleaks rules as candidates | trufflehog | FR-33 then FR-32 | Recall unmeasured. Python runtime in the gateway |
| TD-12 | Policy engine | Signed data bundle + one Go "policy core" library in every checker, CEL for expressions. The library holds the shared classifier and snapshot encoding `[ACCEPTED]`, plus authority class, grant lookup, effective mode and the detection-only check `[ACCEPTED: ARCH]`. Detection-only rules identified by TUF path, with a strict schema by path and refusal of a rule ID under both paths `[ACCEPTED: ARCH]` | OPA/Rego, Cedar, Kyverno | ADR-IR1's shared classifier. Logic changes are releases (FR-56). FR-40, FR-53, FR-68 | DQ-1, DQ-2, DQ-7 open. Phase 7 note, 26 November 2026: AD-21 decides DQ-1 and DQ-2 `[ACCEPTED: ARCH]`. DQ-7 stays open. Common-mode risk across all checkers (§7), mitigated at test time by PT-38 and DQ-7. The trigger field is OD-22. An action that hides its trigger is not caught by the detection-only check |
| TD-13 | Snapshot and grant encoding | Deterministic CBOR (RFC 8949 §4.2.1) and SHA-256 `[ACCEPTED: ADR-IR1 §4.2]`. Library `fxamacker/cbor` `[RECOMMENDATION]` | JCS, Protobuf (rejected in ADR-IR1) | — | Cross-language vectors for `grant_hash` missing (DQ-7). The grant-record schema wording is not an accepted decision (ADR-IR1 §4.2) |
| TD-14 | Executor and actuator | Go, actions as code, no shell, gRPC over mTLS, COSE_Sign1 authorisation records, PriorityClass `preemptionPolicy: Never`. Executor and issuer refuse and audit an action citing a detection-only rule. Executor logs in with a per-action TokenRequest token, no auto-mounted token `[ACCEPTED: ARCH]`. Fencing epoch from the audit service, no Lease `[ACCEPTED: ARCH]` | Generic command runner (forbidden, FR-13). `client-go` Lease election | FR-13, FR-53, FR-68, FR-78, NFR-14, NFR-19, NFR-22. Detection-only refusal: FR-40, FR-53, FR-68 | DQ-4, DQ-5 open. Phase 7 note, 26 November 2026: AD-19 decides DQ-4 `[ACCEPTED: ARCH]`, and the per-entry safe states are `[PROPOSED]` in `failure-catalogue.md` section 7. DQ-5 stays open. NFR-21 eviction ordering unproven. The fencing design is not proven and is tested by the NFR-22 failover test. Token scoping to one action depends on the gate (IB-2). Trigger field not defined (OD-22) |
| TD-15 | Admission gate | Custom Go validating webhook `[RECOMMENDATION]`. Scope and checks `[ACCEPTED: FR-68, ADR-IR1 §6]`. At least 2 replicas `[ACCEPTED: ARCH]` (R2-7). R5-5 is decided `[ACCEPTED: ARCH]`. The floor is 1.30. Below it, no API-write action runs. Monitoring and host actions continue, and the coverage report says so | ValidatingAdmissionPolicy, Kyverno, Gatekeeper | Needs signatures, CBOR hashes and issuer state | **IB-2 open** (JTI credential-id is a candidate only, stable from 1.32, beta and on by default from 1.30). Only the assumption that OMK meets 1.30 stays open. OQ-23 residual risk. A detection-only check at the gate is not required by FR-68 and not designed (OD-22) |
| TD-16 | Release, policy and rule signing | TUF (`go-tuf` v2). One repository, two terminating delegated roles on `rules/detection` and `rules/remediation`, paths never overlap, top-level targets 2-of-3, overlap test in the release pipeline `[ACCEPTED: ARCH]`. HSM or KMS keys held by the Security Owner role `[ASSUMPTION]` | Bare signatures, OPA bundle signing | FR-40, FR-56, FR-57 version, expiry, threshold, rollback. Signs a grant promotion like any policy change (FR-56) | TUF does not run staged rollout. The rollout orchestrator, which FR-43 and FR-56 need for staged grant promotion as well, is not selected (OD-21). Cluster-side rate limit for the detection-only key open (OD-20). Key holders are OQ-17. Promotion blocked by IB-3 |
| TD-17 | Leases, revocation list, hold state and authorisation records | Leases and authorisation records: COSE_Sign1 over deterministic CBOR. Revocation list: each entry a COSE_Sign with at least two of three pinned revocation keys, the list wrapped in a COSE_Sign1 by the list key `[ACCEPTED: ARCH]`. Hold state: a signed rule-state document in deterministic CBOR with COSE, release by the authorised person plus 2-of-3 `[ACCEPTED: ARCH]` | JWT/JWS, single-signature revocation list | FR-43, FR-53, FR-57, FR-79, R5-3. One encoding family | Freshness 15 min `[GUESS]` for the revocation list and the hold state. A disconnected cluster in practice runs no rule-triggered action. Key holders are OQ-17 |
| TD-18 | Images and supply chain | cosign (KMS/PKCS#11), Syft, Grype or Trivy, SLSA v1.2 provenance, Sigstore policy-controller on Nightshift namespaces | Kyverno `verifyImages`, Ratify | FR-54 | Transparency-log choice open (OD-13). A cluster admin can remove the controller (OQ-23) |
| TD-19 | Approver identity | WebAuthn (`go-webauthn`) for assertions, OIDC SSO with MFA, Keycloak only if Orvex has no IdP | — | FR-52, FR-66 | **IB-1 open**. Orvex approver mechanism open. Orvex IdP unknown |
| TD-20 | Workload identity | ServiceAccount tokens + TokenReview, internal CA for TLS, per-cluster mTLS certificate for central. FR-38 RBAC exceptions listed in the RBAC matrix: `tokenreviews` and `subjectaccessreviews` create, and the issuer's `serviceaccounts/token` create limited by `resourceNames` to the executor ServiceAccount `[ACCEPTED: ARCH]` | SPIRE, cert-manager | FR-38, FR-53, NFR-5 | The issuer can mint executor tokens. A cluster admin can too (OQ-23) |
| TD-21 | Audit store | Go audit service + SQLite on a PV, SHA-256 chain `[ACCEPTED: ARCH]`, anchors to central and an Object Lock sink. Also issues the controller's fencing epochs | PostgreSQL, bbolt, Tessera (later option), Trillian, immudb | NFR-15, NFR-16, NFR-17, NFR-19, NFR-22 with one small process | Single replica: an outage stops actions (safe, costly). OMK sink and storage class unknown |
| TD-22 | Central communication | Cluster-initiated gRPC streams over mTLS via the gateway, schema-only telemetry, PostgreSQL at central | NATS, Kafka, remote-write | FR-65, FR-71, FR-79, NFR-8 | Fan-out to 10,000 clusters unsimulated. V3-5 availability targets open |
| TD-23 | Egress control | Default-deny NetworkPolicy, only the gateway may leave | Service mesh | FR-31, FR-71 | **Depends on the CNI.** No FQDN rules in core NetworkPolicy (OD-16) |
| TD-24 | Packaging and delivery | Signed OCI images and Helm chart, TUF-signed tested release, no self-update. Nightshift verifies its own TUF metadata and image signatures whatever tool delivers it. Flux reference design: Nightshift source only, impersonated installer ServiceAccount, digests pinned per stage. Installer identity is a separate declared class, audited, anchored and notified. Emergency patches keep signing and 2-of-3 and may only shorten stage minimums with a recorded human decision `[ACCEPTED: ARCH]` | Argo CD, self-updating operator | FR-54, FR-56, FR-57, P1 | Installer rights are equivalent to cluster-admin (residual risk, OQ-23). Exact installer rights open (OD-30). Orvex's delivery tool unknown (OD-15). DQ-3 open |
| TD-25 | Observability and watchdog | Prometheus self-metrics, central Thanos or VictoriaMetrics, Go watchdog, Alertmanager (central only), self-hosted Healthchecks as dead-man | Mimir | NFR-11, NFR-13, FR-48 | Central store unsized (OD-17). OQ-19 open for NFR-20 |

---

## 6. OMK versus EKS differences

Nightshift uses one stack on both (P7). This table lists what differs.

**EKS scope in v1 `[ACCEPTED: ARCH]`.** EKS in v1 means managed node groups on EC2 with Amazon Linux. Fargate, EKS Auto Mode and Bottlerocket are not supported in v1. Nodes of those types show as *not available* in the coverage report. FR-1 is unchanged and applies to the supported node types. OD-10 and OD-11 are closed. EKS facts are `[FACT]` from AWS documentation. Every statement about OMK's own capabilities is `[OPEN]`, because no OMK documentation is available to this project.

| Topic | OMK (bare metal) | EKS | Consequence for Nightshift |
|---|---|---|---|
| Hardware signals (FR-2) | `edac`, `hwmon`, `ethtool`, SMART collected | AWS owns the hardware. Hardware is *not available* (FR-3) | Hardware containers deployed on OMK only. Coverage report marks EKS hardware *not available* |
| Nodes without DaemonSets | Not expected `[ASSUMPTION]` | "Daemonsets aren't supported on Fargate" `[FACT: S-9]` | **FR-1 cannot be met on Fargate nodes.** Fargate is not supported in v1, and its nodes show as *not available* in the coverage report `[ACCEPTED: ARCH]`. FR-1 is not changed |
| Host access for the actuator | Expected `[ASSUMPTION]` | Managed node groups: depends on the AMI. **Auto Mode:** "read-only root file system", no SSH or SSM, "You can't directly access or install software on instances" `[FACT: S-10, S-11]`. **Bottlerocket:** read-only, dm-verity-protected root `[FACT: S-19]` | Auto Mode and Bottlerocket are not supported in v1 `[ACCEPTED: ARCH]`. Host actions (A-1, A-4) on Amazon Linux managed node groups still need testing. FR-78 requires that, without a working actuator, no host action is offered (PRD §14) |
| Control plane and etcd metrics (FR-4) | Depends on OMK exposure | AWS owns the control plane (FR-3) | "Where it is visible" (FR-4). No control-plane action on EKS |
| Kubernetes API audit log (NFR-20, OQ-19) | Depends on the OMK API server's audit flags `[FACT: S-8]` | CloudWatch Logs, log type `audit`, off by default, "best effort" `[FACT: S-12]` | OQ-19 remains open on both |
| Kubernetes version (FR-68, UA-6) | Unknown (R5-5) | 1.34 to 1.37 in standard support, 1.31 to 1.33 in extended support `[FACT: S-17]` | Floor 1.30 `[ACCEPTED: ARCH]`, met on EKS. Below 1.30, no API-write action runs. Monitoring and host actions continue, and the coverage report says so. The IB-2 JTI candidate is stable from 1.32, and beta and on by default from 1.30 `[FACT: S-3]` |
| Node auto-repair (FR-63) | Unknown | Managed node groups (opt-in) and Auto Mode (always on). It replaces or reboots nodes. It stops when more than 20% of nodes are unhealthy. On Auto Mode it "bypasses Pod disruption budgets" `[FACT: S-13]` | FR-63 must detect it on managed node groups and class node actions *approval required* or *proposal*. Auto Mode is not supported in v1. Auto-repair is another controller acting on nodes, which matters for FR-61 and DQ-4 |
| NetworkPolicy enforcement (FR-31, FR-71) | Depends on OMK's CNI `[OPEN]` | Amazon VPC CNI enforces it on EC2 Linux nodes (1.21.0 or later in current docs), not on Fargate `[FACT: S-14]` | TD-23 holds only where the CNI enforces egress policy (OD-16). Fargate is not supported in v1 |
| GPU (local and hosted mode, CM-D1) | GPU Operator and device plugin on Orvex hardware | Accelerated AMIs. Device plugin included on Bottlerocket NVIDIA AMIs, separate on AL2023 `[FACT: S-18]`. No GPUs on Fargate `[FACT: S-9]` | Same model server. Different GPU enablement. On EKS v1, Nightshift installs the device plugin on AL2023 GPU nodes |
| Audit store volume | Storage class unknown | EBS CSI storage class `[ASSUMPTION]` | OMK storage class `[OPEN]` |
| Customer anchor sink | Ceph RGW Object Lock, if available `[FACT: S-79]`, otherwise `[OPEN]` | Amazon S3 Object Lock `[FACT: S-78]` | Same S3 API on both |
| Central key custody | HSM via PKCS#11, or a cloud KMS | Same. Central is Orvex-run, not per platform | Decided by the Security Owner (OQ-17) |
| Cloud APIs | None | Not called to replace nodes in v1 (FR-3, OOS-5) | Reading CloudWatch for OQ-19 would be a new cloud-API use, to be designed explicitly |

---

## 7. Security and privacy implications

These are inputs to `docs/security/threat-model.md` and `docs/security/privacy-review.md`. They are not their conclusions.

**Privileged components that open-source choices bring in.**
1. **Node agent.** `smartctl_exporter` is shown running privileged as root `[FACT: S-21]`. Fluent Bit mounts the node's container log directory, which includes customer logs. The agent is "read-only" in Kubernetes terms (FR-55), but on the host it can read every device and every pod's log file. A compromised agent is a data-exposure risk beyond the trust-boundaries table's "reads that node's data". **Accepted (ARCH):** `node_exporter` and Fluent Bit run unprivileged with read-only mounts, and SMART runs in its own minimal pod and never with `privileged: true` (§3.1). SMART's device access can still reach the disks it reads. Confining Fluent Bit's mount to the platform-service log paths, where the platform's log layout allows it, stays `[RECOMMENDATION]`. Both need testing.
2. **Node actuator.** It must write host paths for A-1 and A-4. Its rights must be limited to the paths and devices the allowlist names, enforced by the mounts as well as the code (FR-78).
3. **GPU stack.** The NVIDIA GPU Operator installs drivers and device plugins on the host. It is a privileged third-party component on every GPU node, and it is part of the threat model.
4. **Admission webhooks.** The executor write gate and the image policy-controller are both in the API path. A bug in either can deny Nightshift writes or Nightshift pod starts.
   - *Executor write gate.* It is scoped to the executor identity, so it cannot block kubelet or other identities `[ACCEPTED: FR-68, ADR-IR1 §6]`, provided that the match conditions are total (G7).
   - *Image policy-controller.* It is scoped to Nightshift namespaces by a namespace label (§3.10). That scoping is `[RECOMMENDATION]`, not accepted. ADR-IR1 §6 rejects namespace labels as a basis for ownership because "namespace labels can be changed". Whether label scoping weakens FR-54 is not verified here.
5. **Installer identity (TD-24).** Installing Nightshift creates RBAC objects and the webhook configuration. The installer identity therefore holds rights equivalent to cluster-admin. It is a separate declared class. Its use is audited, anchored and notified to the customer `[ACCEPTED: ARCH]`. This is a residual risk next to OQ-23. A compromised installer, or a compromised Nightshift source, can replace the gate, the keys and the code.
6. **RBAC exceptions (FR-38).** The RBAC matrix lists `create` on `tokenreviews` and `subjectaccessreviews`, which store nothing, and the issuer's `create` on `serviceaccounts/token`, limited by `resourceNames` to the executor ServiceAccount `[ACCEPTED: ARCH]`. Any holder of cluster-admin can also mint executor tokens (OQ-23).

**Open source is not the same as safe (P4).**
- Every third-party image and Go module is pinned by digest or checksum, rebuilt or mirrored by Orvex, scanned (Grype or Trivy), listed in an SBOM (Syft) and signed (cosign) before it enters a release (FR-54).
- A vulnerability in any of them is shipped to 10,000 clusters by the same staged release path (FR-56). Patch latency is therefore bounded by the stage minimums of 4 days `[GUESS]` (PRD SM-5). An emergency patch never bypasses signing or the 2-of-3 rule. Only the stage minimums may be shortened, with a recorded human decision `[ACCEPTED: ARCH]`. OD-18 is closed. AD-18 in `safety-and-fleet-learning.md` decides the rollback signing rule (DQ-3) `[ACCEPTED: ARCH]`. Until Phase 7 this read "DQ-3 stays open" (Phase 7 note, 26 November 2026).

**Model serving.** The local model server receives L1-selected excerpts of untrusted log text (FR-35). It must:
- have no egress (TD-23).
- load weights only from the signed release.
- run without host privileges.

Its output is never trusted: the controller re-validates it (§3.5).

**Privacy.**
- **Local mode** keeps log content in the cluster (FR-31), only if TD-23's egress control is actually enforced (§6).
- **The log buffer and the Prometheus TSDB hold customer-derived data.** Their retention is set by the privacy review (NFR-18).
- **Hosted mode** depends on field minimisation and on a redactor whose recall is unmeasured (OQ-4). The vendor's data handling is a contract question (OQ-10, OQ-21).
- **Telemetry** uses Nightshift's own schema, not Prometheus remote-write, so customer-chosen label values cannot leave by accident (FR-71).

**Common-mode failure in shared checking code (TD-01, TD-12).**
- **Where the independence comes from.** The PRD makes the issuer, executor, gate and actuator each check an action themselves (FR-53, FR-68, FR-78). ADR-IR1 §6 states which components must be compromised for an unauthorised write: for an API write, the issuer **and** the gate. For a host action, the issuer and the actuator (R2-19). That independence holds against the **compromise** of one component.
- **What a shared bug does to it.** A **bug** in code the checkers share is present in all of them at once. If the shared classifier, grant lookup, effective-mode rule or detection-only check wrongly accepts an action, every checker that links the library accepts it in the same way. The layered checks then give no protection against that bug.
- **What else it hides.** The controller-versus-executor disagreement that PRD §3 turns into a refusal plus an Orvex alert cannot surface a bug that both share.
- **Accepted parts.** For the shared classifier and the single snapshot encoding, this risk follows from Farah's confirmed IR1 decision. For the other logic in the library, it follows from the shared policy core decision `[ACCEPTED: ARCH]`. OD-23 is closed.
- **Mitigation `[ACCEPTED: ARCH]`.** The independent second encoder (PT-38) and the grant-hash test vectors (DQ-7) are test-time checks. They reduce the risk of an encoding bug, but add no run-time independence.
- **Residual risk.** This is a residual risk for `docs/security/threat-model.md`.

**Tamper evidence.** The SQLite hash chain `[ACCEPTED: ARCH]` plus external anchors detect later rewriting of anchored records. They do not detect omission, and do not stop a cluster admin (PRD C06 residual risk, NFR-16). Tessera, a later option, would add consistency proofs. It would not change the omission or cluster-admin limits.

**What no technology here changes.**
- The OQ-23 residual risk: a cluster admin can remove the gate, the policy-controller, the pinned keys and the detector. The installer identity carries the same level of rights (item 5).
- IB-1, IB-2 and IB-3.

---

## 8. Resource and operational cost implications

**No number in this section is measured or sourced from a benchmark.** This section identifies what drives cost so that `docs/economics/cost-model.md` can model it. Phase 7 note, 26 November 2026: `cost-model.md` now exists and holds the cost figures. This section sets no cost or price, and the only resource figure it quotes, NFR-8's 1 GB `[GUESS]`, comes from the PRD. Phase 7 note, 28 November 2026: until then this sentence said that `cost-model.md` sets no cost, price or resource figure, which was not correct.

**Per-cluster footprint.** These are the long-running workloads the stack adds per cluster `[RECOMMENDATION]`:

| Scope | Workload | Count per cluster |
|---|---|---|
| Per node | Node agent pod (`node_exporter`, Fluent Bit) | 1 per node |
| Per node (OMK) | SMART pod (`smartctl_exporter`), where it works without `privileged: true` | 1 per node |
| Per node | Node actuator | 1 per node |
| Per node (GPU nodes) | GPU device plugin (and on OMK, GPU Operator components) | Local and hosted mode (CM-D1) |
| Per cluster | Cluster controller | 1. At most one acts, through the fencing epoch (§3.8) |
| Per cluster | Flux source and reconcile controllers (reference delivery design) | 1 set, unless Orvex's delivery tool replaces Flux (OD-15) |
| Per cluster | Executor, credential issuer, privacy gateway | 1 each `[ASSUMPTION]` |
| Per cluster | Audit service | 1 `[ACCEPTED: ARCH]` |
| Per cluster | Executor write gate | At least 2 `[ACCEPTED: ARCH]` (ADR-IR1 §6, round-2 fix R2-7) |
| Per cluster | Nightshift Prometheus | 1 |
| Per cluster | Sigstore policy-controller | 1 or more |
| Per cluster | Model server | On the cluster's GPU, in local and hosted mode. Local mode: L2 and L3. Hosted mode: L2 only (CM-D1) |

**Cost drivers to model.**
- **NFR-5 per node.** Two DaemonSets on every node, and a third on OMK nodes for SMART. Their combined CPU and memory are unmeasured. This is the largest per-node uncertainty, and it multiplies by every node in the fleet (OQ-20).
- **The local GPU.** One GPU per cluster, never shared across clusters (FR-74, OOS-17). Under CM-D1 it is present in local and hosted mode, because hosted mode keeps local L2 (`docs/economics/cost-model.md` §2.1). This is expected to dominate the cost of both modes. The cost model uses one 24 GB data-centre-class GPU `[ASSUMPTION]` and one 7B to 14B model class under Apache-2.0 `[ASSUMPTION]` `[ACCEPTED: ARCH]`. It names no vendor and no price. Its utilisation is OQ-7, and the break-even with hosted mode is FR-76.
- **Prometheus and the log buffer.** Memory and disk scale with series count, log volume and retention. All are unmeasured, and depend on cluster size (OQ-20).
- **Audit storage.** In-cluster PV size for 13 months `[GUESS]` of records (NFR-18), plus anchors at central and the customer sink.
- **Central services at 10,000 clusters.**
  - Lease signing: 10,000 clusters renewing every 15 min `[GUESS]` is about 11 signatures per second on average. That is derived arithmetic from labelled inputs, so it is `[GUESS]`.
  - Per-tenant approval-token keys in the HSM or KMS (FR-52).
  - Long-lived gRPC streams, one per cluster.
  - The central metrics store, receiving at most 1 GB `[GUESS]` per cluster per month (NFR-8).
- **Operations.** Mirroring, scanning and re-signing every third-party component for each release (FR-54). Key ceremonies for 2-of-3 signing (FR-57). TUF repository operation. These belong in FR-75's operational overhead.

**Measurements needed before any cost figure is credible.** BENCH for the model server and models (NFR-9). TC or SOAK for the node agent (NFR-5) and the controller (NFR-6). A fleet-scale simulation for central fan-out. None exists.

---

## 9. Open decisions and dependencies

### 9.1 Open technology decisions

OD-10, OD-11, OD-14, OD-18 and OD-23 to OD-29 are closed. All other ODs are open or updated. Rows marked **Closed (ARCH)** record a decision `[ACCEPTED: ARCH]`. Rows marked **Updated (ARCH)** keep an open part.

| ID | Decision | Depends on | Where resolved |
|---|---|---|---|
| OD-01 | Accept, change or reject every recommendation in §5 | Farah | This document |
| OD-02 | Do the node-agent containers fit NFR-5? If not, merge collectors (OTel Collector) or move log tailing off the node agent | TC/BENCH, OQ-20 | `docs/architecture/architecture.md` |
| OD-03 | Prometheus or VictoriaMetrics in each cluster | BENCH against NFR-6 | `docs/architecture/architecture.md` |
| OD-04 | **Updated (Phase 7).** Prometheus retention and log-buffer size and retention. privacy-review §4.1 sets the periods as `[GUESS]` values: Nightshift Prometheus 7 days and the controller log buffer 24 h | NFR-18, privacy review | `docs/security/privacy-review.md` |
| OD-05 | Source of certificate expiry without reading Secrets. Etcd latency source on OMK | OMK control-plane exposure | `docs/architecture/architecture.md` |
| OD-06 | How read records are produced for scrapes and log reads (NFR-15) | OQ-14 | `docs/architecture/architecture.md` |
| OD-07 | Drain implementation: Go port or Python sidecar | NFR-6, maintenance | `docs/architecture/intelligence.md` |
| OD-08 | **Updated (ARCH).** Local model server: llama.cpp `llama-server`, provisional, with vLLM if a benchmark requires it. Cost model inputs: one 24 GB data-centre-class GPU and one 7B to 14B model class under Apache-2.0, both `[ASSUMPTION]`. Still open: the L2/L3 models | OQ-8, PT-27, BENCH, NFR-9, OQ-21 | `docs/architecture/intelligence.md` |
| OD-09 | Hosted-model vendor | OQ-21, OQ-4, OQ-10 | Product Owner, `docs/security/privacy-review.md` |
| OD-10 | **Closed (ARCH).** Fargate is not supported in v1. Its nodes show as *not available* in the coverage report. FR-1 is unchanged and applies to the supported node types | None | §6 |
| OD-11 | **Closed (ARCH).** EKS in v1 means managed node groups on EC2 with Amazon Linux. Bottlerocket and EKS Auto Mode are not supported in v1 and show as *not available* | None | §6, §3.8 |
| OD-12 | Orvex approver signing mechanism (same WebAuthn path or another) | IB-1, OQ-17 | `docs/security/threat-model.md` |
| OD-13 | Transparency log for image signatures: public Rekor, private, or none | Security Owner | `docs/security/threat-model.md` |
| OD-14 | **Closed (ARCH).** The audit trail keeps the SQLite hash chain that NFR-16 requires. Tessera stays a later option | None | §3.11 |
| OD-15 | **Updated (ARCH).** Nightshift verifies its own TUF metadata and image signatures whatever tool delivers it. Flux is the reference design, with the conditions in §3.12. Still open: whether Orvex's existing delivery tool replaces Flux under the same conditions | Platform Owner (unknown tooling) | `docs/architecture/architecture.md` |
| OD-16 | Egress enforcement where the CNI does not enforce NetworkPolicy, and FQDN restriction for the gateway | OMK CNI, EKS CNI version | `docs/architecture/deployment-models.md` |
| OD-17 | Central metrics store (Thanos or VictoriaMetrics) | Fleet-scale load | `docs/architecture/architecture.md` |
| OD-18 | **Closed (ARCH).** An emergency patch never bypasses signing or the 2-of-3 rule. Only the stage minimums may be shortened, with a recorded human decision | None | §3.12, §7 |
| OD-19 | **Updated (ARCH).** The Kubernetes floor is 1.30. Below it, no API-write action runs. Monitoring and host actions continue, and the coverage report says so. IB-2 stays open. The service account token ID binding is a candidate only. It is stable from 1.32, and beta and on by default from 1.30 | IB-2 | `docs/architecture/architecture.md` |
| OD-20 | Cluster-side enforcement of the detection-only key's daily limit (FR-40) | TUF role design | `docs/architecture/safety-and-fleet-learning.md` |
| OD-21 | Rollout orchestrator for staged distribution, halts, promotion and rollback (FR-43, FR-56), including staged grant promotion (FR-56, Phase 1 closure). How it combines with TUF: per-stage repositories, per-cohort delegated targets, or targeting by the central distribution service | FR-43, FR-56, IB-3, DQ-2, DQ-3, R5-1 to R5-3 | `docs/architecture/safety-and-fleet-learning.md` |
| OD-22 | How an action request carries its trigger (*L1's own detection* or one fleet-rule ID). Whether the gate and the node actuator also check that the trigger is not detection-only, which needs the trigger bound into the credential or the snapshot | FR-40, FR-53, FR-68, FR-78, IB-2, ADR-IR1 snapshot schema | `docs/architecture/architecture.md` |
| OD-23 | **Closed (ARCH).** The shared policy core library is accepted. The mitigation is the second-language encoder in PT-38 and the grant-hash test vectors from DQ-7 | None | §3, §3.7, §7 |
| OD-24 | **Closed (ARCH).** Detection-only rules use one TUF repository with two terminating delegated roles on paths that never overlap, `rules/detection` and `rules/remediation`. The cluster loader enforces a strict detection-only schema by path and refuses a rule ID under both paths. The top-level targets role needs 2-of-3 signatures. The release pipeline tests that the paths do not overlap | None | §3.7, §3.10 |
| OD-25 | **Closed (ARCH).** Hold state is a signed rule-state document in deterministic CBOR with COSE, carried in every lease and pushed. One pipeline hold key may place a hold. Releasing a hold needs the authorised person's own signature plus 2-of-3 signatures. Freshness bound 15 min `[GUESS]`. A stale state means the rule is held | None | §3.10, §3.11 |
| OD-26 | **Closed (ARCH).** Each revocation entry is a COSE_Sign with at least two distinct keys of three pinned revocation keys. The list is wrapped in a COSE_Sign1 by the list key. The 2-of-3 rule applies to grant and approver key revocations | None | §3.10, TD-17 |
| OD-27 | **Closed (ARCH).** The executor logs in with a short-lived TokenRequest token minted by the issuer. The COSE credential is an internal authorisation record. No auto-mounted token. The issuer's token permission is limited by `resourceNames`. IB-2 stays open | None | §3.8, §3.10 |
| OD-28 | **Closed (ARCH).** `node_exporter` and Fluent Bit run unprivileged. SMART runs in its own minimal pod, never with `privileged: true`. Where that fails, SMART is off on that hardware and the FR-2 gap is recorded. Redfish stays a later source | None | §3.1, §7 |
| OD-29 | **Closed (ARCH).** The controller has read-only RBAC and no Lease. A fencing epoch from the audit service limits acting to one controller. FR-38 inspection allows and lists `tokenreviews`, `subjectaccessreviews` and the issuer's limited `serviceaccounts/token` create. The fencing design must be specified and tested (NFR-22) | None | §3.2, §3.8, §7 |
| OD-30 | **Updated (ARCH).** The installer identity is a separate declared class. It is audited, anchored and notified to the customer. Its rights are equivalent to cluster-admin, a residual risk next to OQ-23. Still open: the exact rights of the installer ServiceAccount, and whether Flux's reconcile controllers can run without a `cluster-admin` binding | OD-15, OQ-23 | `docs/architecture/architecture.md`, `docs/security/threat-model.md` |

### 9.2 PRD requirements that cannot yet be satisfied by the selected technology

These are stated as gaps. No PRD requirement is changed.

| Requirement | Gap | Blocker or dependency |
|---|---|---|
| FR-52, FR-53, FR-66, FR-68, FR-78 (approver assertion checks) | No component can ship signature verification | **IB-1** |
| FR-68 (gate links a write to its credential) | Candidate only (service-account JTI). Not designed or accepted | **IB-2** |
| FR-14, FR-56 (grant promotion) | Promotion stays blocked. No technology changes this. Once the threshold exists, FR-56 also requires the promotion to be distributed in stages, halted and rolled back like any policy release. TUF signs it, but no rollout mechanism is selected | **IB-3**, OD-21 |
| FR-43, FR-56 (staged rollout, halts, per-stage release test, rollback on every cluster that received the change) | TUF provides signing, versions and expiry, not staging. No rollout orchestrator is selected | OD-21 |
| FR-53, FR-68 (refusal of an action citing a detection-only rule) | The executor and issuer check is proposed (§3.7, §3.8). The trigger field it relies on is not defined, and an action that omits its trigger is not caught by this check | OD-22 |
| FR-68 on clusters below Kubernetes 1.30 | R5-5 is decided `[ACCEPTED: ARCH]`. The floor is 1.30. Below it, no API-write action runs. Monitoring and host actions continue, and the coverage report says so. API self-healing is unavailable on such clusters | Only the assumption that OMK meets 1.30 stays open |
| FR-1 on EKS Fargate, Auto Mode and Bottlerocket nodes | Not supported in v1. These nodes show as *not available* in the coverage report `[ACCEPTED: ARCH]`. FR-1 is unchanged and applies to supported node types. DaemonSets are not supported on Fargate `[FACT: S-9]` | §6. OD-10 and OD-11 closed |
| FR-78 host actions on Amazon Linux managed node groups | Untested. No host action is offered where the actuator does not work (PRD §14) | Failure catalogue, TC |
| FR-2 SMART on OMK hardware that needs `privileged: true` | SMART is switched off on that hardware and shows as *not available* (PRD §14). FR-2 is not changed | OQ-5, Redfish as a later source |
| FR-43, R5-3 (hold state) | Format, signers and freshness decided `[ACCEPTED: ARCH]`. No propagation target set. A disconnected cluster in practice runs no rule-triggered action | OQ-9, OQ-17 |
| FR-57, FR-79 (revocation list) | Format and the 2-of-3 entry rule decided `[ACCEPTED: ARCH]`. Key holders not named | OQ-17 |
| FR-53, FR-68 (executor credential) | The TokenRequest token carries the whole executor RBAC and can be reused within its life. Only the gate can scope it to one action | **IB-2** |
| FR-66, OQ-23 (installer) | The installer identity holds rights equivalent to cluster-admin. It is audited, anchored and notified, but not prevented | OQ-23, OD-30 |
| FR-31, FR-71 (egress) | Holds only where the CNI enforces egress policy | OD-16 |
| NFR-20 (reconciliation with the API audit log) | Source unreadable or undesigned on both platforms | **OQ-19** |
| NFR-5, NFR-6, NFR-9 | Unmeasured | BENCH, TC, SOAK |
| NFR-21 (never evicted before customer pods) | `preemptionPolicy: Never` alone does not establish eviction ordering | `[ASSUMPTION: mechanism]` in the PRD |
| NFR-22 (fencing) | Fencing epoch from the audit service, no Lease `[ACCEPTED: ARCH]`. It is a design to be specified, not proven | `docs/architecture/architecture.md`. NFR-22 failover test |
| FR-2 (NIC hangs, ECC) on every OMK hardware model | Coverage unknown | **OQ-5** |
| FR-32, FR-72 (hosted mode) | Redactor recall unmeasured | **OQ-4**, OQ-10 |
| NFR-2, FR-8 accuracy | Unmeasured | **OQ-6** |

### 9.3 Contradictions found

The Orvex brief, the product brief and PRD revision 7 do not contradict each other on technology. One item needs Farah's attention but is not a contradiction:
- **FR-1 says "on every node, on OMK and EKS".** On EKS Fargate a DaemonSet cannot run. This is a platform limitation, not a conflict between project sources. v1 does not support Fargate, Auto Mode or Bottlerocket nodes `[ACCEPTED: ARCH]`. Their nodes show as *not available*. It is recorded as a gap (§9.2), and FR-1 is unchanged.

The product brief states that nothing is built and that no prototype is built in this package (product brief, status table), consistent with PRD §0.

---

## 10. References and sources

Licence claims come from each project's LICENSE file. CNCF maturity claims come from the CNCF landscape data file (S-85) unless another source is given.

**Project sources**
- The Orvex brief: the Orvex AI Intern Design Brief, supplied separately and not kept in this repository. Phase 7 note, 28 November 2026: the copy formerly in `research/` was removed from the repository.
- `docs/product/product-brief.md`.
- `docs/product/PRD.md`, revision 8.
- `docs/COVERAGE.md`.
- `research/open-questions.md`.
- `AI_LOG.md`.
- `ADR-IR1-cross-boundary-authority.md`, in the IR1 architecture folder under `_bmad-output/planning-artifacts/architecture/`, §4.2 and §6.
- `ARCHITECTURE-SPINE.md`, in the IR1 architecture folder under `_bmad-output/planning-artifacts/architecture/`, status section (which IR1 decisions Farah has confirmed).

**Kubernetes**
- S-1. Dynamic admission control, `matchConditions`: https://kubernetes.io/docs/reference/access-authn-authz/extensible-admission-controllers/
- S-2. ValidatingAdmissionPolicy: https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/
- S-3. Feature gates (`ServiceAccountTokenJTI` and related): https://kubernetes.io/docs/reference/command-line-tools-reference/feature-gates/
- S-4. Service accounts administration (`authentication.kubernetes.io/credential-id`): https://kubernetes.io/docs/reference/access-authn-authz/service-accounts-admin/
- S-5. Projected volumes, service account token `expirationSeconds` and `audience`: https://kubernetes.io/docs/concepts/storage/projected-volumes/
- S-6. Pod priority and preemption, non-preempting PriorityClass: https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/
- S-7. `client-go` leaderelection: https://pkg.go.dev/k8s.io/client-go/tools/leaderelection
- S-8. Auditing: https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/
- S-15. Network policies: https://kubernetes.io/docs/concepts/services-networking/network-policies/
- S-44. CEL in Kubernetes: https://kubernetes.io/docs/reference/using-api/cel/

**AWS and node operating systems**
- S-9. EKS on Fargate: https://docs.aws.amazon.com/eks/latest/userguide/fargate.html
- S-10. EKS Auto Mode: https://docs.aws.amazon.com/eks/latest/userguide/automode.html
- S-11. EKS Auto Mode instances: https://docs.aws.amazon.com/eks/latest/userguide/automode-learn-instances.html
- S-12. EKS control plane logs: https://docs.aws.amazon.com/eks/latest/userguide/control-plane-logs.html
- S-13. EKS node health and auto-repair: https://docs.aws.amazon.com/eks/latest/userguide/node-health.html and https://docs.aws.amazon.com/eks/latest/userguide/node-repair.html
- S-14. Amazon VPC CNI network policy: https://docs.aws.amazon.com/eks/latest/userguide/cni-network-policy.html
- S-17. EKS Kubernetes versions: https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html
- S-18. EKS accelerated AMIs: https://docs.aws.amazon.com/eks/latest/userguide/ml-eks-optimized-ami.html
- S-19. Bottlerocket security features: https://github.com/bottlerocket-os/bottlerocket/blob/develop/SECURITY_FEATURES.md
- S-78. Amazon S3 Object Lock: https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html

**Collection, storage and detection**
- S-16. Cilium DNS-based policy (`toFQDNs`): https://docs.cilium.io/en/stable/security/policy/layer3/
- S-20. `node_exporter`: https://github.com/prometheus/node_exporter (README, LICENSE, `collector/filesystem_common.go`)
- S-21. `smartctl_exporter`: https://github.com/prometheus-community/smartctl_exporter
- S-22. smartmontools licence: https://github.com/smartmontools/smartmontools (COPYING, `smartctl.cpp` SPDX header)
- S-23. Prometheus Agent mode: https://prometheus.io/docs/prometheus/latest/prometheus_agent/
- S-24. PromQL functions, `predict_linear`: https://prometheus.io/docs/prometheus/latest/querying/functions/
- S-25. kube-state-metrics: https://github.com/kubernetes/kube-state-metrics
- S-26. Fluent Bit Kubernetes filter: https://docs.fluentbit.io/manual/data-pipeline/filters/kubernetes
- S-27. Fluent Bit README and licence: https://github.com/fluent/fluent-bit, Fluentd graduation: https://www.cncf.io/projects/fluentd/
- S-28. Grafana Loki licence: https://github.com/grafana/loki (LICENSE)
- S-29. Promtail end of life: https://grafana.com/docs/loki/latest/send-data/promtail/
- S-30. VictoriaMetrics and VictoriaLogs licences: https://github.com/VictoriaMetrics/VictoriaMetrics and https://github.com/VictoriaMetrics/VictoriaLogs (LICENSE)
- S-31. OpenTelemetry Collector `hostmetrics` and `filelog` receivers: https://github.com/open-telemetry/opentelemetry-collector-contrib (receiver READMEs)
- S-32. OpenTelemetry CNCF status: https://www.cncf.io/projects/opentelemetry/
- S-33. Vector licence: https://github.com/vectordotdev/vector (LICENSE)
- S-41. Drain3: https://github.com/logpai/Drain3
- S-42. gonum `stat`: https://pkg.go.dev/gonum.org/v1/gonum/stat
- S-43. CEL specification: https://github.com/google/cel-spec, `cel-go` licence: https://github.com/google/cel-go
- S-50. SQLite copyright: https://www.sqlite.org/copyright.html
- S-51. bbolt licence: https://github.com/etcd-io/bbolt (LICENSE)

**Models and serving**
- S-34. vLLM structured outputs: https://docs.vllm.ai/en/latest/features/structured_outputs.html, licence: https://github.com/vllm-project/vllm
- S-35. vLLM engine arguments: https://docs.vllm.ai/en/latest/configuration/engine_args.html
- S-36. llama.cpp server: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md, GBNF: https://github.com/ggml-org/llama.cpp/blob/master/grammars/README.md
- S-37. Ollama licence: https://github.com/ollama/ollama (LICENSE)
- S-38. Presidio: https://presidio.dataprivacystack.org/ (repository now https://github.com/data-privacy-stack/presidio)
- S-39. gitleaks licence: https://github.com/gitleaks/gitleaks (LICENSE)
- S-40. trufflehog licence: https://github.com/trufflesecurity/trufflehog (LICENSE)
- S-48. NVIDIA GPU Operator licence: https://github.com/NVIDIA/gpu-operator (LICENSE)
- S-49. NVIDIA device plugin licence: https://github.com/NVIDIA/k8s-device-plugin (LICENSE)
- S-52. Model licences:
  - Qwen3: https://huggingface.co/Qwen/Qwen3-8B
  - Mistral Small 3.2: https://huggingface.co/mistralai/Mistral-Small-3.2-24B-Instruct-2506
  - Granite: https://huggingface.co/ibm-granite/granite-3.3-8b-instruct and https://huggingface.co/ibm-granite/granite-4.0-h-small
  - Phi-4: https://huggingface.co/microsoft/phi-4
  - gpt-oss-20b: https://huggingface.co/openai/gpt-oss-20b
  - Llama 3.1 and 4 licences: https://github.com/meta-llama/llama-models (`models/llama3_1/LICENSE`, `models/llama4/LICENSE`)
  - Gemma Terms of Use: https://ai.google.dev/gemma/terms
  - Gemma 4 metadata: https://huggingface.co/google/gemma-4-31B-it

**Policy, signing and identity**
- S-45. OPA bundle signing: https://www.openpolicyagent.org/docs/management-bundles
- S-46. OPA CNCF status: https://www.cncf.io/projects/open-policy-agent-opa/
- S-47. Cedar: https://github.com/cedar-policy/cedar
- S-53. TUF specification v1.0.37: https://theupdateframework.github.io/specification/latest/
- S-54. go-tuf: https://github.com/theupdateframework/go-tuf
- S-55. RSTUF: https://repository-service-tuf.readthedocs.io/en/latest/
- S-56. cosign key management: https://docs.sigstore.dev/cosign/key_management/overview/
- S-57. cosign PKCS#11: https://docs.sigstore.dev/cosign/signing/pkcs11/
- S-58. cosign sign and verify references: https://github.com/sigstore/cosign/blob/main/doc/cosign_sign.md and https://github.com/sigstore/cosign/blob/main/doc/cosign_verify.md
- S-59. Sigstore policy-controller: https://docs.sigstore.dev/policy-controller/overview/
- S-60. Kyverno `verifyImages`: https://release-1-18-0.kyverno.io/docs/policy-types/cluster-policy/verify-images/overview/
- S-61. HashiCorp BSL announcement: https://www.hashicorp.com/en/blog/hashicorp-adopts-business-source-license
- S-62. OpenBao PKCS#11 seal: https://openbao.org/docs/configuration/seal/pkcs11/
- S-63. RFC 8949, CBOR: https://www.rfc-editor.org/rfc/rfc8949.txt
- S-64. fxamacker/cbor: https://github.com/fxamacker/cbor
- S-65. RFC 9052, COSE: https://www.rfc-editor.org/rfc/rfc9052.txt
- S-66. veraison/go-cose: https://github.com/veraison/go-cose
- S-67. W3C WebAuthn Level 3: https://www.w3.org/TR/webauthn-3/
- S-68. go-webauthn: https://github.com/go-webauthn/webauthn
- S-69. SPIRE concepts: https://spiffe.io/docs/latest/spire-about/spire-concepts/
- S-71. Syft, Grype and Trivy licences: https://github.com/anchore/syft, https://github.com/anchore/grype, https://github.com/aquasecurity/trivy
- S-72. SLSA specification v1.2: https://slsa.dev/spec/v1.2/provenance
- S-73. Flux `OCIRepository`: https://fluxcd.io/flux/components/source/ocirepositories/
- S-74. Keycloak: https://github.com/keycloak/keycloak

**Audit, transport and observability**
- S-75. Trillian: https://github.com/google/trillian
- S-76. Trillian Tessera: https://github.com/transparency-dev/tessera
- S-77. immudb licence: https://github.com/codenotary/immudb (LICENSE)
- S-79. Ceph RGW bucket operations (Object Lock): https://docs.ceph.com/en/latest/radosgw/s3/bucketops/
- S-80. NATS leaf nodes: https://docs.nats.io/running-a-nats-service/configuration/leafnodes
- S-81. gRPC core concepts: https://grpc.io/docs/what-is-grpc/core-concepts/
- S-82. Healthchecks self-hosting: https://healthchecks.io/docs/self_hosted/
- S-83. Thanos: https://github.com/thanos-io/thanos
- S-84. Grafana Mimir licence: https://github.com/grafana/mimir (LICENSE)
- S-85. CNCF landscape data (maturity and dates for TUF, SPIFFE/SPIRE, cert-manager, Kyverno, Flux, Argo, Keycloak, Thanos, gRPC, NATS, CloudNativePG, Alertmanager licence from https://github.com/prometheus/alertmanager): https://raw.githubusercontent.com/cncf/landscape/master/landscape.yml

**Claims not confirmed, and therefore not relied on.**
- That ValidatingAdmissionPolicy *cannot* verify signatures. The page lists no such function, so this is this document's reading.
- That the cosign `--tlog-upload` flag is deprecated.
- That `node_exporter`'s `edac` collector covers ECC on every platform.
- That EKS Auto Mode bans privileged pods or `hostPath`. No AWS page states this.
- The Ratify–Gatekeeper integration page.
- RSTUF's OpenSSF status, and OpenBao's foundation affiliation.
- The licences of `client-go`, Go, Helm, Argo CD's full repository, Ceph and the VictoriaMetrics cluster version `[NOT VERIFIED]`.
- NATS's and CloudNativePG's CNCF moves. They appear only in the landscape data `[NOT VERIFIED]`.

