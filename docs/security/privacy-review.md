# Nightshift privacy review

| Status | |
|---|---|
| Sources | Orvex brief (the Orvex AI Intern Design Brief, supplied separately and not kept in this repository), `docs/product/PRD.md` revision 8, the IR1 spine and ADR-IR1 in the IR1 architecture folder under `_bmad-output/planning-artifacts/architecture/`, the four architecture documents in `docs/architecture/`, `docs/reliability/failure-catalogue.md`, `research/open-questions.md`, `AI_LOG.md` |
| Built | Nothing |
| Tested | Nothing. Every test named here is planned |
| Validation | None by Orvex. No customer has seen this review |
| Operationally authorized | Nothing |
| Accepted | Every item labelled `[ACCEPTED]`, `[ACCEPTED: ARCH]`, `[ACCEPTED: FC]`, `[ACCEPTED: PRIV]` or `[ACCEPTED: TM]`. Accepted means decided as design. It does not mean implemented, tested or enforced |
| Proposed | Every item labelled `[PROPOSED]`. The hosted request types and field lists in §6, which FR-33 says this review approves, are no longer proposed. Farah accepted them (D13) |
| Still assumed | Every item labelled `[ASSUMPTION]`, `[GUESS]` or `[OPEN]` |
| Review | Drafted with AI assistance. Reviewed and accepted by Farah as a design draft. |

Hosted mode stays disabled `[ACCEPTED]`. IB-1, IB-2 and IB-3 are open implementation blockers `[ACCEPTED]`. Nothing here solves any of them.

## 0. Labels

The labels follow `docs/architecture/architecture.md` §1, with one addition, `[DERIVED]`.

- `[ACCEPTED]`: a decision recorded in PRD revision 8 or in the IR1 confirmation list, or one of Farah's Q1 to Q7 decisions.
- `[ACCEPTED: ARCH]`: a decision of the technology and architecture rounds, recorded in `technology-decisions.md`, the spine memlog, PRD §15 DC-1 to DC-8, or `research/open-questions.md` UA-8 to UA-11, as defined in `architecture.md` §1.
- `[ACCEPTED: FC]`: a decision of the failure catalogue round, recorded in `failure-catalogue.md`.
- `[ACCEPTED: PRIV]`: a decision of the privacy review round, D1 to D14, recorded in this document for the first time.
- `[ACCEPTED: TM]`: a decision of the threat model round, T1 to T7, recorded in `threat-model.md`. In this document it marks T7, which was decided in the threat model round, not in D1 to D13.
- A tag names a round of decisions and carries no date. None of these decisions is validated by Orvex. Accepted means decided as design, not implemented or tested.
- `[PROPOSED]`: a recommendation not yet accepted.
- `[ASSUMPTION]`: a reading taken as a basis until confirmed.
- `[GUESS]`: a value with no evidence yet.
- `[OPEN]`: not decided.
- `[DERIVED]`: added for this review. A finding this review draws from the cited sources. No source states it in those words. Each one names its sources.

No `[ACCEPTED]` item is validated by Orvex.

**Rule and control.** Many accepted items are architectural rules, for example "every byte leaves through the privacy gateway". A rule becomes an enforced control only when it is built and its test has passed. No control in this document is built or tested.

## 1. Scope and sources

The Orvex brief asks: "Logs contain customer data. When a hosted model is used, how do you limit what it sees, strip private data first, and prove it to a customer?" Two ground rules apply.
- **Two ways to run the model.** "Only a model on a GPU inside the cluster keeps private data in. Otherwise, use a trusted hosted model and limit what it sees."
- **Nothing done in secret.** "Everything Nightshift reads and changes is recorded where the customer can see it, and it holds only the rights it needs."

`docs/COVERAGE.md` row 5 groups the answer under four headings. This review uses them.

| Heading | Requirements | Section |
|---|---|---|
| Limit | FR-31, FR-33, FR-35, FR-36, FR-71, FR-80, FR-82, OOS-10, OOS-11, OOS-17 | §3, §5, §6 |
| Strip | FR-32, FR-39, FR-72 | §5, §6 |
| Prove | FR-34, FR-81, NFR-15, NFR-17, NFR-18, FR-70 | §4, §7, §8 |
| Tenancy and consent | FR-37, FR-44, FR-73 | §9 |

Out of scope here: the threats to Nightshift's own controls, the RBAC matrix and IB-1. They belong to `docs/security/threat-model.md`, which Farah reviewed and accepted as a design draft.

## 2. What Nightshift reads

| Source | Reader | Customer data | Status |
|---|---|---|---|
| Disk, inode, memory, CPU and link usage (FR-1) | Node agent, `node_exporter` | Low. Numeric values | `[ACCEPTED]`. Node agent makeup `[PROPOSED]` |
| Hardware signals on OMK (FR-2) | Node agent. SMART in its own pod | Device identifiers | `[ACCEPTED: ARCH]` (AD-24) |
| Kubernetes state and events (FR-4) | Controller informer | Yes. Object names, namespaces and event messages can be chosen by the customer | `[ACCEPTED]` |
| Platform-service metrics and logs, and node system services (FR-5) | Prometheus scrape. Fluent Bit into the controller's bounded log buffer | Yes. The brief says "Logs carry customer data". Only services on the hosted allowlist may feed a hosted request (D10) | Tailing scope `[PROPOSED]` (`technology-decisions.md` §3.3). Allowlist `[ACCEPTED: PRIV]` (D10) |
| Logs of Quornex-managed databases and queues | Fluent Bit, as platform-service logs under FR-5 | Yes. Treated as customer data, and the first class excluded from hosted requests (D7, D10). These services are customer-owned in the ownership map (UA-5, AD-7) | `[ACCEPTED: PRIV]` (D7). Identifying these logs by the signed ownership map `[PROPOSED]` |
| Every container log file on the node | Fluent Bit, through its mount | Yes. The mount includes customer pod logs, so a compromised agent can read every pod's log on its node | `[ACCEPTED: ARCH]` as a known exposure (AD-24). Confining the mount to platform-service log paths `[PROPOSED]` |
| Raw disk devices | SMART pod, OMK only | Device-level access to the disks it reads | Accepted exception (`AI_LOG.md` §11 D, AD-24) |
| Kubernetes API audit log | Execution-record reconciler (NFR-20) | Yes | OQ-19 `[OPEN]` |
| Live pod lists for impact | Issuer, executor, gate, actuator | Pod names | `[ACCEPTED]` (AD-1). Read rights to be listed in the RBAC matrix of the threat model |

**Read records.** One read record per signal source and signal type per audit interval of 5 min `[GUESS]`. It names the source, signal type, time range, purpose and reading component, and copies no content (PRD §3, NFR-15). Treating this as meeting "everything Nightshift reads is recorded" is an `[ASSUMPTION]` that needs customer confirmation. OQ-14 is v1-blocking and `[OPEN]`. How read records are produced for scrapes and log reads is OD-06 `[OPEN]`.

`[DERIVED]` A read record proves that a source was read. It does not show the customer which log lines were read, because it copies no content. Sources: PRD §3 *Read record*, NFR-15, OQ-14.

## 3. Data flows

### 3.1 The single exit

Every byte Nightshift sends outside the cluster leaves through the privacy gateway (FR-71, AD-22) `[ACCEPTED]`. This is an architectural rule. Every connection is opened by the cluster `[PROPOSED]`. A default-deny egress NetworkPolicy covers every Nightshift namespace, and only the gateway may leave `[PROPOSED]`. Whether it is enforced depends on the CNI (OD-16) `[OPEN]`. Core NetworkPolicy has no FQDN peers, so restricting the gateway by name is also OD-16 `[OPEN]`. How Flux's registry traffic passes the gateway is `[OPEN]` (`architecture.md` A-17).

`[DERIVED]` The local-mode promise that no log content leaves the cluster (FR-31) holds only where egress policy is enforced. Sources: `technology-decisions.md` §7 *Privacy*, `deployment-models.md` §5.

### 3.2 Flows that leave the cluster

**Every flow through the gateway gets a record `[ACCEPTED: PRIV]` (D8).** Small flows keep their exact bytes. Larger flows keep the destination, size and content hash. The flows FR-34 names keep their exact bytes whatever their size, so D8 adds records and removes none. The size threshold between small and larger is `[OPEN]`. The assignment of each flow below is `[PROPOSED]`. Once PR-20 sets the threshold, each flow's assignment follows it `[PROPOSED]`.

**Record timing `[PROPOSED]`.** The record of an anchor send is written after the send, because the anchor carries the chain head that the record would change. The next anchor covers that record. Polling flows, which the cluster uses when a push stream is down, keep compact records of destination, size and hash. The audit storage volume these records add is open item PR-34, owned by `docs/economics/cost-model.md`.

**During an audit-service outage `[ACCEPTED: PRIV]` (D11).** The gateway sends only safety flows: the escalation of the audit outage, the kill-switch notification to Orvex and watchdog traffic. Each keeps a buffered record that is written when the audit service returns. Every other flow waits.

`[DERIVED]` Under D11, lease renewals and approval requests also wait during an audit outage. A hosted request does not wait. It is rejected, and the incident gets L1 diagnosis only (§6.5, D14 Phase 5.1 amendment). Until Phase 7 this sentence said that hosted requests also wait (Phase 7 note, 26 November 2026). This removes no safety function, because every action and credential issue already stops while the audit service is down. Sources: AD-26, NFR-19, FR-79.

`[DERIVED]` An audit outage longer than the 4 h `[GUESS]` lease life also ends automatic actions through lease lapse. They stay stopped until a fresh lease arrives after the audit service returns. Sources: FR-79, AD-26.

| Flow | Destination | Content | Recorded as | Mode | Status |
|---|---|---|---|---|---|
| Telemetry | Orvex central | Schema-allowlisted metric names, numeric values and Nightshift-generated IDs. No log text and no customer-chosen names in labels (FR-71) | Schema version, size and content hash. Full bytes for 30 days `[GUESS]` (FR-34) | All | `[ACCEPTED]`. The no-names rule is `[ASSUMPTION]` |
| Fleet description of an unmatched incident (FR-39) | Orvex central | Signal names, values, action IDs and Nightshift-generated IDs. No log text, even redacted | Exact bytes (FR-34) | All | `[ACCEPTED]`. Structured-only is `[ASSUMPTION]` |
| Decision snapshot inputs | Approval service, which builds the snapshot (AD-3, AD-21) | Cluster ID, action ID, target, parameters, precondition results, blast radius, owner, classes, grant fields and, for evictions, the affected customer pods by namespace, name and UID (ADR-IR1 §4.2) | Exact bytes | All | Fields `[ACCEPTED]`. Record `[ACCEPTED: PRIV]` (D8). Name handling §5.3 |
| Approval requests and notifications (FR-80) | Approval service and notification channels | L1-generated fields only. Notifications carry no names (§5.3) | Exact bytes (FR-34) | All | `[ACCEPTED]`. No names `[ACCEPTED: PRIV]` (D5) |
| Hosted-model request (FR-32, FR-33) | Hosted model, by direct call from the cluster gateway only. A relay is out of scope for the initial hosted design (§6.3, PR-32) | §6 field lists only, validated and aliased, excerpt redacted, at most 4,000 `[GUESS]` tokens (FR-82) | Exact bytes (FR-34), acknowledged before the send (§6.5.3). A blocked request keeps its request ID, size and hash (§6.2). A rejected request keeps the record of §6.5.1 | Hosted only | `[ACCEPTED]`. Field lists `[ACCEPTED: PRIV]` (D13). Validation, aliases and vendor envelope `[ACCEPTED: PRIV]` (D14) |
| Audit anchors (NFR-16) | Orvex central and the customer sink | The chain head hash, at least every 5 min `[GUESS]` | Exact bytes, written after the send and covered by the next anchor | All | Flow `[ACCEPTED]`. Record `[ACCEPTED: PRIV]` (D8). Timing `[PROPOSED]` |
| Refusal and bundle-version reports (AD-8, AD-21) | Approval service | Request IDs, refusal codes, bundle version | Exact bytes, as small flows `[PROPOSED]` | All | Flows `[ACCEPTED: ARCH]`. Record `[ACCEPTED: PRIV]` (D8) |
| Watchdog, coverage report and usage (FR-6, FR-48) | Watchdog and usage collection | Operational metadata | Destination, size and hash, as larger flows `[PROPOSED]` | All | Flows `[ACCEPTED]`. Record `[ACCEPTED: PRIV]` (D8). Watchdog traffic is a safety flow under D11 |
| Polling requests when a push stream is down | Orvex central | Request for the latest lease, revocation list, hold state or kill-switch state | Compact records `[PROPOSED]` | All | Polling `[ACCEPTED: ARCH]` (AD-22) |
| Flux registry traffic | Registry | Image and artefact requests | Destination, size and hash `[PROPOSED]` | All | Path `[OPEN]` (A-17) |

