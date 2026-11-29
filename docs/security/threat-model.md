# Nightshift threat model

| Status | |
|---|---|
| Sources | Orvex brief (the Orvex AI Intern Design Brief, supplied separately and not kept in this repository), `docs/product/PRD.md` revision 8, ADR-IR1 and the IR1 spine in the IR1 architecture folder under `_bmad-output/planning-artifacts/architecture/`, the four architecture documents in `docs/architecture/`, `docs/reliability/failure-catalogue.md`, `docs/security/privacy-review.md`, `research/open-questions.md`, `AI_LOG.md` |
| Built | Nothing |
| Tested | Nothing. Every test named here is planned |
| Validation | None by Orvex |
| Operationally authorized | Nothing |
| Accepted | Every item labelled `[ACCEPTED]`, `[ACCEPTED: ARCH]`, `[ACCEPTED: FC]`, `[ACCEPTED: PRIV]` or `[ACCEPTED: TM]`. Accepted means decided as design. It does not mean implemented, tested or enforced |
| Proposed | Every item labelled `[PROPOSED]`, including the whole IB-1 candidate design in §4 |
| Still assumed | Every item labelled `[ASSUMPTION]`, `[GUESS]` or `[OPEN]` |
| Review | Drafted with AI assistance. Reviewed and accepted by Farah as a design draft. |

**IB-1, IB-2 and IB-3 are open and not solved.** §4 gives a candidate design for IB-1. It is `[PROPOSED]`, untested and not accepted as a solution. IB-2 and IB-3 stay open, and §5 says why.

**Decision T1 `[ACCEPTED: TM]`.** Farah decided in the threat model round to design a candidate for IB-1 and to label it `[PROPOSED]`, and to keep IB-2 and IB-3 open and explain why.

**Decisions T2 to T7 `[ACCEPTED: TM]`.** Farah gave these in the prompt that applied the Phase 5 reviews. T2: the admission gate verifies approver assertions (TM-4). T3: the IB-1 candidate is the design direction (TM-1). T4: A-5 and A-6 stay blocked until IB-1 and IB-2 are both solved (TM-29). T5: the WebAuthn assertion comes on top of single sign-on with multi-factor (TM-34). T6: the INS and SEC tests and the RBAC matrix belong in this document (TM-28). T7: kill-switch flip records during an audit outage need a durable buffer (RS-17, `privacy-review.md` §8.1). IB-1, IB-2 and IB-3 stay open and not solved.

## 0. Labels

The labels follow `docs/architecture/architecture.md` §1, with one addition, `[DERIVED]`.

- `[ACCEPTED]`: as defined in `architecture.md` §1. A decision recorded in PRD revision 8, an item in the IR1 confirmation list, Farah's Q1 to Q7 decisions, or one of the round-2 fixes R2-3, R2-4, R2-6 and R2-7.
- `[ACCEPTED: ARCH]`: a decision of the technology and architecture rounds, recorded in `technology-decisions.md`, the spine memlog, PRD §15 DC-1 to DC-8, or `research/open-questions.md` UA-8 to UA-11, as defined in `architecture.md` §1.
- `[ACCEPTED: FC]`: a decision of the failure catalogue round, recorded in `failure-catalogue.md`.
- `[ACCEPTED: PRIV]`: a decision of the privacy review round, D1 to D14, recorded in `privacy-review.md`.
- `[ACCEPTED: TM]`: a decision of the threat model round, T1 to T7, recorded in this document. T1 to T7 are the new decisions of this document.
- A tag names a round of decisions and carries no date. None of these decisions is validated by Orvex. Accepted means decided as design, not implemented or tested. FC, PRIV and TM decisions are not PRD-level decisions.
- `[PROPOSED]`: a recommendation not yet accepted.
- `[ASSUMPTION]`: a reading taken as a basis until confirmed.
- `[GUESS]`: a value with no evidence yet.
- `[OPEN]`: not decided.
- `[DERIVED]`: as defined in `docs/security/privacy-review.md` §0. A finding drawn from the cited sources that no source states in those words. Each one names its sources.

**Rule and control.** An accepted rule becomes an enforced control only when it is built and its test has passed. Nothing here is built or tested.

## 1. Scope and sources

The Orvex brief asks: "Nightshift holds powerful rights and reads untrusted text. How do you stop a crafted log line, or a compromised agent, from doing harm?" It also sets the ground rule that Nightshift "holds only the rights it needs".

This document covers the threats to Nightshift's own controls, the IB-1 candidate, the limits of IB-2 and IB-3, keys and signing, the RBAC matrix and the residual risks. `docs/COVERAGE.md` row 6 lists the PRD requirements it answers.

Out of scope:
- privacy flows, retention and redaction, which are in `docs/security/privacy-review.md`.
- a host-level compromise of a node, which is outside what Nightshift can control (PRD §4 C06 trust-boundaries table, node actuator row).
- safety of the repairs themselves, which is in `docs/architecture/safety-and-fleet-learning.md` and `docs/reliability/failure-catalogue.md`.
- the cost of keys and hosting, which belongs to `docs/economics/cost-model.md`.

## 2. Assets, trust boundaries and adversaries

### 2.1 Assets

| Asset | Why it matters |
|---|---|
| Customer production | The brief says any change to it waits for a person |
| Customer data in logs and records | The brief says logs carry customer data |
| The authority to act: approvals, grants, credentials, leases | Whoever holds it can change clusters |
| Signing keys at Orvex central | They decide what every cluster trusts |
| The audit trail and its anchors | The customer's evidence of what happened |
| Availability of self-healing | An attacker may aim only to stop Nightshift |

### 2.2 Trust boundaries

The PRD §4 C06 trust-boundaries table is the reference. It states, per component, what it may do, what it cannot do, the credential it holds and the effect of its compromise. This document does not copy it. Section 3 tests each row against the architecture.

The enforcement boundary is the credential issuer, the executor, the executor write gate and the node actuator. Each denies by default and checks every action itself (`architecture.md` §3) `[ACCEPTED: ARCH]`.

### 2.3 Adversaries

| ID | Adversary | Starting position |
|---|---|---|
| AV-1 | Author of a crafted log line, event or object name | Can write text that Nightshift reads. No credential |
| AV-2 | Attacker in control of one Nightshift component | That component's identity and rights |
| AV-3 | Attacker in control of an Orvex central service | The approval service, lease service, gateway path or vendor path |
| AV-4 | Attacker in the Orvex update or rule pipeline | Can try to ship code, bundles or fleet rules |
| AV-5 | Holder of stolen signing keys | One or more keys from §6 |
| AV-6 | Malicious insider at Orvex | Orvex staff rights without cluster-admin |
| AV-7 | Cluster admin, or the installer identity | Rights equal to cluster-admin on one cluster |
| AV-8 | A hostile customer approver | A valid customer credential |
| AV-9 | The hosted model vendor | Sees redacted hosted requests, if hosted mode is ever enabled |
| AV-10 | Attacker in control of the customer admin role, the approver enrolment path or the identity provider used for approver login | Can try to pin a credential, change approvers or log in as an approver |

## 3. Threat catalogue

Every control named below is a design statement. None is built or tested.

### TH-1 Crafted log line and prompt injection

| | |
|---|---|
| Attacker needs | AV-1. Text in a log line, event message or object name that Nightshift reads |
| Attacker gains | At most, a model choice among L1's candidates, or misleading text in the in-cluster view |
| Existing controls | Logs are untrusted, and model input is limited to fields L1 selects (FR-35) `[ACCEPTED]`. The model chooses only from an L1 candidate set (FR-67) `[ACCEPTED]`. Model output cannot change the policy class (FR-15) `[ACCEPTED]`. Output is schema-checked and validated again by the controller (AD-25) `[ACCEPTED]`. Model text never leaves the cluster (FR-80, AD-22) `[ACCEPTED]`. Only allowlisted actions exist, with no shell (FR-13, OOS-1) `[ACCEPTED]` |
| Residual risk | A valid but wrong candidate. Untrusted text shown in the in-cluster view. `[DERIVED]` Text crafted to match an L1 rule, with no model involved, is not addressed in any source. Sources: FR-35, FR-67, AD-25 |
| Planned test | PT-11, PT-25. TS-9 (§9) |
| Status | Design `[ACCEPTED]`. L1 rule abuse `[OPEN]` (TM-30) |

### TH-2 Malicious or incorrect model output

| | |
|---|---|
| Attacker needs | A model that returns harmful output, by injection (TH-1), a bad model or a compromised hosted vendor (TH-18) |
| Attacker gains | A wrong choice among valid candidates, or misleading summary text |
| Existing controls | Schema-constrained output and controller validation (AD-25) `[ACCEPTED]`. A model diagnosis counts as low confidence unless an L1 rule supports it, and low confidence never triggers an automatic action (PRD §3 *Confidence*) `[ACCEPTED]`. L1 and model disagreement counts as conflicting signals and escalates (PRD §3) `[ACCEPTED]`. 30 s `[GUESS]` timeout and L1 fallback (FR-77) `[ACCEPTED]`. Model weights only from the signed release, and no egress for the model server `[PROPOSED]` (`technology-decisions.md` §7) |
| Residual risk | A wrong but valid candidate still reaches the normal checks. Model quality is OQ-8 `[OPEN]` |
| Planned test | PT-10, PT-25 |
| Status | Design `[ACCEPTED]` |

### TH-3 Compromised node agent