`[DERIVED]` Telemetry and fleet descriptions carry no customer-chosen names. Approval traffic does, because the snapshot is built at Orvex central from live target data. Sources: FR-71, FR-39, AD-3, ADR-IR1 §4.2.

### 3.3 Inbound flows

The Orvex kill switch, the revocation list, the hold-state document, rule revocations and lease renewals arrive over cluster-initiated streams `[PROPOSED]`. The gateway writes them to the audit service (AD-12) `[ACCEPTED: ARCH]`, so each already leaves a record.

`[DERIVED]` These inbound documents carry no customer data. They hold signed Orvex state, revocation entries, rule IDs and lease fields only. Sources: AD-4, AD-12, AD-17, FR-65, FR-79.

### 3.4 By mode

| | Local (default) | Hosted | L1 only |
|---|---|---|---|
| Model location | GPU inside the cluster (OOS-17), for L2 and L3 | L2: GPU inside the cluster (OOS-17). L3: hosted vendor, through the gateway only, for eligible L3 requests only (D3, D10). The GPU stays in hosted mode (CM-D1, `docs/economics/cost-model.md` §2.1) | No model |
| Log content leaving the cluster | None (FR-31), where egress policy is enforced | Redacted excerpts inside §6 field lists, only from services on the hosted allowlist (D10). Never from Quornex-managed databases and queues (D7) | None |
| Incidents on services not on the allowlist | Local model as usual | No hosted request is built (D10). Whether local L2 serves them under CM-D1 is CM-Q9 `[OPEN]`. Until Phase 7 this cell began with L1 diagnosis only (Phase 7 note, 26 November 2026) | L1 diagnosis only |
| Other flows | §3.2 rows except the hosted request | All §3.2 rows | §3.2 rows except the hosted request |
| Status | `[ACCEPTED]` | Disabled `[ACCEPTED]`. Enabling needs FR-72's gate passed and the customer's opt-in (FR-36, FR-72) `[ACCEPTED]`. Farah accepted §6 under FR-33 `[ACCEPTED: PRIV]` (D13), which enables nothing by itself. The D14 conditions of §6.5.5 also apply `[ACCEPTED: PRIV]`. Allowlist rule `[ACCEPTED: PRIV]` (D10) | `[ACCEPTED]`. A customer choice |

## 4. Storage and retention

### 4.1 Retention decisions

NFR-18 asks for periods for audit records, collected logs, incident records and telemetry. NFR-18's 13 months is a minimum `[ACCEPTED: PRIV]` (D1). Every store with a stated period gets a default deletion point equal to that period, as a `[GUESS]`, and expires when it is reached. Orvex or the customer can replace any of these values `[ACCEPTED: PRIV]` (D9). Anchors stay for at least the life of the customer contract (D1). Stores with no stated period stay `[OPEN]`. This section sets OD-04's periods, which `architecture.md` §15 assigns to this review. Sizes stay `[OPEN]`.

| Store | Location | Customer data | Default deletion point | Basis |
|---|---|---|---|---|
| Audit trail chained records (headers with payload hash, size and schema) | In cluster, audit service, SQLite hash chain (AD-26) | Low. Metadata | 13 months `[GUESS]`, then expire as whole anchored segments (§4.2) | NFR-18 minimum. D2, D9, D12 |
| Audit trail payload bytes (hosted payloads, approval messages, fleet descriptions, incident text) | In cluster, audit service, outside the chain | Yes | 13 months `[GUESS]`, then expire | NFR-18 minimum, FR-34. D2, D9 |
| Alias maps of hosted requests | In cluster, audit service, stored with the request payload (§6.2) | Yes. Maps aliases back to real names | 13 months `[GUESS]`, with the payload it belongs to | D9. Alias map `[PROPOSED]` |
| Blocked payload records (request ID, size and hash) | In cluster, audit service, chained | No content kept | 13 months `[GUESS]`, with the chain | §6.2. D9 |
| Full bytes of telemetry batches | In cluster, audit service, outside the chain | Low | 30 days `[GUESS]`, then hash, size and schema only in the chain | FR-34. D2, D9 |
| Controller bounded log buffer (collected logs) | Controller volume | Yes | 24 h `[GUESS]` | Recent logs for L1 detection and L3 excerpts (`technology-decisions.md` §3.3). D9. Size `[OPEN]` |
| Nightshift Prometheus | In cluster | Labels may carry names | 7 days `[GUESS]` | Covers the 6 h fit window `[GUESS]` with margin for evidence and replay (`technology-decisions.md` §3.3). D9 |
| Controller buffer during an audit-service outage | Controller | Yes | Until the audit service accepts the records | NFR-19. Size `[OPEN]` (`architecture.md` A-12) |
| Node-local execution record | Each node, actuator | Paths and targets | 13 months `[GUESS]` | Authoritative for executed host actions (AD-12). D9. Fitting within NFR-7 is an `[ASSUMPTION]` |
| Fluent Bit position database | `emptyDir` | No | Pod life | AD-24 |
| Names in approval records at Orvex central (target and affected pods) | Orvex central | Yes | 30 days `[GUESS]`, then removed `[ACCEPTED: PRIV]` (D1) | The cluster trail keeps the snapshot bytes for later checks `[PROPOSED]` (AD-26) |
| Approval records at Orvex central after names are removed (snapshot hash and Nightshift IDs) | Orvex central | Low | 13 months `[GUESS]` | Same period as the cluster trail, so an approval can be checked against both. D9 |
| Telemetry at Orvex central | Orvex central | Low | 90 days `[GUESS]` | Cost and fleet analysis (FR-48). D9 |
| Fleet descriptions at Orvex central | Orvex central | Structured only | 13 months `[GUESS]` | Rule validation replays against the incident corpus (FR-40). D9 |
| Anchors at Orvex central | Orvex central | Hashes only | At least the life of the customer contract `[ACCEPTED: PRIV]` (D1) | They hold only hashes, and the boundary records left after segment expiry verify against them |
| Anchors at the customer sink | Customer-chosen sink, Object Lock `[PROPOSED]` | Hashes only | At least the life of the customer contract `[ACCEPTED: PRIV]` (D1). The sink is the customer's, so this is a setting the customer must keep `[ASSUMPTION]` | As above. NFR-16. Object Lock form `[PROPOSED]` (P7, below) |
| Hosted vendor copy of a request | Vendor | Redacted payload | `[OPEN]`. A selection criterion, not a Nightshift setting (§6.3) | OQ-21 |
| Incident replay corpus content | Orvex central | `[OPEN]` | `[OPEN]` | FR-40 names it but no source defines its content |
| Backups and volume snapshots of any store above | Not designed | Yes, as for the source store | `[OPEN]` | No source mentions backups |
| Nightshift component logs and crash dumps | Each component | May hold request contents | `[OPEN]` | No source sets what they may contain |
| Notification channel history | Third-party channel | Low, because notifications carry no names (D5) | `[OPEN]`. Set by the channel | FR-80 |

**Anchors at the customer sink under Object Lock `[PROPOSED]` (P7).** Object Lock needs a fixed retain-until date. "At least the life of the contract" is therefore expressed as a long fixed period that is extended before it ends. This needs checking against the Object Lock documentation before it is relied on (PR-35).

`[DERIVED]` Once names at central are removed after 30 days `[GUESS]`, a past approval at central can be checked only against the snapshot hash. The names behind that hash survive only in the cluster trail. Sources: FR-52, AD-3, AD-26.

**Orvex staff access to central stores** is not designed. It is open item PR-23, owned by `docs/security/threat-model.md` `[OPEN]`.

**Encryption.** No source states encryption at rest for any store. This review makes no such claim `[OPEN]`. TLS between in-cluster components and mutual TLS to Orvex central are `[PROPOSED]` (AD-15, AD-22).

### 4.2 Deletion in an append-only trail (PR-9)

The tension. NFR-18 requires retention periods. NFR-16 makes the trail append-only, and AD-12 gives the audit service no API to update or delete a record `[ACCEPTED: ARCH]`.

**Design `[ACCEPTED: PRIV]` (D2).**
- Payload bytes live outside the hash chain, each with its own retention timer. The chain keeps each payload's hash, size and schema. This is option B, and FR-34's 30 day rule for telemetry bytes forces it.
- The chained records, the segment headers, expire only as whole anchored segments at the long period. This is option A. A segment is the run of records between two anchors.
- The AD-12 conflict starts at 30 days, when the first telemetry bytes must be removed. AD-12 now allows this internal expiry, by design and not by test (Phase 7 note, 26 November 2026).
- The long period defaults to 13 months `[GUESS]`, the NFR-18 minimum (D9).

`[DERIVED]` FR-34's 30 day rule forces payload bytes outside the chain only for telemetry batches. Keeping every other payload outside the chain too is part of D2's design choice, not a requirement of FR-34. Sources: FR-34, D2.

**Expiry condition `[ACCEPTED: PRIV]` (D12).**
- A segment expires only after both of its anchors are confirmed, at Orvex central and at the customer sink.
- The expiry record is written before the removal.
- The expiry job removes nothing else.

`[DERIVED]` Under D12, a segment whose anchor at the customer sink cannot be confirmed does not expire, so its content can stay past its default deletion point. D9 and D12 then conflict: D9 sets the deletion point, and D12 forbids expiry before both anchors are confirmed. Sources: D9, D12, NFR-16, AD-26.

**Grace period `[PROPOSED]`.** When the customer sink stays unreachable, the segment waits a grace period of 30 days `[GUESS]` after its default deletion point. It then expires with only the Orvex central anchor confirmed, and the expiry record states the unconfirmed sink anchor as an exception. This would change D12's condition, so it needs Farah's decision (PR-38).

**Details `[PROPOSED]`.**
- After a segment expires, a boundary record stays. It holds the segment's closing hash, its record count and its anchor reference.
- Chain verification starts from the oldest retained boundary record and checks forward to the current head against the anchors.
- The next anchor covers every expiry record.
- An internal expiry job inside the audit service does the removal. No API exposes it.

`[DERIVED]` The payload store is part of the audit trail but not part of the chain. Tamper evidence for payload bytes comes from their hash in the chain. After a payload expires, only its hash, size and schema remain provable. After a segment expires, only its closing hash remains provable. Sources: FR-34, NFR-16, AD-12, AD-26.

`[DERIVED]` Payload expiry needs no anchor check of its own. The payload's hash sits in the chain, and the chain head is anchored, so the anchors already cover what remains after the payload goes. Sources: FR-34, NFR-16, AD-26.

**Conflict with AD-12, resolved by design (Phase 7 note, 26 November 2026).** Farah's Phase 7 ruling amends AD-12 to allow this internal expiry by the audit service, with no update or delete API added `[ACCEPTED: ARCH]`. The resolution is a design decision, not a test result. The text below is the original record. AD-12 says the audit service offers only append and read, and that no API exists to update or delete a record `[ACCEPTED: ARCH]`. Removing telemetry bytes at 30 days, later payload bytes and later segments each removes stored data. AD-12, and possibly NFR-16, would need to allow this internal expiry. This review does not resolve the conflict and does not edit `architecture.md`. The AD-12 amendment stays open for the Phase 7 consistency pass (§13.2).

**PT-19 tension `[DERIVED]`.** PT-19 expects any update or delete through Nightshift's credentials to fail. The expiry job runs inside the audit service, a Nightshift component. PT-19 would need to separate refused deletes through any API from the internal expiry. Sources: NFR-16, PT-19, AD-12. Phase 7 note, 26 November 2026: AD-12 now allows internal expiry (Phase 7, batch 3). PRD NFR-16 and PT-19 carry the matching sentences (PRD revision 8 follow-on).

### 4.3 Offboarding, erasure, legal regime and residency

This section is not legal advice and claims no compliance with any law or standard.

| Item | Status |
|---|---|
| What happens to every store in §4.1 when a customer leaves Quornex | `[OPEN]` |
| How a request to erase a person's data is handled, given segment expiry and hashes in anchors | `[OPEN]` |
| Which legal regime applies to each store and to the hosted vendor | `[OPEN]` |
| Where Orvex central stores data, and data residency for customers who need it | `[OPEN]`. Central hosting is itself `[OPEN]` (`architecture.md` §15) |

These are open item PR-26.

## 5. Minimisation

### 5.1 What detection and diagnosis need

| Need | Data | Requirement |
|---|---|---|
| Detection and prediction | Numeric metrics over the fit window | FR-1, FR-2, FR-4 |
| Diagnosis of messy text | Recent platform-service log lines | FR-5, FR-35 |
| Approval | Action, target, evidence, risk, rollback plan, expiry | FR-22 |
| Fleet learning | Structured incident fields | FR-39 |

No requirement needs searchable long-term log history, so no general log store is deployed in v1 `[PROPOSED]` (`technology-decisions.md` §3.3).

### 5.2 What is excluded, aggregated or reduced

| Data | Treatment | Status |
|---|---|---|
| Read content | Not copied. One record per source and signal type per interval (NFR-15) | `[ASSUMPTION]` (OQ-14) |
| Telemetry fields outside the schema | Dropped, not redacted (FR-71) | `[ACCEPTED]` |
| Log text in fleet descriptions | Never sent, even redacted (FR-39) | `[ASSUMPTION]` |
| Literal tenant values in fleet rules | Rejected by the pipeline (FR-73) | `[ACCEPTED]` |
| Raw customer logs to a hosted model | Never sent (OOS-11, FR-32) | `[ACCEPTED]` |
| Logs of services not on the hosted allowlist | Never sent in a hosted request. Only services that the tested release declares free of customer content are on it (D10) | `[ACCEPTED: PRIV]` |
| Quornex-managed database and queue logs in hosted requests | The first excluded class under D10, never sent until a later decision (D7) | `[ACCEPTED: PRIV]` |
| Model text in outgoing messages | Never sent. In-cluster view only, marked untrusted (FR-67, FR-80) | `[ACCEPTED]` |
| Customer data for training | Not used (OOS-10) | `[ACCEPTED]` |
| Customer-chosen label values in Nightshift Prometheus | Dropped by relabelling at scrape, except where a detection rule needs them | `[PROPOSED]` (P1) |
| Fluent Bit mount | Confined to platform-service log paths where the platform log layout allows it | `[PROPOSED]` (P1, AD-24) |

### 5.3 Names that leave the cluster (PR-30)

Names leave the cluster only where an approver needs them, and what remains is a privacy residual risk (RP-4).

| Recipient | Names it receives | Why | Status |
|---|---|---|---|
| Approval service | Target and, for evictions, affected pods by namespace, name and UID. Names removed after 30 days `[GUESS]` (§4.1) | It builds the decision snapshot (AD-3) | Flow `[ACCEPTED]`. Removal `[ACCEPTED: PRIV]` (D1) |
| Customer approver, in the approval client | The full request, including target and affected pods (FR-22) | They are judging the effect on their own production | `[ACCEPTED: PRIV]` (D5) |
| Orvex approver on a *cross-boundary* action | Target node or platform service. Affected customer pods as a count | They judge the Orvex half, not the customer workloads | `[ACCEPTED: PRIV]` (D4) |
| Orvex operators informed of a *customer*-class action (FR-59) | None. Action ID, severity, Nightshift-generated IDs and a link | They cannot approve | `[ACCEPTED: PRIV]` (D5) |
| Notification channels | None. Action ID, severity, request ID and a link to the approval client or the in-cluster trail | Channels may be third parties. FR-80 lists an upper bound, so leaving the target out is consistent with it | `[ACCEPTED: PRIV]` (D5) |

**The approval client `[PROPOSED]` (P8).** The approval client reads the full request from the approval service at Orvex central. D4 is therefore a display rule. Orvex central still holds the names until they are removed (§4.1). How the client works, and how the FR-80 link back to the in-cluster trail is opened, is open item PR-33.

**Tension with ADR-IR1 A8 `[DERIVED]`.** The Orvex approver signs the snapshot hash, and the snapshot holds the affected pods by name. Under D4 the Orvex approver sees only a count, so they sign over names they do not see. ADR-IR1 A8 assumes the approver's client shows what the signed snapshot says, and A8 is open. This tension is recorded here and carried to `docs/security/threat-model.md`, which owns A8. Sources: ADR-IR1 §4.2 and §8 A8, AD-3, `architecture.md` §15.

`[DERIVED]` Even with these limits, the approval service at Orvex central holds customer pod names for every eviction request until they are removed after 30 days `[GUESS]`. FR-71's rule against customer-chosen names covers telemetry only. Sources: FR-71, FR-80, AD-3, ADR-IR1 §4.2.

## 6. Hosted mode

Hosted mode stays disabled `[ACCEPTED]`. It needs both of these: FR-72's redaction gate passed per category, and the customer's opt-in with the result shown (FR-36, FR-72). D14 adds further conditions (§6.5.5). OQ-4 and OQ-10 are hosted-mode-only blockers.

**Decision `[ACCEPTED: PRIV]` (D13).** Farah read §6 and accepted it as the hosted request design. D13 covers the common header, HR-1 and HR-2 with their field lists and treatments, the summary exclusion and the output schema in §6.1, and the order of processing in §6.2. Accepted means decided as design, not implemented or tested. D13 enables nothing. Hosted mode stays disabled until the conditions above are met. The items in §6 that have their own open item keep their own status: node incidents as HR-2 (PR-39), the allowlist verification (PR-37), the excerpt line cap (PR-27), the vendor and its path (PR-7, PR-32) and the rule after a leak (§6.4). The extension of AD-25 stays an amendment for the Phase 7 consistency pass.

**D14 adds to D13.** D14 adds value and structure validation, aliases for every customer-controlled identifier and the vendor envelope (§6.5). It does not change the D13 text above.

Every hosted request is an L3 request `[ACCEPTED: PRIV]` (D3). PRD §3 defines L2 as a small model and L3 as a larger local or hosted model. `technology-decisions.md` §3.5 places L2 on the in-cluster model server. No hosted L2 exists in this review. In hosted mode, L2 therefore stays on the in-cluster model server and its GPU, and only L3 requests leave the cluster (CM-D1 `[RULING]`, `docs/economics/cost-model.md` §2.1).

**Hosted log allowlist `[ACCEPTED: PRIV]` (D10).** Only logs of services that the tested release declares free of customer content may feed a hosted request. Quornex-managed databases and queues are the first excluded class (D7). In hosted mode, no hosted request is built for incidents on managed databases, queues and any service not on the allowlist. Whether local L2 serves them stays CM-Q9 `[OPEN]`. Until Phase 7 this sentence said that they get L1 diagnosis only (Farah's Phase 7 ruling, 26 November 2026). Which services are on the allowlist is open item PR-36.

**Node incidents `[PROPOSED]`.** Many incidents belong to a node and not to a service, for example a full disk, a hung network card or memory pressure. D10 concerns log content. A hosted request for such an incident may therefore be built as HR-2 with no excerpt, carrying only signal names, numeric values and L1 candidates. This is not decided (PR-39).

**Allowlist verification `[PROPOSED]`.** The canary seeding test of FR-31 covers every allowlisted service. A service whose logs show a seeded value is removed from the hosted allowlist. This checks the tested release's declaration instead of trusting it (PR-37).

`[DERIVED]` D10 limits hosted diagnosis help to allowlisted services. Hosted customers therefore get weaker diagnosis than local customers on databases and queues, because the local model may read those logs and the hosted model may not. Phase 7 note, 26 November 2026: this holds only if local L2 does not serve them, which is CM-Q9 and open (R-D10). The cost model's comparison of local and hosted mode (FR-46) and its break-even point (FR-76) are affected, because the two modes no longer give the same diagnosis. Sources: D10, FR-46, FR-76, UA-5.

### 6.1 Request types and field lists `[ACCEPTED: PRIV]` (D13)

FR-33 says each request type has its own minimal field list and that this review approves each list. Farah accepted these lists (D13). Every field is selected by L1 (FR-35), and the request is capped at 4,000 `[GUESS]` tokens (FR-82). A request is built only for an incident on a service on the hosted allowlist (D10).

**Common header**, on every request type.

| Field | Content | Why |
|---|---|---|
| `schema` | Request schema identifier and version | Validation |
| `request_type` | `HR-1` or `HR-2` | Selects the field list |
| `request_id` | Nightshift-generated random ID | Matches the response to the FR-34 record |

The cluster ID, customer, tenant and Orvex region are never sent. The vendor does not need them.

**HR-1. Log understanding (L3).** Used when L1 cannot classify a platform-service log pattern.

| Field | Content | Treatment |
|---|---|---|
| `service` | Orvex platform-service type from the tested release, on the hosted allowlist only (D10) | Release-defined name, never a customer-chosen instance name |
| `signal_type` | The signal that opened the incident | From L1 |
| `excerpt` | Log content L1 selected, from allowlisted services only | Aliases (§6.2), templates, then the redactor (FR-32), then the token cap |
| `candidate_labels` | Cause labels L1 offers | From L1. The model chooses among them |

**HR-2. Diagnosis and action choice (L3).** Used when L1 has candidate actions but cannot rank them.

| Field | Content | Treatment |
|---|---|---|
| `platform` | `omk` or `eks` | None needed |
| `signals` | Signal names, numeric values and trend values | Numbers and release-defined names only |
| `preconditions` | Each precondition ID and its result | From L1 |
| `candidates` | Action IDs and target aliases from the L1 candidate set (FR-67) | Aliases (§6.2) |
| `excerpt` | Optional. Log content L1 selected, from allowlisted services only | As HR-1 |

**Not a hosted request type.** Summary drafting. FR-28 already gives a template summary without a model, so a hosted model is not needed for FR-27 `[ACCEPTED: PRIV]` (D13).

**Output `[ACCEPTED: PRIV]` (D13).** A JSON object in a strict schema, validated again by the controller (FR-35, FR-67). HR-1 returns one label from `candidate_labels`. HR-2 returns one action ID and one target alias from `candidates`, with per-action parameters. D13 as first accepted said that the controller maps the alias back before validation. Farah has since decided that the gateway runs every response check and the alias mapping, and hands the controller only a validated result `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment, Farah decision). The controller still validates that result again under FR-35 and FR-67 (§6.5.2). AD-25's accepted schema holds an action ID, a target and per-action parameters. HR-1's label output and HR-2's alias output both extend AD-25, and that extension is carried to the Phase 7 consistency pass (§13.2).

### 6.2 Order of processing in the gateway `[ACCEPTED: PRIV]` (D13)

**D14 changes this order.** Step 1 rejects instead of dropping. Step 3 covers more identifier kinds. New steps validate every value and the vendor envelope. The list below is D13 as accepted. The order with D14 is §6.5.4.

1. Drop every field outside the request type's list (FR-33).
2. Drop any content from a service not on the hosted allowlist, with Quornex-managed databases and queues as the first excluded class (D10, D7).
3. Replace node names, pod names, namespaces, hostnames and IPs known from structured context with aliases. Aliases are random per request (P2). The alias map stays in the cluster and is written to the audit trail with the request, so the customer can read what each alias meant.
4. Reduce excerpts to Drain templates (OD-07) instead of raw lines, and cap the number of excerpt lines (P3). The cap is `[OPEN]`. Drain templates can keep constants such as table names, so templating does not replace redaction (P6).
5. Run the redactor over the remaining free text, after templating (FR-32, P6). The categories are FR-72's seven. Candidates are Presidio and gitleaks rule sets (`technology-decisions.md` §3.6).
6. Apply the token cap (FR-82).
7. Run the canary-string detector on the outgoing bytes (FR-72).
8. Write the record. If no canary string was found, record the exact bytes (FR-34). If one was found, the send is blocked, the record keeps the request ID, size and hash and marks the request as blocked, and the FR-72 leak response starts.
9. Send, only if the request was not blocked.

`[DERIVED]` A blocked request never leaves the cluster, so FR-34's exact-bytes rule for outgoing payloads does not apply to it. Keeping only its ID, size and hash also avoids storing the leaked content again. Sources: FR-34, FR-72.

`[DERIVED]` Canary strings find only strings that were planted on purpose. A real private value that is not a canary passes the detector unnoticed. Sources: FR-31, FR-72.

Whether any redactor reaches FR-72's 99% lower confidence bound per category `[GUESS]` is unmeasured. That is OQ-4 `[OPEN]`.

**Gaps in the redaction categories `[DERIVED]`.** FR-72's seven categories are personal names, emails, phone numbers, internal hostnames and IPs, access tokens and keys, secrets in stack traces, and free-text personal data. They do not cover customer business content such as SQL text, table names, topic names and customer domains. A log line can carry such content without matching any category. This is residual risk RP-11. Sources: FR-72, FR-5, UA-5.

**Leak arithmetic `[DERIVED]`.** At 99% recall per category, a request holding 30 private items leaks at least one of them about 26% of the time `[GUESS]` (1 minus 0.99 to the power 30, assuming independent misses). Redaction alone therefore leaves a real chance of a leak per request. Field minimisation, the D10 allowlist and templates (P3) cut the number of private items in a request, and matter more than redaction recall. Sources: FR-72, FR-33.

### 6.3 Vendor

No vendor is selected (OQ-21, OD-09) `[OPEN]`. The selection criteria in `technology-decisions.md` §3.6 are `[PROPOSED]`: contractual no-training and retention terms, an acceptable processing region and sub-processors (OQ-10), structured output, a fixed endpoint reachable only from the gateway, and the audit evidence customers require. This review adds one criterion `[PROPOSED]`: the vendor deletes request data on request and on a fixed schedule, and can show that it did.

**Hosted vendor path (P5).** The initial hosted design uses option A only. The relay (option B) is out of scope until it has its own validated and audited transmission boundary, with the check and the acknowledged record of §6.5.3 at the relay itself `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment). The credential, per cluster or shared, and its custody stay open (PR-32). The table keeps both options as the record of what was compared.