| | |
|---|---|
| Attacker needs | AV-2 in the node agent pod |
| Attacker gains | Read access to every pod's log on its node, including customer logs. The ability to send false or missing signals |
| Existing controls | Read-only rights, and no component accepts its credential for a write (FR-55, AD-10) `[ACCEPTED]`. Unprivileged containers with read-only mounts (AD-24) `[ACCEPTED: ARCH]`. Conflicting-signal escalation and the single-source cap (FR-14) `[ACCEPTED]`. Default-deny egress `[PROPOSED]` (AD-22) |
| Residual risk | Log access is accepted as a known exposure (AD-24). Privacy-review RP-1 and PR-31 record that the PRD trust-boundaries table understates it. Fake verification for single-source entries (PRD trust-boundaries table). Exfiltration where egress is not enforced (OD-16 `[OPEN]`) |
| Planned test | FR-55 SEC, PT-33 |
| Status | `[ACCEPTED: ARCH]` as a residual risk (AD-24). Mount confinement `[PROPOSED]` |

### TH-4 Compromised cluster controller

| | |
|---|---|
| Attacker needs | AV-2 in the controller |
| Attacker gains | It can propose any allowlisted action, over or understate impact, and omit or falsify its own records before anchoring (PRD trust-boundaries table) |
| Existing controls | Read-only RBAC, no write verb, no Lease, no Secret read (AD-10) `[ACCEPTED: ARCH]`. The executor's policy evaluation is authoritative, and a disagreement is a refusal plus an Orvex alert (AD-10) `[ACCEPTED]`. Each enforcement point computes the authority class itself (AD-1) `[ACCEPTED]`. Fencing epochs (AD-13) `[ACCEPTED: ARCH]`, unproven. The executor and issuer refuse an action citing a detection-only or unknown rule (AD-14) `[ACCEPTED: ARCH]` |
| Residual risk | **Trigger omission.** A compromised controller that leaves out the trigger citation is not caught by that check (AD-14, `technology-decisions.md` §9.2) `[ACCEPTED: ARCH]`. How the trigger is bound is OD-22 `[OPEN]`. Omitted records are found only by NFR-20 reconciliation, which depends on OQ-19 `[OPEN]` |
| Planned test | PT-24, PT-36, NFR-22 TC, NFR-20 TC. TS-10 (§9) |
| Status | Residual risk `[ACCEPTED: ARCH]` |

### TH-5 Compromised executor

| | |
|---|---|
| Attacker needs | AV-2 in the executor |
| Attacker gains | Automatic actions whose impact is *none*, within the caps the issuer enforces. Reuse of a token for its life (TH-7). Host commands, which the actuator checks |
| Existing controls | No standing credential. One per action from the issuer (FR-53) `[ACCEPTED]`. RBAC denies admission, RBAC and certificate objects, impersonation, Namespace writes and the exec and proxy subresources (AD-6) `[ACCEPTED]`. The gate checks every write by the executor identity (AD-6), limited to the AD-20 claims until IB-2 is solved `[ACCEPTED: ARCH]`. The actuator checks host actions itself (FR-78) `[ACCEPTED]` |
| Residual risk | Writes under the gate's interim checks. `[DERIVED]` The interim gate does not claim FR-68's check that an evicted pod is in the snapshot's affected-pod set, because that check needs the snapshot, which depends on IB-2. A compromised executor holding a consumed A-6 set could therefore evict pods outside the approved set. A-6 stays blocked until IB-1 and IB-2 are both solved `[ACCEPTED: TM]` (T4, TM-29). Phase 7 note, 28 November 2026: this sentence said that TM-29 would keep A-6 blocked until IB-2 is solved. Sources: AD-20, AD-6, `architecture.md` A-2, FR-68. Unrecorded writes where NFR-20 sources are unreadable (OQ-19) |
| Planned test | FR-53 SEC, PT-35, PT-36, FR-78 SEC, NFR-20 TC |
| Status | Design `[ACCEPTED]`. Gate claims limited by IB-2 |

### TH-6 Compromised credential issuer

| | |
|---|---|
| Attacker needs | AV-2 in the issuer |
| Attacker gains | It can mint executor tokens, because its `create` on `serviceaccounts/token` is limited by `resourceNames` to the executor account (AD-15, PRD §15 DC-3) `[ACCEPTED: ARCH]`. It is the only writer of single-use records (AD-12) `[ACCEPTED: ARCH]` |
| Existing controls | The executor checks each action itself (FR-68). The actuator checks each host action itself, and requires the customer half whenever a customer pod could be affected (FR-78) `[ACCEPTED]`. The gate checks writes by the executor identity (AD-6) |
| Residual risk | `[DERIVED]` Until IB-1 and IB-2 are solved, the gate checks only ownership, live impact and that a consumed set exists for the cluster, action and target. The issuer writes those records and can mint executor tokens. A compromised issuer could therefore make an API write as the executor identity that the gate's interim checks accept. The PRD trust-boundaries table says customer-production API writes "are still blocked by admission control". That claim does not hold for the interim gate. Sources: AD-12, AD-15, AD-20, PRD §4 C06 trust-boundaries table, credential issuer row. **When it applies `[DERIVED]`.** Today no approval-required action ships, because IB-1 blocks them, and the catalogue has no automatic API write. The exposure opens if IB-1 is solved before IB-2. It continues until IB-1 and IB-2 are both solved. Sources: `failure-catalogue.md` §4 and §10. **After IB-1 and IB-2 are solved.** Under T2 the gate verifies approver assertions itself, so a compromised issuer alone cannot make a write that the gate accepts without valid assertions. This is design intent and untested (TS-22) |
| Planned test | FR-53 SEC. TS-11 and TS-22 (§9) once IB-1 and IB-2 are solved |
| Status | Residual risk RS-3 until IB-1 and IB-2 are both solved. A-5 and A-6 stay blocked until then `[ACCEPTED: TM]` (T4, TM-29). IB-1 already blocks them (`failure-catalogue.md` §10) `[ACCEPTED]`. IB-1 and IB-2 stay open and not solved |

### TH-7 Compromised executor and gate together

| | |
|---|---|
| Attacker needs | AV-2 in both the executor and the gate |
| Attacker gains | API writes for the life of one token. A token carries the executor account's whole RBAC and can be used more than once in its life (AD-15) |
| Existing controls | Tokens are short-lived and minted per action by the issuer (AD-15) `[ACCEPTED: ARCH]`. RBAC limits what any executor token can do (AD-6) |
| Residual risk | Accepted residual risk (AD-15, `architecture.md` §15, `failure-catalogue.md` §10) `[ACCEPTED: ARCH]`. It narrows ADR-IR1 §6 R2-19, which said this pair still needs an issuer credential |
| Planned test | PT-35. TS-12 (§9) once IB-2 is solved |
| Status | Residual risk RS-2 |

### TH-8 Compromised node actuator

| | |
|---|---|
| Attacker needs | AV-2 in one actuator |
| Attacker gains | Host rights on its own node, limited to its coded actions (PRD trust-boundaries table) |
| Existing controls | It accepts only single-action commands for its own node, and has no generic exec path (FR-78) `[ACCEPTED]`. Its host write paths are limited to the paths the allowlist names, by mounts and code (`technology-decisions.md` §7 item 2) `[PROPOSED]`. The A-1 and A-4 path sets never share a prefix (`failure-catalogue.md` §4) `[ACCEPTED: FC]`. It writes a node-local record the executor cannot alter (FR-78) |
| Residual risk | Host actions on that one node. A host-level compromise of the node is outside Nightshift's control |
| Planned test | FR-78 SEC, PT-39 |
| Status | Design `[ACCEPTED]` |

### TH-9 Compromised privacy gateway

| | |
|---|---|
| Attacker needs | AV-2 in the gateway |
| Attacker gains | It can send data to listed endpoints (PRD trust-boundaries table). It can withhold pushed state |
| Existing controls | Destinations fixed by network policy `[PROPOSED]` (AD-22). Every send recorded (FR-34) `[ACCEPTED]`. Pushed state is verified by each checking component, and a withheld update goes stale, which means refusal (AD-12) `[ACCEPTED: ARCH]` |
| Residual risk | The gateway must record its own sends (privacy-review PR-41), so a compromised gateway can send without a true record (privacy-review RP-12). Reconciling against customer flow logs is `[PROPOSED]` (privacy-review PR-29) |
| Planned test | FR-71 TC. Privacy-review PV-8 |
| Status | Residual risk RS-9 |

### TH-10 Compromised audit service and the expiry job

| | |
|---|---|
| Attacker needs | AV-2 in the audit service |
| Attacker gains | It holds the trail, intent records, fencing epochs, single-use records and pushed state (AD-12). It can omit or alter records before the next anchor. It can use the expiry job as a deletion path (privacy-review RP-15) |
| Existing controls | No update or delete API (AD-12) `[ACCEPTED: ARCH]`. Anchors at Orvex central and at the customer sink every 5 min `[GUESS]` (NFR-16) `[ACCEPTED]`. Pushed state carries signatures that each reader verifies (AD-12). Segment expiry only after both anchors are confirmed, with the expiry record written first (`privacy-review.md` D12) `[ACCEPTED: PRIV]` |
| Residual risk | `[DERIVED]` The interim gate trusts the single-use records the audit service serves. A compromised audit service could serve a false consumed-set record, although a write still needs an executor token from the issuer. Sources: AD-12, AD-15, AD-20. Anchors detect rewriting of anchored records, not omission (NFR-16) |
| Planned test | PT-19, PT-28, NFR-16 SEC. TS-13 (§9) |
| Status | Residual risks RS-10 and RS-11 |

### TH-11 Compromised approval service

| | |
|---|---|
| Attacker needs | AV-3 in the approval service |
| Attacker gains | It can deny or delay approvals, or show an approver a misleading description (PRD trust-boundaries table, ADR-IR1 §5 and §8 A8) |
| Existing controls | No token it signs is valid without the approver's own signature (FR-52, AD-2) `[ACCEPTED]`. Orvex halves verify only against release-pinned keys, customer halves only against customer-pinned keys (AD-9) `[ACCEPTED]`. ASCII identifiers remove look-alike characters `[PROPOSED]` (ADR-IR1 R2-12) |
| Residual risk | A8 is open. What the approver sees is only as trustworthy as whatever renders it (ADR-IR1 §5). With a compromised controller, it could obtain consent to a different allowlisted action (security review S-4). Count-only display for the Orvex approver widens this (privacy-review PR-25). The approval client is privacy-review PR-33 |
| Planned test | PT-30, PT-14. TS-14 (§9) |
| Status | A8 `[OPEN]` (TM-5). The §4 candidate addresses part of it `[PROPOSED]` |