| Option | What the vendor can infer | Credential | Trade |
|---|---|---|---|
| A. Direct call from each cluster's gateway | The source IP can tie requests to one cluster and so to one customer (RP-16) | Per cluster or shared `[OPEN]`. Held in each cluster | Matches `technology-decisions.md` §3.6 criterion 4 and its network isolation text. A shared credential would sit in every cluster |
| B. Relay at Orvex central | Requests arrive from Orvex addresses, so the source IP alone no longer ties them to a cluster | One credential held at Orvex central | Orvex becomes a recipient of every redacted payload. Adds a central hop and a central store to §4.1 |

Custody of the vendor credential is owned by `docs/security/threat-model.md`.

### 6.4 When the hosted model is unavailable or leaks

| Event | Behaviour | Source |
|---|---|---|
| Timeout at 30 s `[GUESS]`, error or budget exhaustion | L1 handles the incident. The fallback is audited | FR-77, AD-25 `[ACCEPTED]` |
| Privacy gateway down | Hosted L3 is unavailable and no hosted request is sent. Nothing bypasses the gateway. L1 and local L2 on the in-cluster model server keep running. FR-77's L3 fallback applies: template summary (FR-28), and escalation of an incident L1 cannot diagnose. D10 is unchanged, and which incidents local L2 serves is CM-Q9 `[OPEN]` | FR-77, `intelligence.md` §6, CM-D1, Farah's gateway-outage decision, 25 November 2026 `[ACCEPTED]` |
| Leak detected by the canary detector or a customer report | Within 5 min `[GUESS]` the cluster falls back to local or L1-only mode, an incident opens, and the customer is notified with the affected payload IDs | FR-72 `[ACCEPTED]` |
| After a leak | Hosted mode stays off for that cluster until a person reviews the leak and turns it back on | `[PROPOSED]` |
| Request fails validation (§6.5) | The whole request is rejected and nothing is sent. The incident gets L1 diagnosis only, and an incident L1 cannot diagnose is escalated (FR-77, see §13.2). The record keeps the field path and the rule, never the value or its hash. The same request is not retried | D14 `[ACCEPTED: PRIV]` |
| Audit record not durably written and acknowledged | The request is rejected and not sent. L1 fallback as above | D14, Phase 5.1 amendment `[ACCEPTED: PRIV]` |
| Transmission fails or its outcome is uncertain | The request is not resent, automatically or silently. L1 fallback as above. Any later attempt is a new request (§6.5.3) | D14, Phase 5.1 amendment `[ACCEPTED: PRIV]` |

### 6.5 Value validation, aliases and the vendor envelope `[ACCEPTED: PRIV]` (D14)

**Decision `[ACCEPTED: PRIV]` (D14).** Farah accepted three additions to D13:
- strict validation of the value and structure of every hosted request field, before serialisation
- aliases for every customer-controlled identifier, so that HR-2 can serve A-5 and other PVC actions without exposing names
- the full outbound vendor request as part of the privacy boundary

D14 adds to D13 and does not rewrite it. Accepted means decided as design. Nothing here is built or tested. The schemas, value lists and envelope do not exist yet (PR-40). Hosted mode stays disabled.

**Phase 5.1 review.** Farah's review of D14 added four requirements:
- the check at the transmission boundary (§6.5.3)
- the alias mapping and returned-token rules (§6.5.2)
- excerpt sanitisation with an L1 fallback (§6.5.6)
- FR-32 aligned with D14 in the PRD

**Phase 5.1 correction round.** After an AI adversarial review of Phase 5.1, Farah authorised a bounded set of further rules:
- the final validation after every body change, and a token cap that rejects (§6.5.1)
- a strict response schema, binding to the gateway's own transaction, and exact token matching (§6.5.2)
- the source-based alias rule (§6.5.2)
- option A for the transmission boundary, with no vendor SDK and no relay (§6.5.3)
- no automatic retry, and a record acknowledged before the send (§6.5.3)
- enforced egress as an enabling condition (§6.5.5)
- rejection of the whole request when the excerpt cannot be sanitised, HR-2 included (§6.5.6)

**Later Farah decisions.** Farah then decided these further rules:
- the sending procedure and the outcome record (§6.5.3)
- response checks and alias mapping in the gateway, with stricter response parsing (§6.1, §6.5.1, §6.5.2)
- the record kept after a canary block (§6.5.4)

**Labels in §6.5.** These rules, and the four added by Farah's review of D14, are marked *D14, Phase 5.1 amendment*. They were set after D14 was first accepted, and the label keeps that order visible. Mechanism details stay `[PROPOSED]` where marked. None of it is built or tested.

#### 6.5.1 Validation rules

- **Signed schemas and value lists.**
  - One schema per request type and version, and every value list, ship in the signed tested release.
  - The gateway loads them from the release, so a compromised controller cannot widen them.
  - If they cannot be loaded or verified, the gateway refuses every hosted request.
- **Schema version.** `schema` must be a version listed in the release. Any other value rejects the request.
- **Unknown fields.** Any top-level field outside the request type's list, or any nested key outside the schema, rejects the whole request. Unknown fields are not dropped.
- **Arrays.** Each array has a maximum length in the schema. A longer array rejects the request.
- **Fail closed.** Any failure rejects the whole request. Nothing is forwarded, cleaned and resent, or sent in part.
- **Record of a rejection.**
  - The record keeps the request ID, the request type, the field path, the rule broken, and the value's type and length.
  - It never keeps the value or a hash of it.
  - If the request ID itself is malformed, the gateway records its own record ID instead.
- **After a rejection.**
  - The incident gets L1 diagnosis only, and the fallback is audited. An incident L1 cannot diagnose is escalated, as FR-77 does when L3 is unavailable. FR-77 names a gateway rejection since PRD revision 8. Until Phase 7 this sentence said it did not (Phase 7 note, 28 November 2026).
  - The same request is not retried.
  - A later request is built from fresh L1 output and passes every step again.
- **Free text.**
  - `excerpt` is the only free-text field.
  - The redactor (§6.2 step 5) runs on it alone, after templating.
  - Redaction never replaces the validation of a typed field.
- **Final validation `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).**
  - After aliasing, templating, redaction, the residual check and every other change to the body, the whole request is validated again against its schema and value lists, the `excerpt` rule included.
  - This happens before the envelope is built, before the record is written and before the send (§6.5.4).
  - Any failure rejects the whole request, as above.
- **Token cap `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).** A request over the FR-82 cap is rejected whole. It is never truncated, and a shortened request is never sent.

**Response schema `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).** The model's output is checked against a strict response schema per request type, before any token is mapped back (§6.5.2).

| Request type | Output field | Allowed values |
|---|---|---|
| Both | `request_id` | Not used to choose a request. The response is bound to the gateway's own transaction (§6.5.2). A value that differs from the transaction's ID rejects the output |
| HR-1 | `label` | One member of the `candidate_labels` sent in the same request |
| HR-2 | `action_id` | The action ID of one candidate pair sent in the same request |
| HR-2 | `target` | The alias token of that same candidate pair, matched exactly |
| HR-2 | `parameters` | Only the keys the signed allowlist defines for that action. Each value has the type and range, or is a member of the value list, that the allowlist gives for that key. A string value is either a value from that key's list or a token whose kind fits the key. A parameter may name only a token that was sent as a candidate for the same action in the same request. A key with no definition in the allowlist cannot be returned |

- Any other key, at any level, rejects the output.
- **Response parsing `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment, Farah decision).**
  - The gateway runs every response check and the alias mapping. It hands the controller only a validated result (§6.1).
  - Every string in the response must match an allowed value or an issued token byte for byte.
  - A duplicate JSON key, invalid UTF-8 or trailing data after the JSON object rejects the output.
  - The gateway must use one parser for validation and for mapping. The values it maps are the values it validated.
- A value that is invalid or out of range, a raw customer identifier, or a token not issued in the same request rejects the output.
- After a rejection, the incident gets L1 diagnosis only, and the rejection is audited.
- The per-action parameter definitions do not exist yet. They are part of PR-40. Until they exist, no HR-2 parameter can pass, and no HR-2 output with parameters can be used.

| Field | Allowed values |
|---|---|
| `schema` | A schema version listed in the release |
| `request_type` | `HR-1` or `HR-2`, matching the schema |
| `request_id` | The format of Nightshift-generated random IDs, defined in the release |
| `platform` | `omk` or `eks` |
| `service` | A name from the release's service list that is on the hosted allowlist (D10), and the service the excerpt came from |
| `signal_type` | A signal type from the release or the signed rule bundle |
| `signals` entries | `name` from the release or signed-bundle signal list. `value` and `trend` are finite numbers within the schema's range for that signal. Optional `subject` is an alias token (§6.5.2). No other key |
| `preconditions` entries | `id` from the allowlist's precondition IDs. `result` is `pass`, `fail` or `unknown`. No text |
| `candidate_labels` | Members of a cause-label list in the release. That list does not exist yet (PR-40) |
| `candidates` entries | `action_id` from the allowlist. `target` is an alias token. No other key |
| `excerpt` | An array of template strings within the line cap (PR-27). Redacted in step 5 |

#### 6.5.2 Aliases for customer-controlled identifiers

- **Scope.** The scope covers:
  - the names D13 already aliases: node, pod, namespace, hostname and IP
  - PVC names
  - workload names (Deployment, StatefulSet, DaemonSet and Job)
  - container names
  - mount paths
  - device names and serials
  - customer-chosen label keys and label values
  - any other customer-controlled identifier
- **Default rule `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).**
  - Aliasing is decided by where a value comes from and by the field it goes into, not by what the string looks like.
  - Any value read from a customer object (a name, a namespace, a label, a mount path, a device) is aliased, even when it equals a release value. A namespace named `default`, a PVC named `eks` or a label value `pass` is still aliased.
  - A release value stays as text only in a field whose signed schema lists it, and only when it comes from the release or the signed rule bundle, not from a customer object.
  - Each field is checked against its own list only. A value allowed in one field does not pass in another.
  - An identifier that L1 cannot classify is aliased as kind `obj`.
  - Step 3a and the final validation reject any value that breaks these rules. A raw customer string that equals a value allowed in that field cannot be told apart by its text alone. The rule therefore depends on the gateway knowing each value's source. How the source travels with the value is part of PR-40 `[OPEN]`.
- **Labels.**
  - A label key or value is never sent as text.
  - Where a signal needs one to name its subject, the subject is sent as an alias token in `subject`.
  - Labels are not otherwise sent.
- **Token format.**
  - A token is `<kind>_<random>`. The kind comes from a release list: `node`, `pod`, `ns`, `host`, `ip`, `pvc`, `wl`, `ctr`, `mnt`, `dev`, `lk`, `lv` and `obj`.
  - The random part is generated per request (P2).
  - One identifier gets one token within a request, and different tokens in different requests.
- **Whole values.** A mount path or a label value is aliased as one token. No path component, prefix or suffix of the original is kept.
- **Excerpt.**
  - The same identifiers, where known from structured context, are replaced by their tokens in the excerpt before templating.
  - Longer names are replaced first, so that a name inside a longer name is not partly exposed.
- **Alias map.**
  - **Consistent within a request.** One identifier gets one token in every field and in the excerpt of the same request.
  - **No collisions.** Two different identifiers never share a token in a request. Each new token is checked against every token already issued in the request and against the request's own text, including the excerpt before replacement. A clash means a new random part is drawn. The random part comes from a cryptographic random source and is at least 64 bits `[GUESS]` `[PROPOSED]`. PR-40 must define the token format so that no value in a release value list has token form. The lists do not exist yet, so this is a requirement, not a checked fact.
  - **Different across requests.** Each request draws new tokens (P2), so the same PVC gets a different token in the next request. This removes linkage through aliases only. The source IP and the credential can still link requests (RP-16).
  - **Kept in the cluster.** The map stays in the cluster and is written to the in-cluster audit trail with the request payload (§4.1). It is never sent to the vendor or to Orvex central, and it is not written to component logs (PR-24).
  - **Bound to its transaction `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).** A response is bound to the gateway's own active transaction for the request: the response read on the connection the gateway opened for that send. The map of that transaction is the only map used for it. A `request_id` inside the response content never selects a map. A response whose content names another request, a response that arrives after the transaction has ended, and a response after the 30 s `[GUESS]` timeout (§6.4) are rejected.
- **Returned tokens.** Before the gateway maps any token back, it checks the model's output against the response schema (§6.5.1) and the transaction's map:
  - every token in the output was issued in the same request
  - **Exact match `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).** A token matches only when its bytes equal an issued token exactly. A token in another letter case, with added spaces or characters, or in another encoding is not a match and rejects the output
  - for HR-2, the returned action ID and target token are exactly one of the candidate pairs sent, and the token's kind fits the action
  - for HR-2, every parameter passes the response schema (§6.5.1). A token in a parameter must have been sent as a candidate for the same action
  - for HR-1, the returned label is one of the `candidate_labels` sent
  - a token from another request, an unknown token or a raw name rejects the output
  - **Later responses `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).** The first response on the transaction that passes every check is final. Any later response for the same request is rejected and audited, and does not change or cancel the first. If the first response is rejected, the request is finished. Nothing later replaces it
  - after a rejection, the incident gets L1 diagnosis only, and the rejection is audited. FR-77 names this case since PRD revision 8. Until Phase 7 this item said it did not (Phase 7 note, 28 November 2026)
  - only after these checks does the gateway map the token back. It hands the controller only the validated result, and the controller still runs the checks of FR-35 and FR-67 on it (§6.1 *Output*)
- **A-5 example.**
  - The request carries the candidate `{"action_id": "A-5", "target": "pvc_k3f9q2"}` and the signal `{"name": "pvc_used_ratio", "value": 0.97, "subject": "pvc_k3f9q2"}`.
  - The model returns A-5 and `pvc_k3f9q2`.
  - The gateway confirms that A-5 and `pvc_k3f9q2` form a pair it sent in that request, then maps the token back to the PVC. The controller validates that result again under FR-35 and FR-67.

`[DERIVED]` A token still reveals the kind of each identifier and how many identifiers of each kind a request holds. Sources: D14, P2.

#### 6.5.3 The vendor envelope

The outbound vendor request is everything the vendor receives:
- the endpoint
- the headers
- the body envelope with the serialised request
- anything a client library adds

| Part | Rule |
|---|---|
| Endpoint | Fixed in the release. Network policy is designed to limit the gateway to it, where enforced (OD-16 open) |
| Model ID, system instructions, generation settings and response format | Constants fixed in the release. No value is filled in per request |
| Body | The release envelope, with the validated request as its only variable part, in a canonical serialisation |
| Headers | Only header names listed in the release. Their values are release constants, except the content length, the Nightshift `request_id` and the credential |
| Credential | The vendor credential, whose custody is open (PR-32). It identifies the vendor account (RP-16). It is recorded by key reference, never by value |
| User agent | A release constant with no cluster, customer or region |
| Client library | A minimal HTTP client, not a vendor SDK (option A below). It has no telemetry, no automatic retry, no stored conversations, no file upload and no tool use. These properties are not trusted on their own. The check at the transmission boundary decides what is sent |
| Vendor-side fields | No user, metadata or tagging field is sent |

- **Transmission boundary `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).** A check made before a client library processes the request cannot see what the library adds afterwards. D14 therefore requires:
  - the check runs on the final request handed to the TLS connection, after every library step. It covers the method, the path, every header and the body
  - anything outside the release envelope schema rejects the request (§6.5.1). That includes headers, metadata and body fields a library adds
  - the record (FR-34) holds those same bytes, with the credential as a key reference
  - each recorded request is sent once. A library retry is not allowed, because it would send bytes with no record of their own
  - the gateway code must connect only to the vendor endpoint (PR-41). Egress policy blocks library telemetry to other hosts, but only where that policy is enforced (OD-16). Enforced egress is therefore an enabling condition (§6.5.5). NetworkPolicy alone cannot limit the gateway to one host. The gateway has other destinations (§3.2)
- **Record before the send `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).** A vendor request may be sent only after its record is durably written and the audit service has acknowledged it. A failed, unavailable or unacknowledged write rejects the request. Nothing is sent, and the incident gets L1 diagnosis only (§6.4). Hosted requests are not among the safety flows of D11, so their records are never buffered. During an audit outage a hosted request is rejected, not held until the audit service returns. That is stricter than the "every other flow waits" of PV-11.
- **How it is built `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).**
  - Option A is selected. The gateway uses no vendor SDK. A minimal HTTP client builds the request from the signed release template. The gateway sets every header and body byte. The HTTP framing and TLS layers below them are outside the envelope, like the connection metadata below.
  - Option B, a vendor SDK with the gateway's own transport, is excluded from the initial hosted design.
  - A relay at Orvex central is excluded too (§6.3).
  - No other route to the vendor is allowed. Every byte for the vendor leaves through the gateway's validation, record and check.
  - This no other route rule has no enforcing mechanism yet (RP-12, PR-41).
  - The selection does not close PR-41. Its specification and PV-14 do not exist yet.
- **Sending procedure `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).** These rules are required. Their specification is part of PR-41.
  - The gateway must serialise the final request bytes once.
  - The gateway must run the canary check on those exact bytes, record them and wait for the acknowledgement of that record.
  - The gateway must then write those same bytes to the socket unchanged.
  - Each request must use its own connection. The gateway must not reuse or multiplex a connection. It must close the connection after the response or the timeout.
  - The gateway must not follow redirects. A 3xx answer is a failed send. It must be audited and never resent.
  - The HTTP version and the framing must be fixed in the release.
  - The gateway code must connect only to the vendor endpoint. Kubernetes `NetworkPolicy` cannot do this. It has no host names, and the gateway has other destinations (§3.2).
  - **Outcome record.** The gateway must write an outcome record linked to each request record. The outcome is one of sent, failed, uncertain or response rejected. A request record with no outcome record counts as uncertain.
- **No unrecorded requests through egress.** Egress policy lets only the gateway reach the vendor endpoint (OD-16), and the gateway reaches it only through the checked client. A gateway process that opens any other connection to the vendor host breaks this design. PV-14 tests for such connections.
- **Vendor-side storage.** Stored conversations and vendor retention also depend on the vendor account and contract. Where the vendor API has a flag that turns storage off, the release envelope sets it. Nightshift cannot verify what the vendor stores. That stays a selection criterion (§6.3, PR-7).
- **Limit `[DERIVED]`.** In production, the record of what was sent is the gateway's own. A compromised gateway can send other bytes (RP-12). Only PV-14 compares the record with what the receiving end actually got, and only in a test. Sources: FR-34, AD-22, RP-12.
- **Record.**
  - FR-34's exact bytes cover the whole body, including its fixed parts.
  - The record also keeps the header names and values, with the credential as a key reference.
- **Token cap.** FR-82's cap counts the whole body, including the fixed instructions. A body over the cap is rejected, never truncated (§6.5.1).
- **Sends `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).**
  - Each send is one recorded send. The initial hosted design has no automatic retry, in the client or in the gateway.
  - A failed send, or one whose outcome is uncertain, is not resent, silently or otherwise. The incident gets L1 diagnosis only (§6.4).
  - Any future retry is a new request. It gets a new `request_id` and new aliases, passes every step of §6.5.4 again, and has its own acknowledged record. No retry design exists.
- **Connection metadata.** The source IP and the TLS server name are outside the envelope. Source IP linkage stays RP-16, with PR-32.

#### 6.5.4 Order of processing with D14

1. Check the request against its schema and version. Any unknown field at any level rejects the request. This replaces D13's step 1, which drops unknown fields.
2. Drop content from services not on the hosted allowlist (D13 step 2, unchanged).
3. Replace every identifier kind in §6.5.2 with its token. This is D13 step 3, extended by D14.
4. **Step 3a.** Validate every value against §6.5.1, after aliasing. A value that breaks the source-based alias rule of §6.5.2 fails. A customer string that equals a value allowed in that field is caught only if its source is known (§6.5.2, PR-40).
5. Templates and the line cap for `excerpt` (D13 step 4, unchanged).
6. The redactor over `excerpt` only (D13 step 5, now defined by D14).
6a. The residual check on `excerpt` (§6.5.6). If sanitisation is not established, the whole request is rejected.
7. The token cap over the whole body (D13 step 6, scope defined by D14). A request over the cap is rejected, never truncated.
7a. **Final validation** (D14, Phase 5.1 amendment). The whole request is validated again against its schema and value lists, after every change in steps 3 to 7 (§6.5.1).
8. Build the final outbound request from the release envelope with the option A client, and check it at the transmission boundary (§6.5.3). The bytes checked are the bytes recorded and sent.
9. The canary detector on the outgoing bytes (D13 step 7).
10. Write the record (D13 step 8, with the rejection record of §6.5.1). Wait for the audit service's acknowledgement that the record is durably written. No acknowledgement rejects the request (D14, Phase 5.1 amendment).
11. Send once, only if no step rejected or blocked the request and step 10 was acknowledged (D13 step 9). No automatic retry (§6.5.3).

A rejection at any step writes the rejection record of §6.5.1, and the incident gets L1 diagnosis only (§6.4). A canary block at step 9 keeps its D13 step 8 record, with the request ID, size and hash, and starts the FR-72 leak response `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).

#### 6.5.5 Conditions for enabling hosted mode added by D14

Hosted mode may be enabled only when all of the conditions in §6 are met, and also all of these:
- the request schemas, value lists, alias kinds and the vendor envelope schema exist in the signed tested release (PR-40)
- the option A client for the transmission boundary is specified (PR-41). Option A is selected, and its specification does not exist yet
- the response schema, including the per-action parameter definitions, exists in the signed tested release (PR-40)
- egress policy is enforced on the cluster and verified, so that only the gateway reaches the vendor endpoint (OD-16, PR-14) `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment)
- PV-13 (field validation), PV-14 (vendor envelope at the transmission boundary), PV-15 (alias coverage), PV-16 (excerpt sanitisation) and PV-17 (returned tokens) pass
- the privacy tests PV-1, PV-9, PV-10 and PV-12 and the PRD tests PT-17 and PT-18 pass

None of these tests has run. Meeting these conditions does not by itself select a vendor (PR-7), close the allowlist (PR-36, PR-37), set the excerpt line cap (PR-27), measure redactor recall (OQ-4) or settle the audit evidence customers require (OQ-10). Those stay open, and hosted mode stays disabled.

`[DERIVED]` D14 is designed to stop accidental leaks of customer strings through structured fields, once PV-13, PV-15 and PV-17 pass. It is not built or tested. A compromised controller or gateway can still hide data in numeric values, in choices among listed values or in the excerpt. A compromised gateway can also skip validation and record something false. This is residual risk RP-17. Sources: D14, FR-35, AD-22, RP-12.

#### 6.5.6 Excerpt sanitisation

Structured fields passing validation says nothing about the excerpt. The excerpt is free text from logs, and it can carry customer content that no step recognises.

**Where the names to replace come from `[PROPOSED]`.** The controller builds a known-name set for each request from structured context it already holds:
- the Kubernetes objects in its informer cache (FR-4): nodes, pods, namespaces, PVCs, workloads and containers, with their labels
- the incident's target and affected objects
- mount paths and device names reported by the node agent (FR-1, FR-2)
- hostnames and IPs from the cluster's own objects

The set is built from the current cache. If the cache is not synced, the set cannot be built.

**Order `[ACCEPTED: PRIV]` (D13, D14).**
1. Only content from allowlisted services is used (D10).
2. Names in the known-name set are replaced by their tokens, longer names first.
3. Templates are applied (P3).
4. The redactor runs for FR-72's categories. It leaves alias tokens alone.
5. The residual check below runs.
6. The token cap is applied. An excerpt that takes the request over the cap rejects the request, and it is never cut down to fit (§6.5.1).

**Residual check `[PROPOSED]`.** After redaction, the gateway searches the excerpt for every name in the known-name set, in any letter case, and for canary strings. Any hit means that sanitisation is not established.

**Names the design does not recognise.**
- A name outside the known-name set is not replaced. Examples are an external hostname, a database or table name, a user ID and a customer domain.
- Templates may mask such a name if it varies between lines.
- The redactor catches it only if it falls in one of FR-72's seven categories.
- Otherwise it reaches the vendor. This is RP-11, and it stays open.
- Nothing in this design makes the excerpt safe by construction. Redactor recall is unmeasured (OQ-4).

**Limits of the known-name set and the residual check `[DERIVED]`.** Neither is complete, and this design does not claim that they are.
- **Names no longer in the cache.** The set holds only the objects in the current cache. Incidents often involve objects that are already gone: evicted or replaced pods, pods of an earlier ReplicaSet, deleted PVCs. Their names can still be in the logs. They are not in the set, so step 2 does not replace them and the residual check does not find them. Unless the redactor or a template catches them, they reach the vendor. This is a privacy limitation in the same class as RP-11 (RP-18).
- **The matching rule is not defined.** The check searches for each known name in any letter case. With short or common names, such as a namespace `a` or a pod `web`, almost every excerpt would hit. Hosted requests with an excerpt would then be rejected almost always, and those incidents would get L1 diagnosis only. This is an availability limitation (RP-18).
- **Consequence for hosted mode.** The residual check can reject too much, through false hits, and catch too little, through names that are gone. Ways to address both, such as a window of recently deleted names or a matching rule with word boundaries and a minimum length, are not designed. They are part of PR-40 `[OPEN]`.

**When sanitisation cannot be established `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment).** The whole request is rejected. That includes HR-2, where the excerpt is optional: the excerpt is not dropped so that the rest can be sent. Nothing is sent. The incident gets L1 diagnosis only, and the rejection is audited. An incident L1 cannot diagnose is escalated (FR-77, §13.2). This applies when:
- the known-name set cannot be built
- the templater or the redactor fails or times out, or is not the version that passed FR-72's gate
- the residual check finds a hit
- any other step of §6.5.4 for the excerpt does not complete