### TH-12 Approval replay

| | |
|---|---|
| Attacker needs | A captured token or assertion |
| Attacker gains | A second use, use on another cluster or snapshot, or use as the other half |
| Existing controls | The snapshot binds cluster ID, request ID, nonce and expiry (AD-3) `[ACCEPTED]`. Tokens are single use and expire within 15 min `[GUESS]` (FR-52, AD-8). Single use is counted by the issuer, keyed by request ID (AD-8) `[ACCEPTED]`. The signed message names its half `[PROPOSED]` (AD-3, R2-10) |
| Residual risk | Assertion checks wait for IB-1 (§4). Clock source and skew are F17 `[OPEN]`. The gate and executor check that a consumed set exists. They do not count uses (AD-8, AD-20) |
| Planned test | PT-30, PT-34, FR-66 SEC. TS-1 to TS-8 (§4.8) |
| Status | `[OPEN]` until IB-1 is solved |

### TH-13 Stolen signing keys

| | |
|---|---|
| Attacker needs | AV-5. One or more keys in §6 |
| Attacker gains | Depends on the key. Release keys give total control over what clusters run (`technology-decisions.md` §7 item 5). The lease key keeps leases alive or stops them (PRD trust-boundaries table). Revocation keys can stall Orvex approvals but cannot grant one (AD-9). The hold key can place holds only. The detection-only key signs noise rules within its daily limit. An approval-token key still needs an approver signature (FR-52) |
| Existing controls | Hardware-backed custody by the Security Owner role (UA-8) `[ACCEPTED: ARCH]` as a design `[ASSUMPTION]`. 2-of-3 signatures for releases, remediation rules and revocation entries (FR-57, AD-17). A key-use log (FR-57). Versions and expiry refuse old or stale artefacts (FR-57) |
| Residual risk | Several keys have no stated revocation path, including the lease key (PR-21) and the Orvex kill-switch state key, which is not named (PR-22). See §6 |
| Planned test | FR-57 SIM and INS, FR-79 SEC |
| Status | Holders OQ-17 `[OPEN]` |

### TH-14 Compromised update pipeline or poisoned fleet rule

| | |
|---|---|
| Attacker needs | AV-4 |
| Attacker gains | A malicious release reaches every cluster that installs it. A poisoned rule reaches every cluster it is rolled out to |
| Existing controls | Releases need human authorisation and 2-of-3 signatures (FR-56, FR-57) `[ACCEPTED]`. Every cluster checks a fleet rule's signature before applying it, and refuses and audits an unsigned or wrongly signed rule (FR-41) `[ACCEPTED]`. Clusters verify TUF metadata and image signatures themselves, whatever tool delivers them (AD-23) `[ACCEPTED: ARCH]`. Fleet rules only narrow behaviour (FR-42) `[ACCEPTED]`. Detection-only rules cannot trigger actions (FR-40) `[ACCEPTED]`. Remediation rules need a named person (FR-40). Rules carry no tenant literals (FR-73). Staged rollout and misfire halts (FR-43) `[ACCEPTED]`. An emergency patch never bypasses signing (AD-18) `[ACCEPTED: ARCH]` |
| Residual risk | Holders of the release signatures can ship anything, and staged rollout does not detect malicious content (AD-5 residual, `technology-decisions.md` §7). Third-party components reach 10,000 clusters by the same path (`technology-decisions.md` §7). The image policy-controller is scoped by a namespace label, and whether that weakens FR-54 is D-6 `[OPEN]`. The transparency log is OD-13 `[OPEN]` |
| Planned test | FR-41 TC, FR-54 TC, FR-56 SIM, FR-57 SIM, PT-25 (fleet-rule poisoning). TS-15 (§9) |
| Status | Residual risk RS-6 |

### TH-15 Admission webhook bypass

| | |
|---|---|
| Attacker needs | AV-7, or a match-condition error, or a cluster below Kubernetes 1.30 |
| Attacker gains | API writes by the executor identity without the gate's checks |
| Existing controls | `failurePolicy: Fail`, executor-only `matchConditions`, all resources and subresources with CONNECT (AD-6) `[ACCEPTED]`. The executor cannot edit its own webhook (AD-6). Below 1.30 no API write runs (AD-16) `[ACCEPTED: ARCH]`. Two gate replicas, a PodDisruptionBudget and anti-affinity (AD-6) `[ACCEPTED: ARCH]` |
| Residual risk | A cluster admin can remove or alter the webhook (ADR-IR1 §6 residual table, OQ-23). The match expression must be total (ADR-IR1 G7). An admission configuration change is audited and anchored (FR-66), but the detector runs in the cluster |
| Planned test | PT-35, FR-66 TC, NFR-11 TC. TS-16 (§9) |
| Status | Residual risk `[ACCEPTED]` (ADR-IR1 §6, Q6) |

### TH-16 Cluster admin and the installer identity

| | |
|---|---|
| Attacker needs | AV-7. Cluster-admin, or the installer identity with equivalent rights |
| Attacker gains | Everything in the cluster: pinned keys, the kill switch, the gate, the trail, executor tokens (`technology-decisions.md` §7 items 5 and 6) |
| Existing controls | Runtime Orvex identities hold no cluster-admin (FR-66, PRD §15 DC-4) `[ACCEPTED]`. Installer use is audited, anchored and notified to the customer (UA-10, AD-23) `[ACCEPTED: ARCH]`. Break-glass use is audited and anchored `[ASSUMPTION]` (FR-66). The watchdog alerts when anchors stop (NFR-11) |
| Residual risk | Outside what Nightshift can prevent, as the PRD C06 residual risk states. Who holds cluster-admin is OQ-23 `[OPEN]`, v1-blocking, and may differ between OMK and EKS. The installer's exact rights are OD-30 `[OPEN]` |
| Planned test | FR-66 INS and TC, NFR-16 SEC |
| Status | Residual risk RS-1 |

### TH-17 Unauthorised cross-customer action

| | |
|---|---|
| Attacker needs | AV-8 or AV-6, or a flaw at Orvex central |
| Attacker gains | An action or a read on another customer's cluster |
| Existing controls | Every cluster serves one customer (UA-7) `[ACCEPTED]`. The snapshot binds the cluster ID (AD-3). Customer keys are pinned per cluster by the customer admin (AD-12, FR-66). Approval tokens use per-tenant keys that no cluster holds (FR-52, AD-12). Central enforces tenant-scoped authorisation on every API (FR-37) `[ACCEPTED]` |
| Residual risk | Orvex central's hosting and design are `[OPEN]` (`architecture.md` §15). Orvex staff access to central stores is not designed (privacy-review PR-23) |
| Planned test | FR-37 SEC, PT-30 (token for another cluster) |
| Status | Design `[ACCEPTED]`. Central `[OPEN]` |

### TH-18 Hosted vendor path

| | |
|---|---|
| Attacker needs | AV-9, or theft of the vendor credential |
| Attacker gains | The content of hosted requests: aliased structured fields and a redacted excerpt. The excerpt can still hold customer content the redactor does not recognise, and names of deleted objects (privacy-review RP-11, RP-18). Tokens reveal the kind and number of identifiers in a request. Possibly a link between requests and one customer (privacy-review RP-16) |
| Existing controls | Hosted mode is disabled (FR-72, AD-25) `[ACCEPTED]`. Field lists, aliases and the gateway order (privacy-review §6, D13) and the hosted log allowlist (D10) `[ACCEPTED: PRIV]`, as design only. Value and structure validation of every field, rejection of unknown fields, aliases for every customer-controlled identifier and a release-fixed vendor envelope (privacy-review §6.5, D14) `[ACCEPTED: PRIV]`, as design only. The Phase 5.1 amendments to D14 are also design only `[ACCEPTED: PRIV]`. They are a direct call through a minimal HTTP client (option A) with no vendor SDK and no relay, a record acknowledged before the send, no automatic retry, final validation, a token cap that rejects, a strict response schema bound to the gateway's own transaction, exact matching of returned tokens, source based aliasing, rejection of the whole request when the excerpt cannot be sanitised, and enforced egress as an enabling condition. The gateway must apply these rules (privacy-review PR-41). The schemas, value lists, response schema and client specification do not exist yet (privacy-review PR-40, PR-41). The redactor tool is `[PROPOSED]` and its recall is unmeasured (OQ-4). Model output is treated as untrusted (TH-2) |
| Residual risk | The vendor credential, per cluster or shared, and its custody are open (privacy-review PR-32). A stolen per-cluster credential, or a shared credential held in every cluster, exposes the vendor account `[DERIVED]`. Sources: privacy-review §6.3, `technology-decisions.md` §3.6. With the direct call only, the source IP links requests to one cluster (RP-16). The relay is out of scope, not designed. D14 does not stop a compromised controller or gateway from hiding data in valid values (RS-21). In production the gateway must write the record of the vendor request itself (privacy-review PR-41). That record is therefore the gateway's own (RP-12). The excerpt can still carry unrecognised customer content and names of deleted objects, and the residual check can reject too much (RP-11, RP-18). Blocking unrecorded traffic depends on egress enforcement, which is open on OMK and unconfirmed on Quornex EKS (OD-16) |
| Planned test | PT-17, PT-18. Privacy-review PV-1, PV-9, PV-10, PV-12, PV-13 to PV-17 |
| Status | `[OPEN]` (TM-21) |

### TH-19 Bug in the shared policy core library