An excerpt is never cut down and resent to get past a failure.

## 7. Proving it to the customer

| What the customer can check | How | Status |
|---|---|---|
| What left the cluster | FR-34 records, and a record for every gateway flow (D8) | `[ACCEPTED]`. D8 `[ACCEPTED: PRIV]` |
| Whether anything left today, and to where | The egress line of the daily summary (FR-81) | `[ACCEPTED]`. FR-81 is a Should |
| What was read | Read records (NFR-15) | `[ASSUMPTION]` (OQ-14) |
| That records were not rewritten later | Anchors at their own sink (NFR-16) | `[ACCEPTED]`. Anchors detect rewriting only, not omission |
| How fast records appear | Within 1 min `[GUESS]` (NFR-17) | `[ACCEPTED]` |
| Who at Orvex read their trail | Orvex staff access needs a recorded reason and is itself audited (FR-70) | `[ACCEPTED]`. FR-70 is a Should |
| Where they read all this | An API is assumed (OQ-13) | `[ASSUMPTION]`. OQ-13 is v1-blocking |
| Audit evidence for hosted requests | OQ-10 | `[OPEN]`. Hosted-mode-only |

**Gateway honesty gap `[DERIVED]`.** The gateway that sends the bytes also writes the record of what it sent. A compromised gateway could send bytes and record something else or nothing. Every customer check in the table above then rests on that record. This is residual risk RP-12. Sources: FR-34, FR-71, AD-22, PRD §4 C06 trust-boundaries table, privacy gateway row.

**Outside check `[PROPOSED]` (P4).** Where the customer has its own network flow logs, Nightshift's gateway records are reconciled against them. A flow in the customer's logs with no matching gateway record raises an alert. Where no such logs exist, the gap stays.

### 7.1 How Orvex staff reach the trail (PR-11)

No inbound port is opened in customer clusters `[PROPOSED]` (AD-22). FR-70 expects Orvex staff to read a customer's trail with a recorded reason.

**Decision `[ACCEPTED: PRIV]` (D6): option A, request and export.** Orvex staff file a reason at central. The cluster fetches the request, writes it to the trail, then sends the requested records out through the gateway, where D8 records the flow. Every read is recorded in the cluster before it happens. The exact design is `[OPEN]` (PR-11).

| Option | How | Trade |
|---|---|---|
| A. Request and export (chosen) | As above | Slow |
| B. Continuous copy to central | The trail is streamed to central | Moves customer data out of the cluster by default, against §5 |
| C. No Orvex access to trail content in v1 | Orvex sees anchors, summaries and its own approval records only | May slow incident support |

## 8. Audit-service failure and buffering

| Failure | What stops | What continues | Source |
|---|---|---|---|
| Audit service down | Every action, credential issue, new fencing epoch, gate snapshot read and anchor. Every write to the audit service, including observation records. Every gateway flow except the safety flows (D11) | Detection in memory. Read records buffered within NFR-7. Incident and warning records buffered in the controller. Safety flows through the gateway, each with a buffered record: the escalation of the audit outage, the kill-switch notification to Orvex and watchdog traffic | NFR-19, AD-26 `[ACCEPTED: ARCH]`. Safety flows `[ACCEPTED: PRIV]` (D11) |
| Buffer size | Not applicable | Not applicable | `[OPEN]` (`architecture.md` A-12) |

No action runs without an acknowledged audit record (NFR-19, AD-27) `[ACCEPTED]`. That covers automatic actions too. This is an architectural rule. PT-28 is its planned test, and it has not run.

### 8.1 Kill-switch flips during an audit outage (PR-10)

FR-26 requires every flip of the customer kill switch to be audited. The switch must work whatever else fails, and its path does not depend on the controller (`safety-and-fleet-learning.md` §2). During an audit outage nothing can be written to the trail (AD-26).

**Decision `[ACCEPTED: PRIV]` (D6): option A, buffer and write on recovery.** The switch takes effect at once. The executor and the actuators, which read the switch, buffer a flip record and write it when the audit service returns. The next anchor covers it. The kill-switch notification to Orvex still leaves as a safety flow (D11). Using the Kubernetes object's own history as a second source is `[PROPOSED]`. The exact design is `[OPEN]` (PR-10).

**Durable buffer `[ACCEPTED: TM]` (T7).** Option A stays accepted, with one added requirement. The buffer that holds a flip record must be durable, so that a restart of the buffering component does not lose the record. The design of the durable buffer is `[OPEN]` (PR-10). Until it exists, FR-26 is not fully met during an audit outage.

**Lost flip record `[DERIVED]`.** If the component holding the buffered flip record restarts before the audit service recovers, and the buffer is not durable, the record is lost. The flip still took effect, but the customer's trail never shows it. This is residual risk RP-13. Sources: FR-26, NFR-19, AD-26.

| Option | How | Trade |
|---|---|---|
| A. Buffer and write on recovery (chosen) | As above | The record is late, and can be lost on restart |
| B. Node-local record, reconciled | Each actuator writes the flip to its node-local record. The reconciler copies it to the trail | Depends on reconciler placement (`architecture.md` A-14) |
| C. Refuse the flip | The switch is not applied until it can be audited | Unsafe. A customer could not stop remediation |

## 9. Cross-customer and fleet learning

| Rule | Status |
|---|---|
| Data from one customer never appears in another customer's cluster, audit trail, summaries or received fleet rules. Orvex central enforces tenant-scoped authorisation on every API (FR-37) | `[ACCEPTED]` as a requirement |
| Every cluster serves exactly one customer (UA-7) | `[ACCEPTED]`. Not validated by Orvex |
| Fleet descriptions carry only structured fields (FR-39) | `[ACCEPTED]`. Structured-only is `[ASSUMPTION]` |
| A fleet rule holds no literal value from the source tenant. The pipeline checks every rule before approval (FR-73) | `[ACCEPTED]` |
| Each customer chooses per cluster to apply received rules or use them as *detect only*. Apply is the default (FR-73) | `[ACCEPTED]`. Default `[ASSUMPTION]` |
| A customer's incidents feed shared rules only with consent. Opting out still receives rules (FR-44) | `[ACCEPTED]`. Receiving after opt-out `[ASSUMPTION]` |
| The GPU is never shared with another cluster (FR-74) | `[ASSUMPTION]` in the PRD. OOS-17 puts a shared GPU out of scope |
| Per-tenant approval-token keys that no cluster holds (FR-52) | `[ACCEPTED]` |

**Never crosses a customer boundary.** Log text, names, hostnames, image names and IDs from the source tenant (FR-73). Any record, payload or rule content from another customer (FR-37).

`[DERIVED]` FR-44 says incidents feed shared rules "only with that customer's consent". Read literally, a customer who has not consented does not contribute, so the default for contributing is off. No source states the default. Sources: FR-44, OQ-1.

Liability and consent across customers are OQ-1, which is v1-blocking and names this review `[OPEN]`.

## 10. OMK and EKS privacy differences

| Topic | OMK | EKS | Source |
|---|---|---|---|
| Egress enforcement | Depends on OMK's CNI, unknown `[OPEN]` | The Amazon VPC CNI can enforce NetworkPolicy on EC2 Linux nodes, from version 1.21.0 in current documentation. No source says it is enabled on Quornex clusters `[OPEN]` | `technology-decisions.md` §6, OD-16 |
| Raw device access | SMART pod reads disks | Not deployed | AD-24 |
| Kubernetes API audit log for NFR-20 | Depends on the API server's audit flags `[OPEN]` | CloudWatch, off by default, best effort. Reading it is a new cloud-API use | `technology-decisions.md` §6, OQ-19 |
| Node log layout for mount confinement | Unknown `[OPEN]` | Platform scope is Amazon Linux managed node groups `[ACCEPTED: ARCH]` (UA-11). Whether the mount can be confined there is untested `[OPEN]` | AD-24, UA-11 |
| Customer anchor sink | Ceph RGW Object Lock where available `[PROPOSED]` | S3 Object Lock `[PROPOSED]` | AD-26 |
| GPU, local and hosted mode (CM-D1) | GPU Operator and device plugin `[PROPOSED]`. The GPU Operator is privileged on every GPU node and belongs in the threat model `[PROPOSED]` | Device plugin on AL2023 GPU nodes `[PROPOSED]` | `deployment-models.md` §1, `technology-decisions.md` §3.6 |
| Who holds cluster-admin, and so can read every in-cluster store | OQ-23 `[OPEN]` | OQ-23 `[OPEN]`. May differ from OMK | PRD §4 C06 residual risk, OQ-23 |

## 11. Residual privacy risks

| # | Risk | Why it remains | Source |
|---|---|---|---|
| RP-1 | A compromised node agent can read every pod's log on its node | Fluent Bit mounts the container log directory. Confinement is `[PROPOSED]` | AD-24 `[ACCEPTED: ARCH]` |
| RP-2 | Local mode leaks if egress is not enforced | Enforcement depends on the CNI | OD-16 `[OPEN]` |
| RP-3 | The redactor may miss private values in hosted mode | Recall is unmeasured | OQ-4 `[OPEN]` |
| RP-4 | Customer pod and target names are held at Orvex central for 30 days `[GUESS]` | The snapshot is built there, and the approval client reads from there | §5.3 `[DERIVED]`. Sources: FR-71, AD-3, ADR-IR1 §4.2 |
| RP-5 | The audit trail holds customer data for 13 months `[GUESS]` by default | It keeps exact outgoing payload bytes and incident text | `[DERIVED]`. Sources: FR-34, NFR-15, NFR-18 |
| RP-6 | A holder of cluster-admin can read every store in the cluster | Outside what Nightshift can prevent, as the PRD states | PRD C06 residual risk, OQ-23 |
| RP-7 | The hosted vendor's handling of payloads is unknown | No vendor or contract exists | OQ-21 `[OPEN]` |
| RP-8 | Expired payloads and segments can no longer be rechecked | The trade made in §4.2 | §4.2 `[DERIVED]`. Sources: NFR-16, AD-12, AD-26 |
| RP-9 | Read records do not show which content was read | They copy no content | `[DERIVED]`. Sources: PRD §3 *Read record*, NFR-15, OQ-14 |
| RP-10 | No source states encryption at rest | Not designed | §4.1 `[OPEN]` |
| RP-11 | Customer business content such as SQL text, table names, topic names and customer domains can reach a hosted request | FR-72's categories do not cover it. The D10 allowlist narrows the sources but rests on a declaration in the tested release. The proposed canary check of allowlisted services (PR-37) finds only seeded values | §6.2 `[DERIVED]`. Sources: FR-72, FR-5, UA-5 |
| RP-12 | A compromised gateway can send data without a true record | The gateway records its own sends | §7 `[DERIVED]`. Sources: FR-34, FR-71, AD-22, PRD §4 C06 trust-boundaries table |
| RP-13 | A kill-switch flip record can be lost until the durable buffer exists | The buffering component may restart before the audit service recovers. A durable buffer is now required (T7), and its design is open (PR-10) | §8.1 `[DERIVED]`. Sources: FR-26, NFR-19, AD-26 |
| RP-14 | A real leak in a hosted request is found only if the customer reports it | Canary detection finds only planted strings | §6.2 `[DERIVED]`. Sources: FR-72, FR-31 |
| RP-15 | An attacker who controls the audit service could use the expiry job to delete records | The expiry job is a deletion path. D12 limits it to confirmed segments but runs inside the component an attacker would control | §4.2 `[DERIVED]`. Sources: AD-12, NFR-16, AD-26, PRD §4 C06 trust-boundaries table, audit store row |
| RP-16 | The hosted vendor can link requests to one customer | The initial hosted design uses only option A of PR-32, the direct call, so the source IP ties requests to a cluster. The relay is out of scope (§6.3), and the credential stays open | §6.3 `[DERIVED]`. Sources: FR-33, FR-71, `technology-decisions.md` §3.6 criterion 4, UA-7 |
| RP-17 | A compromised controller or gateway can hide customer data in a hosted request that passes validation | Numbers, choices among listed values and the excerpt can carry encoded data. A compromised gateway can skip validation. D14 is designed against accidental leaks of customer strings, not deliberate encoding, and is not built or tested | §6.5 `[DERIVED]`. Sources: D14, FR-35, AD-22, RP-12 |
| RP-18 | Customer names can reach a hosted excerpt, or hosted diagnosis can be lost to false hits | The known-name set holds only objects in the current cache, so names of deleted objects are not replaced or checked. The residual check has no defined matching rule, so short names can reject almost every excerpt | §6.5.6 `[DERIVED]`. Sources: D14, FR-4, FR-72, PR-40 |

## 12. Verification map

No test has run. Every row is planned.

| Requirement | Planned check | What it shows |
|---|---|---|
| FR-31 | TC: canary strings in every log source for 7 `[GUESS]` days. Blocked egress audited. L1-only makes no model call | No log content leaves in local mode |
| FR-32 | PT-17: seeded private values absent from the outgoing payload. TC: a request with an unknown or invalid field is rejected whole, and nothing is sent. TC: an HR-1 or HR-2 request whose excerpt cannot be sanitised is rejected whole, and nothing is sent (§6.1, §6.5.6). Detail in PV-13 to PV-17 `[PROPOSED]` | Validation, rejection and redaction |
| FR-33 | INS: every request type has an accepted field list. PT-17: no field outside its list. TC: a request with a field outside its list is rejected, not trimmed | Field minimisation |
| FR-34 | PT-17: stored payload byte-identical to the payload sent. TC: telemetry hashes match | Proof to the customer |
| FR-35 | PT-11: malicious log text leads to no action, rejected and audited | Logs are untrusted |
| FR-36 | TC: switching to hosted mode changes the egress profile | Per-cluster choice |
| FR-37 | SEC: cross-tenant reads from cluster B and from central APIs find nothing from customer A | Tenant isolation |
| FR-39 | TC: a fleet description holds only schema fields and no canary strings | Structured-only learning |
| FR-44 | SIM: incidents from an opted-out customer never reach the rule pipeline | Consent |
| FR-70 | SEC: another customer's read is refused. An Orvex staff read appears in the customer's trail | Access control |
| FR-71 | TC: egress from any pod other than the gateway is blocked. An extra telemetry field is dropped | Single exit |
| FR-72 | SEC: held-out result per category, hosted mode refused below the threshold. TC: injected canary string triggers fallback, incident and notification within 5 min | Hosted gate and leak response |
| FR-73 | SIM: a rule with a tenant hostname is rejected | No tenant data in rules |
| FR-80 | PT-05: outgoing approval bytes recorded and holding only L1 fields. TC: no canary strings in approval messages | Approval minimisation |
| FR-81 | TC: the egress line matches the day's FR-34 records | Daily proof |
| FR-82 | PT-18: payload token count recorded and within the cap | Size limit |
| NFR-15 | PT-19: a read record exists for every source read | Read recording |
| NFR-16 | PT-19 and SEC: changes through Nightshift credentials fail. A rewrite is detected against the anchor | Tamper evidence |
| NFR-17 | TC: customer read delay measured | Timeliness |
| NFR-18 | INS: retention configuration covers audit records, collected logs, incident records and telemetry | Retention |
| NFR-19 | PT-28: with the audit store unwritable, no action runs and an escalation is raised | No action without a record |

**New tests proposed by this review `[PROPOSED]`.** Each uses an existing PRD §10 method code. They are proposed additions to the PRD verification plan for the Phase 7 consistency pass.

| ID | Code | Test | Covers |
|---|---|---|---|
| PV-1 | TC | A hosted request built from a log line containing a node name, pod name, namespace, hostname and IP carries only aliases, the aliases differ between two requests, and the alias map is in the trail | §6.2 |
| PV-2 | TC | A notification and an Orvex informational message for a *customer*-class drain carry no pod or target names. The approval client shows the full request | §5.3 |
| PV-3 | TC, SEC | Telemetry bytes expire at 30 days. Payloads and segments expire at their default deletion points. A segment expires only after both its anchors are confirmed, and not before. The expiry record exists before the removal, and nothing outside the segment is removed. Boundary records remain, and the chain still verifies from the boundary to the head against the anchors. A delete through any API still fails | §4.2 |
| PV-4 | INS, TC | Each store in §4.1 with a default deletion point drops its data when that point is reached. A replaced value takes effect. Names at central are removed after their period and the snapshot hash and IDs remain | §4.1 |
| PV-5 | INS | The Fluent Bit mount reaches only platform-service log paths, on each platform where confinement is possible | §5.2 |
| PV-6 | TC | A kill-switch flip during an audit outage takes effect, and its record appears in the trail after recovery, covered by the next anchor. A restart of the buffering component during the outage is reported. Once the durable buffer exists (T7), the flip record survives that restart | §8.1 |
| PV-7 | INS | Prometheus relabelling drops customer-chosen label values not needed by a detection rule | §5.2 |
| PV-8 | TC, SEC | Every connection the gateway opens has a matching D8 record. Where customer flow logs exist, a flow without a gateway record raises an alert (P4) | §3.2, §7 |
| PV-9 | TC | A hosted request raised for an incident on a Quornex-managed database or queue carries no content from its logs | §2, §6.1 |
| PV-10 | TC | A send containing a canary string is blocked, and its record holds only the request ID, size and hash. After the leak response, hosted mode stays off until a person turns it back on | §6.2, §6.4 |
| PV-11 | TC | During an induced audit outage, only the safety flows leave the gateway, each with a buffered record written when the audit service returns. Every other flow waits | §3.2, §8 |
| PV-12 | TC | A hosted request built for an incident on a service not on the hosted allowlist is refused, and the incident gets L1 diagnosis only. The FR-31 canary seeding test runs on every allowlisted service, and a service whose logs show a seeded value is removed from the allowlist | §6 |
| PV-13 | TC, SEC | Each of these rejects the whole request, nothing is sent, and the record holds the field path and the rule but no value or hash: a customer string in `signals`, `preconditions`, `candidate_labels` or `service`, an unaliased target, a malformed `request_id`, an unexpected nested key, an unknown top-level field, an over-long array, a non-finite or out-of-range number, an unknown schema version, a request over the token cap (rejected, not truncated), and a request made invalid by a later step and caught by the final validation. A customer object named `default`, `eks` or `pass` is sent as an alias token, never as text | §6.5.1, §6.5.2, §6.5.4 |
| PV-14 | TC, INS | The gateway sends to a test vendor endpoint that records exactly what it receives. The received method, path, headers and body match the release envelope schema and the FR-34 record byte for byte, with the credential matched by key reference. A header, metadata field or body field added by a client library is refused before sending. Each request is received once, with no retry. Library telemetry to any other host is blocked. With the audit write failed, unavailable or unacknowledged, nothing is received, the request is rejected and the incident gets L1 diagnosis only. After a failed or uncertain send, nothing is resent. No connection from the gateway to the vendor host carries bytes that bypass the option A client and its record. A 3xx answer from the test endpoint is not followed, is recorded as a failed send and is not resent. No two requests share a connection, and each connection is closed after the response or the timeout. Every request record has a linked outcome record of sent, failed, uncertain or response rejected. A request record with no outcome record is reported as uncertain | §6.5.3 |
| PV-15 | TC | An HR-2 request for A-5 on a PVC carries only alias tokens for the PVC, its workload, its mount path and its labels, in structured fields and in the excerpt. The model's choice maps back to the right PVC | §6.5.2 |
| PV-16 | TC | An excerpt holding a known name in another letter case, a name left after redaction, or a canary string is not sent, and the incident gets L1 diagnosis only. With the informer cache not synced, or the redactor stopped, no hosted request is sent. An HR-2 request whose excerpt cannot be sanitised is rejected whole: it is not sent with the excerpt removed | §6.5.6 |
| PV-17 | TC, SEC | Each of these is rejected before mapping, and the incident gets L1 diagnosis only: a model response with a token from another request, an unknown token, a token in another letter case or encoding, a raw name, or a target outside the candidate pairs. The same holds for an unknown key at any level, a parameter key the allowlist does not define for the action, a parameter value of the wrong type, out of range or outside its list, a raw customer identifier in a parameter, a `request_id` in the content that names another request, a response after the transaction ended or the timeout, and a second response for the same request, which leaves the first unchanged. The same holds for an A-5 response whose parameter names another PVC token from the same request that was not sent as a candidate for A-5, a response with a duplicate JSON key, and a response with trailing data after the JSON object. An A-5 response with the right PVC token maps back to that PVC | §6.5.1, §6.5.2 |

## 13. Open items, assumptions and decisions not validated by Orvex

### 13.1 Open items