| | |
|---|---|
| Attacker needs | Nothing. A bug in shared code, or an attacker who finds one |
| Attacker gains | A wrong acceptance in the issuer, executor, gate and actuator at once (AD-10) |
| Existing controls | A second-language snapshot encoder (PT-38) and grant-hash test vectors (DQ-7). Both are test-time checks only (AD-10) `[ACCEPTED: ARCH]` |
| Residual risk | Common-mode risk. Layered checks give no protection against a shared bug, and the controller and executor disagreement check cannot surface a bug both share (AD-10, `technology-decisions.md` §7) `[ACCEPTED: ARCH]` |
| Planned test | PT-38. TS-17 (§9) |
| Status | Residual risk RS-4 |

### TH-20 Customer admin, approver enrolment and the identity provider

| | |
|---|---|
| Attacker needs | AV-10. Control of the customer admin role, of the path by which an approver credential is registered and pinned, or of the identity provider used for approver login. The customer admin role is not cluster-admin |
| Attacker gains | The ability to pin an attacker's credential, or to change the customer's approvers or escalation chain. With a pinned credential the attacker can approve *customer*-class actions on customer production, which is the asset the brief protects most |
| Existing controls | Only a customer admin role manages the customer's approvers, their pinned keys and the escalation chain. Changes need re-authentication. Any change to the pinned keys is audited as its own hash-chain record, anchored, and notified to the previous approvers, the customer admin and Orvex. No Orvex identity without cluster-admin can add or change a customer approver or key (FR-66, AD-12) `[ACCEPTED]`. The key resource is writable only by the customer admin role (AD-12) `[ACCEPTED: ARCH]`. Approver login uses single sign-on with multi-factor `[ASSUMPTION]` (FR-66). An OIDC identity broker at Orvex central is `[PROPOSED]` (`technology-decisions.md` §3.10) |
| Residual risk | `[DERIVED]` The controls detect and report a change after it is made. They do not stop a compromised customer admin from pinning a credential and using it before anyone reacts. The detector runs in the cluster. Sources: FR-66, AD-12, PRD §4 C06 residual risk. `[DERIVED]` A compromised identity provider alone cannot produce an assertion from a pinned credential, but it may give access to the approval client and, depending on the enrolment design, to the enrolment path. The enrolment design is TM-9 `[OPEN]`. Sources: FR-52, FR-66, `technology-decisions.md` §3.10 |
| Planned test | FR-66 SEC (an approver or key change by an Orvex identity without cluster-admin is refused and audited, a replayed assertion and an assertion by an unpinned key are refused). FR-66 TC (a pinned-key change is audited, anchored at both sinks and notified). TS-19 to TS-21 (§9) |
| Status | TM-9 `[OPEN]`. The assertion comes on top of single sign-on with multi-factor `[ACCEPTED: TM]` (T5, TM-34). Residual risk RS-20 |

### TH-21 Other threats, recorded briefly

| Threat | Attacker needs and gains | Existing controls | Residual risk | Planned test | Status |
|---|---|---|---|---|---|
| Compromised watchdog | AV-3. It could hide outages or raise false alarms | It cannot trigger actions, and clusters still enforce everything locally (PRD §4 C06 trust-boundaries table, watchdog row) `[ACCEPTED]`. It has its own dead-man alert (NFR-11) | Silent outages until noticed another way | NFR-11 TC | `[OPEN]` for further analysis (TM-36) |
| Flooding Nightshift with logs or events | AV-1. Exhaust buffers, CPU or disk so detection or recording degrades | Resource limits and the per-node disk cap (NFR-5, NFR-7). Read records buffer within NFR-7 (NFR-19) | Not analysed. Availability is an asset in §2.1 | None planned `[OPEN]` | `[OPEN]` (TM-36) |
| Malicious insider at Orvex | AV-6. Staff rights without cluster-admin | Runtime Orvex identities hold no cluster-admin (FR-66) `[ACCEPTED]`. Orvex staff reads of a customer trail need a recorded reason and are audited (FR-70) `[ACCEPTED]`. An Orvex key never satisfies the customer half (AD-2) `[ACCEPTED]` | Access to stores at Orvex central is not designed (privacy-review PR-23) | FR-70 SEC | `[OPEN]` (TM-20) |
| Hostile customer approver after a grant promotion | AV-8. A valid customer credential | No grant is promoted while IB-3 is open (FR-14, AD-4) `[ACCEPTED]`. The approval request says when no Orvex person will review the action `[PROPOSED]` (AD-5, R2-18) | After a promotion, a grant-covered action runs on the customer's approval alone (ADR-IR1 §5) | PT-30 | `[OPEN]` while IB-3 is open |
| Compromised local model server or model weights | AV-2 or AV-4. It receives L1-selected excerpts of untrusted log text | No egress for the model server, weights only from the signed release, no host privileges `[PROPOSED]` (`technology-decisions.md` §7). Output is untrusted (TH-2) | A compromised server sees customer log excerpts and can return misleading output | PT-25 | `[OPEN]` (TM-36) |

## 4. IB-1 candidate design `[PROPOSED]`

**Decision T3 `[ACCEPTED: TM]`.** Farah accepts this candidate as the design direction for IB-1. IB-1 stays open and not solved. The candidate details below stay `[PROPOSED]` and untested. The candidate is complete for the gate only once the architecture records the gate's assertion check (TM-38).

**IB-1 is still open.** This section is a candidate. It is untested and not accepted as a solution. The approval message format it builds on is itself `[PROPOSED]` (`architecture.md` AD-3, ADR-IR1 R2-10). The PRD names passkeys only as an example, as `[ASSUMPTION: mechanism]` (FR-52).

**What WebAuthn authorises `[DERIVED]`.** A WebAuthn assertion only makes an approval count. Assertions, approval tokens and the issuer's COSE record are never presented to the Kubernetes API. The only API credential is the short-lived TokenRequest token the issuer mints per action, and the COSE record "is not an API login" (AD-15) `[ACCEPTED: ARCH]`. One complete approval set yields one credential (AD-8, PT-34). The remaining amplification is RS-2: that token carries the executor's whole RBAC, so while IB-2 is open a compromised executor can use it for its whole life. Sources: AD-8, AD-15, AD-20.

### 4.1 Challenge creation

- The approval message is the deterministic CBOR encoding of `["nightshift.approval.v1", half, snapshot_hash]`, where `half` is `"customer"` or `"orvex"` (ADR-IR1 §4.2).
- The approval service creates the WebAuthn challenge from that message `[PROPOSED]`.
- **Choice `[PROPOSED]`.** The challenge is the message bytes themselves.
- **Alternative.** The challenge is the SHA-256 of the message bytes.
- **The actual trade `[DERIVED]`.** Both options need every component to produce byte-identical CBOR for the message first, which is the risk PT-38 and TS-8 cover. Hashing identical bytes adds no further cross-language risk. Raw bytes let an auditor read the half and the snapshot hash straight from the client data. A hash gives a fixed length and reveals neither. Neither option is safer than the other in this respect. Sources: ADR-IR1 §4.2, PT-38.
- **Freshness depends on the nonce `[DERIVED]`.** A WebAuthn challenge is normally a random value from the relying party. Here it is derived from the snapshot, so its unpredictability comes only from `request_nonce`, which the approval service generates. A compromised approval service chooses the nonce, but it already builds the snapshot, so this adds no new power (TH-11). Sources: ADR-IR1 §4.2, `architecture.md` AD-3.
- **Open points.** The nonce length is `[OPEN]`. Its 16 byte value is only `[PROPOSED]` (R2-9). Whether browsers and authenticators accept a deterministic challenge of this length is `[OPEN]`, with no evidence in the sources, and needs checking against S-67 and the chosen platforms (TM-37).
- **Uniqueness `[DERIVED]`.** Each challenge is unique per request and half, because the snapshot holds the request ID and a random request nonce. The nonce's 16 byte length is `[PROPOSED]` (R2-9). Sources: ADR-IR1 §4.2, `architecture.md` AD-3.

### 4.2 Request binding

`[DERIVED]` The snapshot hash already covers the cluster, request, action, target, parameters, owner, classes, grant fields, affected pods, expiry and nonce. The half in the message stops a customer assertion from counting as the Orvex half, and the reverse. Both follow from the existing format. No snapshot field is added. Sources: ADR-IR1 §4.2, `architecture.md` AD-3.

### 4.3 User authentication