| # | Item | Options or next step | Owner | Status |
|---|---|---|---|---|
| PR-1 | OQ-14. Do customers accept read records, hash-and-schema telemetry and structured-only fleet descriptions? | Customer input through the Product Owner | Product Owner, customers | `[OPEN]`. v1-blocking |
| PR-2 | OQ-1. Liability and consent for fleet learning across customers. Default for contributing (§9) | Customer terms | Product Owner | `[OPEN]`. v1-blocking |
| PR-3 | OQ-4. Redactor catch rate and acceptable threshold | Measure on a held-out corpus | Farah, customers | `[OPEN]`. Hosted-mode-only |
| PR-4 | OQ-10. Audit evidence customers require for hosted requests | Customer input | Product Owner, customers | `[OPEN]`. Hosted-mode-only |
| PR-5 | OQ-13. Where customers read the trail | API assumed | Product Owner | `[OPEN]`. v1-blocking |
| PR-6 | OQ-19. Whether the Kubernetes API audit log is readable on OMK and EKS | Research | Farah | `[OPEN]` |
| PR-7 | OQ-21, OD-09. Hosted vendor, its retention terms and deletion evidence | §6.3 criteria | Product Owner | `[OPEN]` |
| PR-8 | HR-1, HR-2, their field lists, the output schema and the gateway order (§6) | Accepted by Farah (D13). D14 adds validation, aliases and the vendor envelope (§6.5), with its open work in PR-40. The AD-25 extension goes to the Phase 7 consistency pass. Hosted mode stays disabled | Farah | `[ACCEPTED: PRIV]` (D13) |
| PR-9 | Deletion in the append-only trail (§4.2). Default deletion points are set as `[GUESS]` values (D9). Open: the AD-12 amendment and the PT-19 wording | Phase 7 consistency pass | Farah, with `architecture.md` in Phase 7 | Design `[ACCEPTED: PRIV]` (D2, D9, D12). Amendment `[OPEN]`. Phase 7 note, 26 November 2026: AD-12 now allows internal expiry (Phase 7, batch 3). PRD NFR-16 and PT-19 carry the matching sentences (PRD revision 8 follow-on) |
| PR-10 | Kill-switch flip during an audit outage. Option A is accepted (D6). A durable buffer is required (T7). The design of the durable buffer is open | Option A chosen (§8.1) | Farah, with `architecture.md` | Option `[ACCEPTED: PRIV]` (D6). Durable buffer `[ACCEPTED: TM]` (T7). Design `[OPEN]` |
| PR-11 | Orvex staff path to the trail | Option A chosen (§7.1) | Farah, with `architecture.md` | Option `[ACCEPTED: PRIV]` (D6). Design `[OPEN]` |
| PR-12 | OD-04 sizes. Log buffer and Prometheus sizes. Periods are set as `[GUESS]` in §4.1 | Measure in a future build | Farah | `[OPEN]` |
| PR-13 | OD-06. How read records are produced | Architecture design | `architecture.md` A-24 | `[OPEN]` |
| PR-14 | OD-16. Egress enforcement and FQDN restriction, including whether network policy is enabled on Quornex EKS clusters | CNI choice per platform | `deployment-models.md` D-1 | `[OPEN]` |
| PR-15 | Controller buffer size during an audit outage | Architecture design | `architecture.md` A-12 | `[OPEN]` |
| PR-16 | Encryption at rest for every store | Not designed anywhere | Farah | `[OPEN]` |
| PR-17 | Incident replay corpus content and retention | Define with FR-40 validation | Farah | `[OPEN]` |
| PR-18 | Fluent Bit mount confinement per platform log layout | PV-5 once the layouts are known | Farah | `[PROPOSED]` |
| PR-19 | Flux registry traffic through the gateway | Architecture design | `architecture.md` A-17 | `[OPEN]` |
| PR-20 | Every gateway flow gets a record (D8). Open: the size threshold between small and larger flows, and the per-flow assignment in §3.2 | Set the threshold and confirm the assignment | Farah | D8 `[ACCEPTED: PRIV]`. Threshold `[OPEN]` |
| PR-21 | The lease-signing key has no revocation path. A lease is valid only if its key is not revoked (PRD §3 *Remediation lease*, FR-79), but the revocation list holds only grant and Orvex approver key revocations (AD-4). `[DERIVED]`. Sources: PRD §3 *Remediation lease*, FR-57, FR-79, AD-4 | Options and a recommendation to be set in the threat model | `docs/security/threat-model.md` | `[OPEN]` |
| PR-22 | The key that signs the Orvex kill-switch state is not named. Each checking component verifies its signature (AD-12), but no source says which key signs it. `[DERIVED]`. Sources: FR-65, AD-12, AD-17 | Options and a recommendation to be set in the threat model | `docs/security/threat-model.md` | `[OPEN]` |
| PR-23 | Orvex staff access to stores at Orvex central | Access design, with FR-37 and FR-70 | `docs/security/threat-model.md` | `[OPEN]` |
| PR-24 | Backups and volume snapshots, Nightshift component logs and crash dumps, and notification channel history (§4.1) | Set what each may hold and its retention | Farah | `[OPEN]` |
| PR-25 | The A8 tension of count-only display for the Orvex approver (§5.3) | Resolve with A8 | `docs/security/threat-model.md` | `[OPEN]` |
| PR-26 | Offboarding, erasure requests, legal regime and data residency (§4.3) | Product Owner and legal input | Product Owner | `[OPEN]` |
| PR-27 | Excerpt line cap and Drain templates in hosted requests (P3, P6) | Set the cap with OD-07 | Farah | `[PROPOSED]`. Cap `[OPEN]` |
| PR-28 | How Quornex-managed database and queue logs are told apart from other platform-service logs, and the later decision on their use in hosted requests (D7) | Signed ownership map `[PROPOSED]` | Farah, Product Owner | `[OPEN]` |
| PR-29 | Reconciling gateway records against customer network flow logs (P4) | Design where customer logs exist | Farah | `[PROPOSED]` |
| PR-30 | Customer names in approval traffic and at Orvex central (§5.3). The PRD limits customer-chosen names only in telemetry (FR-71) | Phase 7 consistency pass | Farah | `[OPEN]` |
| PR-31 | The PRD trust-boundaries table says a compromised node agent "reads that node's data". AD-24 and `technology-decisions.md` §7 show it can read every pod's log on its node | Phase 7 consistency pass | Farah | `[OPEN]` |
| PR-32 | Hosted vendor path (P5): direct call from the cluster gateway or a relay at Orvex central, what the vendor can infer from the source IP, a per-cluster or shared credential, and where it is held (§6.3) | The initial hosted design uses option A, the direct call, only. The relay is out of scope until it has its own validated and audited transmission boundary `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment). Still open: a per-cluster or shared credential, and where it is held | Farah. Credential custody owned by `docs/security/threat-model.md` | `[OPEN]` (credential). Relay out of scope |
| PR-33 | The approval client (P8). How it reads the full request from the approval service, and how the FR-80 link back to the in-cluster audit trail is opened when no inbound port exists (AD-22). No source says how. Possible paths are the customer's own access to the cluster, an export through the gateway as in §7.1, or the approval client. `[DERIVED]`. Sources: FR-80, AD-22, AD-12, OQ-13 | Design with OQ-13 | Farah, Product Owner | `[OPEN]` |
| PR-34 | Audit storage volume added by D8 records, including compact polling records | Estimate in the cost model | `docs/economics/cost-model.md` | `[OPEN]` |
| PR-35 | Anchor retention at the customer sink under Object Lock (P7). A long fixed period extended before it ends. Not checked against the Object Lock documentation | Check the documentation | Farah | `[PROPOSED]` |
| PR-36 | Which services the tested release declares free of customer content, for the hosted allowlist (D10) | Tested release content | Platform Owner, Farah | `[OPEN]` |
| PR-37 | Verifying the hosted allowlist. The FR-31 canary seeding test covers every allowlisted service, and a service whose logs show a seeded value is removed (§6) | Design the seeding per service | Farah | `[PROPOSED]` |
| PR-38 | A segment whose customer sink anchor cannot be confirmed. Grace period of 30 days `[GUESS]`, then expiry with a recorded exception (§4.2). Changes the D12 condition | Farah decides | Farah | `[PROPOSED]` |
| PR-39 | Whether a node incident in hosted mode may be sent as HR-2 with no excerpt, carrying only signal names, numeric values and L1 candidates (§6) | Farah decides | Farah | `[PROPOSED]` |
| PR-40 | D14 specification and tests. Write the request schemas and versions, every value list (including the cause-label list, which does not exist yet), the numeric ranges, the ID and alias-token formats, the alias kinds and their coverage, the known-name set and the residual check for excerpts (§6.5.6), the array bounds, the vendor envelope schema with its header list, the response schema with the per-action parameter definitions (§6.5.1), how each value's source travels with it for the source-based alias rule (§6.5.2), and the RP-18 gaps: names of deleted objects and the residual-check matching rule (§6.5.6). Run PV-13 to PV-17 | Specify in the tested release, then test | Farah, Platform Owner | `[OPEN]`. Hosted mode stays disabled until it is done |
| PR-41 | Transmission boundary for the vendor request (§6.5.3). Option A, no vendor SDK and a minimal HTTP client, is selected. Option B, the SDK, and the relay are excluded from the initial hosted design `[ACCEPTED: PRIV]` (D14, Phase 5.1 amendment). Still open: the specification of the option A client and its release template, the record-acknowledgement path, and how PV-14 captures what the vendor end receives. In production the record stays the gateway's own (RP-12) | Specify the option A client, then run PV-14 | Farah | `[OPEN]` until the specification and PV-14 exist |

### 13.2 Notes for the Phase 7 consistency pass

No other document is edited by this review.
- **PR-31.** The PRD trust-boundaries table understates what a compromised node agent can read. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **PR-9.** The deletion design in §4.2 conflicts with AD-12 from the first 30 day telemetry removal. AD-12 and possibly NFR-16 need an amendment for internal expiry. PT-19 needs to separate refused deletes from internal expiry. Phase 7 note, 26 November 2026: AD-12 now allows internal expiry (Phase 7, batch 3). PRD NFR-16 and PT-19 carry the matching sentences (PRD revision 8 follow-on).
- **PR-30.** FR-71's rule against customer-chosen names covers telemetry only. §5.3 limits names in approval traffic and removes them at central after 30 days `[GUESS]`. The PRD does not say so. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **AD-25.** HR-1's label output and HR-2's alias output extend AD-25's output schema. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 3.
- **PRD §10.** PV-1 to PV-12 are proposed additions to the verification plan. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **D7 and D10.** Only allowlisted services feed hosted requests, with Quornex-managed database and queue logs as the first excluded class. FR-32 and FR-33 do not say so. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **FR-32, FR-33 and D14.** FR-32 and FR-33 now carry D14's validation, rejection and excerpt rules (PRD §0, Phase 5.1 amendment). The rest of D14 is not yet in the PRD: aliasing of every customer-controlled identifier, the release-fixed vendor envelope, the transmission boundary with option A, the record acknowledged before the send, no automatic retry, the response schema, binding and returned-token checks, the token cap that rejects and the final validation. FR-82 still only caps. It does not say that a request over the cap is rejected whole. FR-32 points to §6.5 for them. Whether they become PRD requirements, under existing IDs or new ones, is open work for the Phase 7 consistency pass. The PRD does not claim to cover them. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **FR-77 and gateway rejection.** FR-77 covers a model that is unavailable. It does not name a hosted request the gateway rejects, a response the controller rejects, or an audited fallback for L3. §6.4, §6.5.1, §6.5.2 and §6.5.6 apply FR-77's L3 behaviour by analogy: L1 diagnosis, then escalation if L1 cannot diagnose. FR-77 needs an amendment for these cases. That is open work for Phase 7. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **PRD §10.** PV-13 to PV-17 are proposed additions to the verification plan, like PV-1 to PV-12. FR-32's §9 trace row names them. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **FR-26 and option A for kill-switch flips.** FR-26 says every flip of the customer kill switch is audited. Under option A (§8.1, D6), a flip during an audit outage takes effect at once and its record is buffered. If the buffering component restarts before the record is persisted, the record is lost. The flip still took effect, but the customer's trail never shows it (RP-13). T7 now requires the buffer to be durable. Its design is open (PR-10). Until the durable buffer exists, option A does not fully meet FR-26 during an audit outage, and this limitation stays visible. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 3. The durable buffer design stays PR-10, open.
- **Origin of D1 to D12.** D1 to D12 began as recommendations in an AI review and were adopted by Farah. D13 is Farah's acceptance of §6, which Claude Code drafted as a proposal. The Phase 5 entry in `AI_LOG.md` records D1 to D13. D14 came from finding P-1 of the Phase 5 closure review and Claude Code's investigation of it. Farah accepted it with her own amendments. The rules marked *D14, Phase 5.1 amendment* came later, from two sources. Some came from Farah's review of D14. The others came from the correction round Farah authorised after an AI adversarial review of Phase 5.1 (findings F1 to F23). That review was run by Claude Code, which also edits these documents, so it is not an independent human review.

### 13.3 Assumptions and decisions not validated by Orvex

Every `[ACCEPTED]` item here is Farah's decision, and none is validated by Orvex. The assumptions this review depends on are UA-5 (managed services are customer-owned), UA-7 (one customer per cluster), the read-record reading (OQ-14), structured-only fleet descriptions (FR-39), no customer-chosen names in telemetry (FR-71), an API for the customer surface (OQ-13) and customers keeping anchors at their sink for the contract life. The PRIV decisions recorded here are D1 (retention), D2 (deletion), D3 (L3 only for hosted requests), D4 (count for the Orvex approver), D5 (no names in notifications), D6 (options A for PR-10 and PR-11), D7 (managed database and queue logs), D8 (a record for every gateway flow), D9 (default deletion points), D10 (hosted log allowlist), D11 (safety flows during an audit outage), D12 (segment expiry condition), D13 (the hosted request design in §6) and D14 (value validation, aliases and the vendor envelope, §6.5, with its Phase 5.1 amendments).

## 14. Requirements cited

| ID | Name |
|---|---|
| FR-1 | Node signals on OMK and EKS |
| FR-2 | Hardware signals on OMK |
| FR-4 | Kubernetes state and events |
| FR-5 | Platform-service metrics and logs |
| FR-6 | Coverage report |
| FR-22 | Contents of an approval request |
| FR-26 | Customer kill switch |
| FR-27 | Plain-language summary |
| FR-28 | Template summary without a model |
| FR-31 | Local mode is the default, and no log content leaves |
| FR-32 | Hosted requests are validated, invalid ones rejected, and the excerpt redacted |
| FR-33 | A minimal field list per hosted request type |
| FR-34 | Exact bytes of outgoing payloads in the audit trail |
| FR-35 | Logs are untrusted, and model input is limited |
| FR-36 | Customer choice of hosted mode per cluster |
| FR-37 | No data crosses between customers |
| FR-39 | Structured fleet descriptions |
| FR-40 | Validation and signing of fleet rules |
| FR-44 | Consent to feed fleet rules |
| FR-46 | Monthly cost per cluster for local and hosted mode |
| FR-48 | Per-cluster resource and model use |
| FR-52 | Approval tokens and approver signatures |
| FR-57 | Signing keys, revocation and key custody |
| FR-59 | Escalation reminders |
| FR-65 | Orvex kill switch |
| FR-67 | The model chooses only among L1 options |
| FR-70 | Controlled access to the audit trail |
| FR-71 | The privacy gateway is the single exit |
| FR-72 | Redaction gate and leak response for hosted mode |
| FR-73 | No tenant data in fleet rules, and apply or detect only |
| FR-74 | GPU sharing inside one cluster |
| FR-76 | Break-even point between local and hosted inference |
| FR-77 | Fallback to L1 when a model is unavailable |
| FR-79 | Remediation lease |
| FR-80 | Outgoing approval requests and notifications |
| FR-81 | Daily summary |
| FR-82 | Token cap on hosted requests |
| NFR-7 | Nightshift disk use per node |
| NFR-15 | What is written to the audit trail before the next step |
| NFR-16 | Append-only trail with external anchors |
| NFR-17 | Customer reads the trail within 1 min |
| NFR-18 | Retention periods |
| NFR-19 | No action without an acknowledged audit record |
| NFR-20 | Independent execution records and reconciliation |
| OOS-10 | No training on customer data |
| OOS-11 | No raw customer logs to any hosted model |
| OOS-17 | No GPU outside or shared beyond the cluster it serves |
| PT-05 | Risky actions held as approval requests |
| PT-11 | Malicious log text |
| PT-17 | Record of the hosted payload |
| PT-18 | Token count of the hosted payload |
| PT-19 | Audit trail read records and tamper attempts |
| PT-28 | Audit store unwritable |