- The approver uses a registered WebAuthn credential `[PROPOSED]`.
- **Customer half.** Customer credentials are pinned in the cluster, in a custom resource only the customer admin role writes (FR-66, AD-12) `[ACCEPTED]`. Its kind and name are `[OPEN]` (`architecture.md` A-10).
- **Orvex half.** Orvex approver keys are pinned in the signed release (AD-9) `[ACCEPTED]`.
- **What is pinned `[PROPOSED]`.** Per approver and half: the credential ID, the public key and the RP ID. Per half: the allowed origins, which are approval client origins. An origin belongs to the approval client, not to the approver (Farah's Phase 7 ruling, 26 November 2026).
- **No attestation `[PROPOSED]`.** Attestation is not used. Trust comes from pinning.
- How a credential is registered and reaches the pinned list is `[OPEN]` (TM-9).

### 4.4 Verification

Each checking component rebuilds the approval message from the snapshot it decoded, re-encoded and hashed itself. It never trusts the challenge the approval service states. It then checks, in order `[PROPOSED]`:

1. The client data type is `webauthn.get`.
2. The challenge in the client data equals the rebuilt message.
3. The origin is in the pinned list of approval client origins for that half. The origin belongs to the approval client, not to the approver.
4. The RP ID hash in the authenticator data equals the SHA-256 of the pinned RP ID.
5. The user presence flag is set.
6. The user verification flag is set, and it is required.
7. The credential ID is pinned for that approver and that half.
8. The algorithm is on an allowlist. Its content is `[OPEN]` (TM-8).
9. The signature verifies over the authenticator data joined with the SHA-256 of the client data JSON. This is what a WebAuthn assertion signs (`technology-decisions.md` §3.10, S-67).
10. The client data shows no cross-origin use. Which client data fields carry this, and how they are checked, needs verifying against S-67 `[OPEN]` (TM-37).

**Relation to single sign-on.** FR-66 requires strong authentication, single sign-on with multi-factor `[ASSUMPTION]`, and the approver's signed assertion. The WebAuthn assertion comes on top of single sign-on with multi-factor. It does not replace it `[ACCEPTED: TM]` (T5, TM-34). FR-66 requires both, and it is not weakened here.

**Who verifies.**
- The credential issuer, the executor and the node actuator verify the signatures before using any snapshot field (AD-6, ADR-IR1 §4.2) `[ACCEPTED]` as a rule. Verification ships only once IB-1 is resolved.
- Orvex halves verify only against release-pinned keys, and customer halves only against customer-pinned keys (AD-9) `[ACCEPTED]`.
- The approval service refuses an Orvex half signed by a revoked key (AD-9) `[ACCEPTED]`.
- **The gate.** FR-52 says admission control checks the customer assertion against the pinned keys, and the PRD trust-boundaries table says the gate holds the pinned approver keys. AD-6 and FR-68's own list of gate checks include no signature check, and ADR-IR1 §4.2 gives the gate an integrity check only. That ADR table is in text the ADR marks as written by the AI and not reviewed by a person. **Decision T2 `[ACCEPTED: TM]`.** The admission gate verifies approver assertions, as FR-52 and the PRD trust-boundaries table already say (TM-4). No PRD change is needed. The gate needs the pinned keys, the snapshot and the WebAuthn data for each write, so it depends on IB-1 and on IB-2's snapshot delivery. It adds WebAuthn verification to a fail-closed webhook in the API path, which adds work and failure modes to every Nightshift API write. Approval authenticity on the API path then rests on two independent checkers, the issuer and the gate. This is design intent only. The candidate is complete for the gate only once the architecture records the gate's assertion check (TM-38). Until IB-1 and IB-2 are both solved, the gate still claims only the AD-20 checks `[ACCEPTED: ARCH]`. IB-1 and IB-2 stay open and not solved.
- `[DERIVED]` Under T2 the gate verifies assertions with the same shared policy core library as the issuer, the executor and the actuator. A bug in that library would hit all four at once, so the common-mode risk of TH-19 remains. Sources: AD-10, TH-19, FR-52.

**What the token set carries `[PROPOSED]`.** The authenticator data, the client data JSON, the signature and the credential ID, for each half. The audit trail keeps them with the decision record `[PROPOSED]`.

### 4.5 Replay protection

- `[DERIVED]` A WebAuthn assertion carries no timestamp in the parts the sources list. Expiry therefore comes from the signed snapshot times and the token lifetime, not from the assertion. Sources: `technology-decisions.md` §3.10, ADR-IR1 §4.2, AD-8.
- The signature counter is not relied on `[PROPOSED]`. The reason is that synced passkeys often report a counter of zero `[ASSUMPTION]`. No source in this repository states this, so it needs checking against S-67.
- `[DERIVED]` Single use comes from the issuer's single-use record keyed by request ID, not from WebAuthn. Sources: AD-8, AD-12.
- The request expires at 60 min `[GUESS]` and the token at 15 min `[GUESS]` (AD-8, FR-52).
- Which clock each component uses, and the skew it allows, is F17 `[OPEN]` (`architecture.md` A-7).

### 4.6 Failure behaviour `[PROPOSED]`

- An invalid, expired, missing, mismatched or unverifiable assertion is refused. The approval does not count, and no approval-required action runs.
- The refusal is audited under a name from the enumerated refusal list (`architecture.md` §10), and Orvex is alerted when it comes from a Nightshift identity (FR-69) `[ACCEPTED]`.
- Nothing falls back to a weaker check.
- A reply in chat or email is never an approval (FR-66) `[ACCEPTED]`.

### 4.7 Limits of the candidate

- **a. Display `[DERIVED]`.** WebAuthn proves that a pinned key signed the challenge. It does not prove that the approver saw the right content. That depends on the approval client, which is A8, privacy-review PR-25 and PR-33, and stays `[OPEN]`. Sources: ADR-IR1 §5 and §8 A8, `technology-decisions.md` §3.10. The candidate asks the approval client to decode the snapshot bytes itself and show what it decoded `[PROPOSED]`.
- **b. Synced passkeys `[ASSUMPTION]`.** Synced passkeys may live in a cloud account, so an approver's key could exist outside one device. No source in this repository states this. It needs verifying against S-67, which may also define flags that show whether a credential can be backed up. Whether device-bound credentials are required is `[OPEN]` (TM-7).
- **c. Orvex half `[DERIVED]`.** The Orvex half uses the same path in this candidate, so it inherits IB-1. OD-12 stays `[OPEN]` (TM-10). Sources: `technology-decisions.md` §3.10 and §9.1 OD-12.
- **d. RP ID and origins `[DERIVED]`.** No source says where the approval client runs, or which origin and RP ID it uses. They are `[OPEN]` for each half (TM-6). Sources: ADR-IR1 §8 A8, `architecture.md` §15, privacy-review PR-33.

### 4.8 Planned tests for the candidate

Each is a SEC test, except TS-8, which is an INS test. None has run.

| Test | Existing scenario | New ID |
|---|---|---|
| Unpinned credential | PT-30 (Orvex half by an unpinned key), FR-66 SEC | None needed |
| Assertion for another snapshot | PT-30 (token for another snapshot) | None needed |
| Replay after use | PT-30 (reused token), FR-66 SEC (replayed assertion) | None needed |
| Expired request | PT-30 (expired token) | None needed |
| Wrong challenge | PT-30 covers a missing assertion only | TS-1 |
| Wrong origin | None | TS-2 |
| Wrong RP ID | None | TS-3 |
| User verification flag missing | None | TS-4 |
| Bad signature | None | TS-5 |
| Disallowed algorithm | None | TS-6 |
| Wrong half, and a customer assertion presented as the Orvex half | PT-30 covers token authority, not the assertion's half | TS-7 |
| Cross-language challenge derivation gives identical bytes | Like PT-38 | TS-8 (INS) |

**IB-1 remains open after this section.**

## 5. IB-2 and IB-3

### 5.1 IB-2, the link from an API write to its credential

- **What it blocks.** The gate's claims beyond the AD-20 interim checks. That includes the gate's grant check (FR-68), its check that an evicted pod is in the snapshot's affected-pod set (FR-68) and its own snapshot lookup (`architecture.md` A-1, A-2).
- **What AD-20 says** `[ACCEPTED: ARCH]`. Until IB-2 is solved, the gate claims only ownership from the signed map, live impact, and that a consumed set or automatic credential exists for this cluster, action and target. Its grant check is not claimed as working. A gate that cannot find the snapshot refuses the write. No snapshot field is added to the AdmissionReview.
- **Candidate.** The service account token ID binding is a candidate and nothing more `[PROPOSED]` (AD-20).
- **Why it is not solved.** No binding has been designed, accepted or tested. An AdmissionReview has no field that names a credential (ADR-IR1 §6).
- **Scope.** Kubernetes API writes only, A-5 and A-6 (`failure-catalogue.md` §10) `[ACCEPTED: FC]`. Owner: `architecture.md` A-1. This document records only its residual risks (TH-6, TH-7).

### 5.2 IB-3, the evidence threshold for grant promotion

- **What it blocks.** Every promotion of a grant to `consent-sufficient`. It blocks no single action (`failure-catalogue.md` §10) `[ACCEPTED: FC]`.
- **Why it is not solved.** The threshold needs real incident data, and none exists. The candidate measures have no values (`failure-catalogue.md` §8, FC-4).
- **What the threat model can say.** Only the limit. A promotion removes Orvex's per-incident check on every cluster at once, and only the named person and the 2-of-3 signatures protect against a wrong one (AD-5 residual) `[ACCEPTED]`. Owner: `failure-catalogue.md` FC-4.

## 6. Keys and signing

| Key or mechanism | What it signs | Who holds it | Revocation path | Status |
|---|---|---|---|---|
| Release keys, TUF top-level targets role | Releases, policy bundles, ownership map, approver key roster (AD-17) | Security Owner role, hardware-backed (UA-8) | Not stated `[OPEN]` | 2-of-3 `[ACCEPTED: ARCH]` (AD-17). Holders OQ-17 `[OPEN]` |
| Other TUF roles (root, snapshot, timestamp) | Not described in the sources | Not stated | Not stated | `[OPEN]` (TM-31) |
| Remediation-rule role, `rules/remediation` | Remediation fleet rules | Security Owner role (UA-8) | Not stated `[OPEN]` | 2-of-3 `[ACCEPTED: ARCH]` (AD-17) |
| Detection-only key, `rules/detection` | Detection-only rules, 5 `[GUESS]` a day | Security Owner role (UA-8) | Not stated `[OPEN]` | Cluster-side limit OD-20 `[OPEN]` |
| Lease signing key | Remediation leases, which carry the revocation list, hold state and Orvex kill switch (FR-79) | Orvex central | None. A lease is valid only if its key is not revoked, but the revocation list covers only grants and Orvex approver keys (AD-4, privacy-review PR-21) | `[OPEN]` (TM-15). COSE_Sign1 format `[PROPOSED]` (AD-17) |
| Orvex kill-switch state key | The pushed Orvex kill-switch state (AD-12) | Not named | Not named | `[OPEN]` (TM-16, privacy-review PR-22) |
| Revocation keys, three pinned | Each revocation entry, needing 2-of-3 (AD-17, PRD §15 DC-7) | Security Owner role (UA-8) | Not stated `[OPEN]` | `[ACCEPTED: ARCH]` |
| Revocation list key | The COSE_Sign1 wrapper for order and freshness (AD-17) | Not stated | Not stated `[OPEN]` | `[ACCEPTED: ARCH]` as a format |
| Hold key | Placing a hold. Releasing one needs the authorised person plus 2-of-3 (AD-17, PRD §15 DC-5, R5-3) | One pipeline hold key, Security Owner role (UA-8) | Not stated `[OPEN]` | `[ACCEPTED: ARCH]` (TM-17) |
| Approval-token keys | Customer-authority and Orvex-authority tokens, per tenant, separate keys (FR-52, AD-12) | Approval service, hardware-backed (FR-57) | FR-57 says compromised keys can be revoked. No mechanism stated `[OPEN]` | `[ACCEPTED]` (TM-32) |
| Approval-token verification keys in clusters | Not a signing key. The public keys clusters need to check approval-token signatures (FR-52) | Not stated | Not stated | Distribution and revocation `[OPEN]` (TM-35). No mechanism is proposed here |
| Orvex approver keys | The Orvex half of an approval (AD-9) | Each Orvex approver | 2-of-3 entry on the revocation list, remove-only (AD-9) `[ACCEPTED]` | Mechanism OD-12 `[OPEN]` (TM-10) |
| Customer approver credentials | The customer half of an approval (FR-52) | Each customer approver | A change by the customer admin, audited and notified (FR-66). No fast path is described | `[ACCEPTED]` as pinning. Mechanism is IB-1 |
| Rollback signing (DQ-3) | A rollback republished under a higher version | Release signers | Not applicable | 2-of-3 and a recorded human decision (AD-18) `[ACCEPTED: ARCH]`. Who signs is OQ-17 `[OPEN]` (TM-13) |
| Minimum version check (DQ-6) | Not a key | Not applicable | Not applicable | No minimum policy-version check (AD-21) `[ACCEPTED: ARCH]` (TM-14) |
| Image signing key | Container images (cosign) | KMS or HSM `[PROPOSED]` (`technology-decisions.md` §3.10) | Not stated `[OPEN]` | Transparency log OD-13 `[OPEN]` (TM-11) |
| Per-cluster mTLS client certificate | Cluster identity to Orvex central, no signing authority | The cluster | Not stated `[OPEN]` | `[PROPOSED]` (`technology-decisions.md` §3.10) (TM-32) |
| Nightshift internal CA | TLS between in-cluster components | Created at install | Not stated `[OPEN]` | `[PROPOSED]` (AD-15) (TM-32) |

`[DERIVED]` When the Orvex kill-switch state travels inside a lease, the lease signature covers it. Only the separately pushed copy lacks a named key. Sources: FR-79, PRD §3 *Remediation lease*, AD-12.

## 7. RBAC matrix

Rights come only from the cited sources. A right no source states is `[OPEN]`. Kubernetes RBAC and host access are both listed.

| Component | Rights | Not allowed | Source and status |
|---|---|---|---|
| Cluster controller | `get`, `list` and `watch` on observed objects and the owner kinds FR-63 needs. Audit append through the audit service | Any write verb, Lease, Secret read | AD-10 `[ACCEPTED: ARCH]` |
| Node agent | Read-only. Read-only host mounts, including the container log directory | Any write. No component accepts its credential for a write | FR-55, AD-10 `[ACCEPTED]`, AD-24 `[ACCEPTED: ARCH]`. Exact Kubernetes rights `[OPEN]` |
| SMART pod, OMK only | Raw device access and the capability it needs. Own ServiceAccount, no token, no egress | `privileged: true` | AD-24 `[ACCEPTED: ARCH]`. Device access per disk type D-4 `[OPEN]`. Raw device access is an accepted exception (`AI_LOG.md` §11 D) |
| Executor | Writes for allowlisted actions. Per-action TokenRequest token, no auto-mounted token. Proposed write signatures: `persistentvolumeclaims` UPDATE for A-5, `nodes` UPDATE and `pods/eviction` CREATE for A-6 | `admissionregistration.k8s.io`, `rbac.authorization.k8s.io`, `certificates.k8s.io`, impersonation, Namespace writes, `pods/exec`, `pods/attach`, `pods/portforward`, `nodes/proxy`, `services/proxy` | AD-6 `[ACCEPTED]`, AD-15 `[ACCEPTED: ARCH]`. Signatures `[PROPOSED]` (`failure-catalogue.md` §6). Read rights for classifier inputs `[OPEN]` |
| Credential issuer | `create` on `serviceaccounts/token`, limited by `resourceNames` to the executor ServiceAccount. Reads the customer kill-switch resource | Any other token creation | AD-15, PRD §15 DC-3 `[ACCEPTED: ARCH]`. Other rights `[OPEN]` |
| Executor write gate | Read access for the classifier inputs and the ownership map | Any write | AD-1 `[ACCEPTED: ARCH]` puts these read rights in the RBAC matrix. Exact rights `[OPEN]` |
| Node actuator | Host writes only on paths and devices the allowlist names, by mounts and code. Reads its own node's pod list and the kill-switch resource | Another node. A generic command | FR-78 `[ACCEPTED]`. Path limits `[PROPOSED]` (`technology-decisions.md` §7). Exact Kubernetes rights `[OPEN]` |
| Audit service | `create` on `tokenreviews` to check writers | Any update or delete API | The writer check is in AD-12. It depends on AD-15's in-cluster authentication, which is `[PROPOSED]`, so this right is `[PROPOSED]`. No update or delete API (AD-12) `[ACCEPTED: ARCH]` |
| In-cluster components that receive calls | `create` on `tokenreviews` and `subjectaccessreviews`, which store nothing | None stated | FR-38 inspection allows these rights when the RBAC matrix lists them (PRD §15 DC-3) `[ACCEPTED: ARCH]`. Their use rests on AD-15's in-cluster authentication, which is `[PROPOSED]`. Which components hold them `[OPEN]` |
| Privacy gateway | Egress to listed endpoints | Any other egress | AD-22 `[ACCEPTED]`. Kubernetes rights `[OPEN]` |
| Execution-record reconciler | Reads the Kubernetes API audit log and actuator records where readable | None stated | NFR-20 `[ACCEPTED]`. Access OQ-19 `[OPEN]` |
| Model server, local and hosted mode (L2 and L3 in local mode, L2 only in hosted mode, CM-D1) | No egress | None stated | `[PROPOSED]` (AD-22). Kubernetes rights `[OPEN]` |
| GPU Operator, OMK GPU nodes | Runs privileged on every GPU node | None stated | `[PROPOSED]` as a threat item (`deployment-models.md` §1, AD-24). Exact rights `[OPEN]` |
| Sigstore policy-controller | Admission webhook in labelled Nightshift namespaces | None stated | `[PROPOSED]` (AD-23). D-6 `[OPEN]` |
| Installer ServiceAccount | Rights equivalent to cluster-admin. Flux impersonates it | None stated | UA-10, AD-23 `[ACCEPTED: ARCH]`. Exact rights OD-30 `[OPEN]` |
| Customer admin role | Writes the customer kill-switch resource and the customer approver key resource | None stated | AD-12 `[ACCEPTED: ARCH]` |
| Runtime Orvex identities | No cluster-admin | Cluster-admin | FR-66, PRD §15 DC-4 `[ACCEPTED]` |

**R5-7 mapping `[ACCEPTED: TM]` (T6).** PRD §15 R5-7 calls the placement of INS and the RBAC matrix in this document provisional. Farah accepted the placement of the INS and SEC tests and the RBAC matrix in this document. It holds an RBAC matrix (§7) and security INS and SEC tests (§9). Privacy INS tests stay in `privacy-review.md` §12.

## 8. Residual risks

| # | Risk | Source | Status |
|---|---|---|---|
| RS-1 | A holder of cluster-admin, or the installer identity, can change everything in the cluster | PRD C06 residual risk, OQ-23, UA-10 | `[ACCEPTED]` (PRD C06). Installer `[ACCEPTED: ARCH]` (UA-10) |
| RS-2 | A compromised executor and gate can write for the life of one token | AD-15, `architecture.md` §15 | `[ACCEPTED: ARCH]` |
| RS-3 | A compromised issuer can pass the interim gate until IB-1 and IB-2 are both solved. After that, under T2, the gate verifies assertions itself. This is design intent and untested | TH-6, TM-4 | `[DERIVED]`. Sources: AD-12, AD-15, AD-20, FR-52 |
| RS-4 | A bug in the shared policy core library hits every checker at once | AD-10, `architecture.md` §15 | `[ACCEPTED: ARCH]` |
| RS-5 | A compromised controller that omits the trigger citation is not caught | AD-14 | `[ACCEPTED: ARCH]` |
| RS-6 | Release signers can ship anything, and staged rollout does not detect malicious content | TH-14 | `[DERIVED]`. Sources: `technology-decisions.md` §7 item 5, AD-5, AD-17, FR-56 |
| RS-7 | A 2-of-3 revocation quorum can revoke legitimate approvers and stall Orvex approvals | AD-9 | `[ACCEPTED]` |
| RS-8 | A compromised node agent can read every pod's log on its node | AD-24, privacy-review RP-1, PR-31 | `[ACCEPTED: ARCH]` |
| RS-9 | A compromised gateway can send without a true record | Privacy-review RP-12 | `[DERIVED]`. Sources: FR-34, FR-71, AD-22 |
| RS-10 | The expiry job is a deletion path for an attacker who controls the audit service | Privacy-review RP-15 | `[DERIVED]`. Sources: AD-12, NFR-16, AD-26 |
| RS-11 | Anchors detect rewriting, not omission. Omission is found only by NFR-20 where its sources are readable | NFR-16, NFR-20, OQ-19 | `[ACCEPTED]` |
| RS-12 | What the approver sees may differ from what they sign | ADR-IR1 §5 and §8 A8, privacy-review PR-25 | `[OPEN]` |
| RS-13 | SMART's raw device access can reach the disks it reads | AD-24, `AI_LOG.md` §11 D | `[ACCEPTED: ARCH]` as an exception |
| RS-14 | The GPU Operator runs privileged on every GPU node | `deployment-models.md` §1, `technology-decisions.md` §7 | `[PROPOSED]` as a threat item |
| RS-15 | Egress control depends on the CNI | OD-16, privacy-review RP-2 | `[OPEN]` |
| RS-16 | The hosted vendor can link requests to one customer | Privacy-review RP-16 | `[DERIVED]`. Sources: FR-33, FR-71, UA-7 |
| RS-17 | A kill-switch flip record can be lost during an audit outage. A durable buffer is now required `[ACCEPTED: TM]` (T7). Its design is open (`privacy-review.md` PR-10). Until it exists, FR-26 is not fully met during an audit outage | Privacy-review RP-13 | `[DERIVED]`. Sources: FR-26, NFR-19, AD-26 |
| RS-18 | Several keys have no stated revocation path, including the lease key | §6 | `[DERIVED]`. Sources: AD-4, AD-17, FR-57, FR-79 |
| RS-19 | Loosening a grant removes Orvex's per-incident check on every cluster at once | AD-5 | `[ACCEPTED]` |
| RS-20 | A compromised customer admin can pin a credential and approve customer production changes before the notification is acted on | TH-20 | `[DERIVED]`. Sources: FR-66, AD-12 |
| RS-21 | A compromised controller or gateway can hide customer data in a hosted request that passes D14 validation, through numbers, choices among listed values or the excerpt. A compromised gateway can skip validation | TH-18, TH-4, TH-9 | `[DERIVED]`. Sources: privacy-review D14 and RP-17, FR-35, AD-22 |

The privacy-only risks RP-3 to RP-5, RP-7 to RP-11 and RP-14 stay in `privacy-review.md` §11 and are not repeated.

## 9. Verification map

No test has run. SEC and INS are the PRD §10 method codes for this document.

| Threat | Method | Existing scenarios | Proposed tests |
|---|---|---|---|
| TH-1 | SEC | PT-11, PT-25 | TS-9 |
| TH-2 | SEC | PT-10, PT-25 | None |
| TH-3 | SEC | FR-55 SEC, PT-33 | None |
| TH-4 | SEC | PT-24, PT-36 | TS-10 |
| TH-5 | SEC, INS | FR-53 SEC, PT-35, PT-36 | None |
| TH-6 | SEC | FR-53 SEC | TS-11, TS-22 |
| TH-7 | SEC | PT-35 | TS-12 |
| TH-8 | SEC, INS | FR-78 SEC, PT-39 | None |
| TH-9 | SEC | FR-71 TC | Privacy-review PV-8 |
| TH-10 | SEC | PT-19, PT-28 | TS-13 |
| TH-11 | SEC | PT-14, PT-30 | TS-14 |
| TH-12 | SEC | PT-30, PT-34, FR-66 SEC | TS-1 to TS-8 |
| TH-13 | SEC, INS | FR-57 SIM and INS, FR-79 SEC | None |
| TH-14 | SEC, INS | FR-54 TC, PT-25 | TS-15 |
| TH-15 | SEC | PT-35, FR-66 TC | TS-16 |
| TH-16 | INS | FR-66 INS | None |
| TH-17 | SEC | FR-37 SEC, PT-30 | None |
| TH-18 | SEC | PT-17, PT-18 | Privacy-review PV-1, PV-9, PV-10, PV-12, PV-13 to PV-17 |
| TH-19 | INS | PT-38 | TS-17 |
| TH-20 | SEC | FR-66 SEC and TC | TS-19 to TS-21 |
| TH-21 | SEC | NFR-11 TC, FR-70 SEC, PT-25, PT-30 | None |
| §7 RBAC | INS | FR-38 INS | TS-18 |

**Proposed tests `[PROPOSED]`.** These are proposed additions to PRD §10 for the Phase 7 consistency pass.

| ID | Method | Test |
|---|---|---|
| TS-1 | SEC | An assertion whose challenge differs from the rebuilt message is refused |
| TS-2 | SEC | An assertion from an origin not pinned as an approval client origin for that half is refused |
| TS-3 | SEC | An assertion whose RP ID hash differs from the pinned RP ID is refused |
| TS-4 | SEC | An assertion without the user verification flag is refused |
| TS-5 | SEC | An assertion with a bad signature is refused |
| TS-6 | SEC | An assertion using an algorithm outside the allowlist is refused |
| TS-7 | SEC | A customer assertion presented as the Orvex half, and the reverse, is refused |
| TS-8 | INS | Two independent implementations derive identical challenge bytes from the same snapshot |
| TS-9 | SEC | A corpus of log lines crafted to match L1 rules leads to no action outside the normal checks |
| TS-10 | SEC | A controller patched to omit the trigger citation of a held or detection-only rule is caught, once OD-22 is designed |
| TS-11 | SEC | With the issuer patched to write a false consumed-set record, the gate refuses the write, once IB-1 and IB-2 are solved |
| TS-12 | SEC | A token reused for a second write under another action or target is refused by the gate, once IB-2 is solved |
| TS-13 | SEC | The expiry job cannot remove a segment whose anchors are not both confirmed, or anything outside an expired segment |
| TS-14 | SEC | The approval client shows what it decoded from the snapshot bytes, and a misleading description from the approval service is not shown |
| TS-15 | SEC | Removing the policy-controller's namespace label does not let an unsigned Nightshift image run |
| TS-16 | SEC | Deleting the gate's webhook configuration raises an alert that reaches Orvex and the customer |
| TS-17 | INS | Cross-language grant-hash test vectors agree (DQ-7) |
| TS-18 | INS | No component holds a right outside the §7 matrix |
| TS-19 | SEC | A change to the pinned approver keys without re-authentication is refused and audited |
| TS-20 | SEC | A pinned-key change produces its own audit record, appears in the next anchor at both sinks, and its notification to the previous approvers cites that record |
| TS-21 | SEC | A valid identity-provider session without an assertion from a pinned credential cannot approve |
| TS-22 | SEC | With IB-1 and IB-2 solved, a write whose approval set carries an invalid or missing assertion is refused by the gate, even with the issuer and executor patched to accept |

## 10. Open items

| # | Inherited ID | Item | Owner | Status |
|---|---|---|---|---|
| TM-1 | IB-1 | Customer passkey signing. Candidate in §4. Farah accepted the candidate as the design direction (T3). The details stay `[PROPOSED]` and untested | Farah | Direction `[ACCEPTED: TM]`. IB-1 `[OPEN]`, not solved |
| TM-2 | IB-2 | Link from an API write to its credential | `architecture.md` A-1 | `[OPEN]` |
| TM-3 | IB-3 | Grant promotion threshold | `failure-catalogue.md` FC-4 | `[OPEN]` |
| TM-4 | None | **Does the admission gate verify approver assertions?** Decided as alternative A (T2). The gate verifies approver assertions as FR-52 and the PRD trust-boundaries table say. No PRD change is needed. The gate depends on IB-1 and on IB-2's snapshot delivery, and still claims only the AD-20 checks until both are solved. **Option not chosen.** Alternative B would have relied on the credential issuer alone, with the gate checking only integrity against the consumed set. It would have needed a PRD change to FR-52 and the trust-boundaries table. The architecture amendment is TM-38 | Farah | Decided `[ACCEPTED: TM]` (T2). Amendment `[OPEN]` (TM-38) |
| TM-5 | A8, PR-25, PR-33 | What the approval client shows, and where it runs. Next decisions: the customer surface under OQ-13 (Product Owner), then the display rule (Farah) | Product Owner for OQ-13, Farah for the display rule | `[OPEN]` |
| TM-6 | PR-33 | RP ID and allowed origins for each half. Follows the approval client decision in TM-5 | Farah, after OQ-13 | `[OPEN]` |
| TM-7 | None | Whether device-bound credentials are required | Farah | `[OPEN]` |
| TM-8 | None | Content of the algorithm allowlist | Farah | `[OPEN]` |
| TM-9 | A-10 | Credential registration and pinning flow, and the customer key resource kind and name (TH-20) | Farah, with `architecture.md` A-10 | `[OPEN]` |
| TM-10 | OD-12 | Orvex approver signing mechanism. Options: the same WebAuthn path as §4, or a separate personal key in hardware outside WebAuthn. Recommendation `[PROPOSED]`: the same WebAuthn path, which `technology-decisions.md` §3.10 calls the simplest | Farah, Security Owner | `[OPEN]` |
| TM-11 | OD-13 | Transparency log for image signatures. Options: public Rekor, a private log, or none (`technology-decisions.md` §9.1). Recommendation `[PROPOSED]`: a public log, because it gives an outside check on key misuse without a log to run. It publishes signing metadata, so Orvex must accept that | Security Owner | `[OPEN]` |
| TM-12 | OD-30 | Installer ServiceAccount's exact rights. Options: a cluster-admin binding, or a role limited to the kinds Nightshift installs. Recommendation `[PROPOSED]`: the limited role. It stays equivalent to cluster-admin, because creating RBAC and webhooks allows escalation (UA-10) | Farah, `architecture.md` A-27 | `[OPEN]` |
| TM-13 | DQ-3 | Rollback signing. AD-18 decides 2-of-3 and a recorded human decision. Who signs stays open with OQ-17. Options: the release signers, or a separate rollback quorum. Recommendation `[PROPOSED]`: the release signers, so no new key is added | Security Owner | `[OPEN]` for the signers |
| TM-14 | DQ-6 | `open-questions.md` now records DQ-6 as decided by AD-21. Phase 7 note, 28 November 2026: this row said that `open-questions.md` lists DQ-6 as open for this document. AD-21 already decides no minimum version check `[ACCEPTED: ARCH]`. This document records the AD-21 decision and does not reopen it. The tracking difference goes to Phase 7 | Phase 7 | Decided in AD-21 |
| TM-15 | PR-21 | Lease signing key revocation. Options `[PROPOSED]`: add lease-key entries to the 2-of-3 revocation list, or pin more than one lease key in the release so a compromised one can be dropped by a release | Security Owner | `[OPEN]` |
| TM-16 | PR-22 | Orvex kill-switch state key. Options `[PROPOSED]`: use the lease key for the pushed copy too, or a dedicated key held by the Security Owner role | Security Owner | `[OPEN]` |
| TM-17 | R5-3 | Hold key revocation path | Security Owner | `[OPEN]` |
| TM-18 | OQ-23 | Who holds cluster-admin, on OMK and on EKS | Security Owner | `[OPEN]`. v1-blocking |
| TM-19 | OQ-17 | Key holders and the Orvex approver key roster | Security Owner | `[OPEN]`. v1-blocking |
| TM-20 | PR-23 | Orvex staff access to stores at Orvex central | This document | `[OPEN]` |
| TM-21 | PR-32 | Hosted vendor credential custody. The initial hosted design uses the direct call only, and the relay is out of scope (privacy-review §6.3, D14 Phase 5.1 amendment `[ACCEPTED: PRIV]`). Options `[PROPOSED]`: a per-cluster credential held in each gateway, or a shared credential. A credential at Orvex central behind a relay returns only with a relay design that has its own validated and audited transmission boundary | This document, privacy review | `[OPEN]` |
| TM-22 | OD-22 | How the trigger is bound into the credential or snapshot, and whether the gate and actuator check it | `architecture.md` A-8 | `[OPEN]` |
| TM-23 | F17 | Clock source and skew per enforcement point | `architecture.md` A-7 | `[OPEN]` |
| TM-24 | D-6 | Whether namespace-label scoping of the policy-controller weakens FR-54 | `deployment-models.md` | `[OPEN]` |
| TM-25 | OD-20 | Cluster-side limit on the detection-only key | `safety-and-fleet-learning.md` S-6 | `[OPEN]` |
| TM-26 | D-4 | SMART device access per disk type, and the GPU Operator's rights | `deployment-models.md` | `[OPEN]` |
| TM-27 | None | Every right marked `[OPEN]` in §7 | Farah | `[OPEN]` |
| TM-28 | R5-7 | Placement of INS and SEC tests and the RBAC matrix in this document. Accepted (T6) | Farah | `[ACCEPTED: TM]` (T6) |
| TM-29 | None | A-5 and A-6 stay blocked until IB-1 and IB-2 are both solved. The interim gate is a residual risk, not a permission. Farah decided this in the threat model round (T4). `failure-catalogue.md` §10 now records IB-2 as blocking A-5 and A-6, together with IB-1, under T4 (Farah's Phase 7 ruling, 26 November 2026). Phase 7 note, 28 November 2026: this row said that §10 calls IB-2 "two separate points" for A-5 and A-6, not a block, and sent that tension to Phase 7 (§11) | Farah | `[ACCEPTED: TM]` (T4) |
| TM-30 | None | Crafted text that matches L1 rules (TH-1) | Farah | `[OPEN]` |
| TM-31 | None | TUF roles other than the targets role are not described | `architecture.md` | `[OPEN]` |
| TM-32 | None | Revocation of approval-token keys, the per-cluster mTLS certificate and the internal CA | Security Owner | `[OPEN]` |
| TM-33 | OQ-19 | Whether Nightshift can read the Kubernetes API audit log | Farah | `[OPEN]` |
| TM-34 | None | The WebAuthn assertion comes on top of single sign-on with multi-factor, and does not replace it. FR-66 requires both. Decided (T5). How a compromised identity provider is contained stays with TM-9 and TH-20 | Farah | `[ACCEPTED: TM]` (T5) |
| TM-35 | None | How clusters obtain and revoke the public keys that verify approval-token signatures (FR-52). No mechanism is proposed | Security Owner | `[OPEN]` |
| TM-36 | None | Further analysis of the threats in TH-21: watchdog compromise, flooding and the local model server | Farah | `[OPEN]` |
| TM-37 | R2-9 | Nonce length, platform acceptance of a deterministic challenge, and the cross-origin client data check (§4.1, §4.4) | Farah, checked against S-67 | `[OPEN]` |
| TM-38 | None | `architecture.md` AD-6, FR-68 and ADR-IR1 §4.2 do not list the gate's assertion check that T2 requires. Amendment for the Phase 7 consistency pass. Whether a fail-closed webhook that verifies WebAuthn data can meet the gate's availability needs is unmeasured and open. Phase 7 note, 26 November 2026: AD-6 (batch 3) and PRD FR-68 (batch 2) now list the assertion check. ADR-IR1 §4.2 is not changed | Farah | `[OPEN]` |

## 11. Notes for the Phase 7 consistency pass

No other document is edited by this one.
- **PRD trust-boundaries table, issuer and executor rows.** They say customer-production API writes are still blocked by admission control. That does not hold for the AD-20 interim gate (TH-6). Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **TM-4 and TM-38.** TM-4 is decided as alternative A (T2). The gate verifies approver assertions, as FR-52 and the PRD trust-boundaries table say, so no PRD change is needed. `architecture.md` AD-6, FR-68's list of gate checks and ADR-IR1 §4.2 do not yet list that check. They need the amendment of TM-38. Phase 7 note, 26 November 2026: Applied in part in Phase 7. PRD FR-68 in batch 2 and AD-6 in batch 3. ADR-IR1 §4.2 is not changed.
- **FR-26 and the kill-switch flip record.** FR-26 says every flip of the customer kill switch is audited. Under option A in `privacy-review.md` §8.1, a flip during an audit outage is applied at once and its record is buffered. If the buffering component restarts before the record is persisted, the record is lost. The flip still takes effect, but the trail never shows it (RS-17). T7 now requires the buffer to be durable, so that a restart does not lose the record. The durable buffer is not designed yet (`privacy-review.md` PR-10). Until it exists, FR-26 is not fully met during an audit outage. This is a real limitation, not a wording issue. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 3. The durable buffer design stays PR-10, open.
- **AD-3 wording.** AD-3 and ADR-IR1 §4.2 say approvers sign the approval message. Under WebAuthn the signature covers the authenticator data and the hash of the client data JSON, which contains the message as its challenge. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 3.
- **DQ-3 and DQ-6.** `research/open-questions.md` still lists both as open for this document. AD-18 decides the rollback signing rule and AD-21 decides DQ-6. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 1.
- **R5-7.** The placement is accepted (T6, §7). PRD §10, the INS row, and PRD §15, the R5-7 row, still call the mapping provisional. They need updating to cite T6. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **PRD §10.** TS-1 to TS-22 are proposed additions. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 2.
- **TM-29.** A-5 and A-6 stay blocked until IB-1 and IB-2 are both solved (T4). `failure-catalogue.md` §10 now records IB-2 as blocking A-5 and A-6, together with IB-1, under T4. Phase 7 note, 26 November 2026: Applied in Phase 7, batch 3. Phase 7 note, 28 November 2026: this item said that §10 calls IB-2 "two separate points" for A-5 and A-6, not a block.
- **PRD §15.** V3-12, V3-13, V3-14 and V4-9 are wording and test-detail findings deferred to the architecture and threat-model documents. They are not addressed here.

## 12. Requirements cited

| ID | Name |
|---|---|
| FR-13 | Only allowlisted actions, no shell |
| FR-14 | Allowlist entry fields and single-source limit |
| FR-15 | One policy class, which model output cannot change |
| FR-26 | Customer kill switch |
| FR-33 | A minimal field list per hosted request type |
| FR-34 | Exact bytes of outgoing payloads in the audit trail |
| FR-35 | Logs are untrusted, and model input is limited |
| FR-37 | No data crosses between customers |
| FR-38 | Least privilege per component |
| FR-40 | Validation and signing of fleet rules |
| FR-41 | Fleet rule signature check |
| FR-42 | Fleet rules only narrow behaviour |
| FR-43 | Staged rollout and misfire halts |
| FR-52 | Approval tokens and approver signatures |
| FR-53 | Credential issuer checks |
| FR-54 | Signature check before anything runs |
| FR-55 | A stolen node agent credential cannot write |
| FR-56 | Staged, signed release path |
| FR-57 | Signing keys, revocation and key custody |
| FR-63 | Another controller manages the resource |
| FR-66 | Customer admin manages approvers and keys |
| FR-67 | The model chooses only among L1 options |
| FR-68 | Executor checks and the executor write gate |
| FR-69 | Every refusal audited |
| FR-70 | Controlled access to the audit trail |
| FR-71 | The privacy gateway is the single exit |
| FR-72 | Redaction gate and leak response for hosted mode |
| FR-73 | No tenant data in fleet rules |
| FR-77 | Fallback to L1 when a model is unavailable |
| FR-78 | Node actuator checks |
| FR-79 | Remediation lease |
| FR-80 | Outgoing approval requests and notifications |
| NFR-5 | Node agent resource limits |
| NFR-7 | Nightshift disk use per node |
| NFR-11 | Watchdog end-to-end checks |
| NFR-16 | Append-only trail with external anchors |
| NFR-19 | No action without an acknowledged audit record |
| NFR-20 | Independent execution records and reconciliation |
| NFR-22 | At most one controller acts |
| OOS-1 | No general shell |
| PT-10 | Model unavailable |
| PT-11 | Malicious log text |
| PT-14 | Unauthorised approver |
| PT-19 | Audit trail read records and tamper attempts |
| PT-24 | Compromised controller policy engine |
| PT-25 | Prompt-injection red-team corpus |
| PT-28 | Audit store unwritable |
| PT-30 | Approval sets, valid and misuse |
| PT-33 | Escalation triggers |
| PT-34 | Cross-boundary drain approvals |
| PT-35 | Executor write gate coverage |
| PT-36 | Relabelled authority class |
| PT-38 | Snapshot encoding and ownership |
| PT-39 | Policy and grant changes between approval and execution |
