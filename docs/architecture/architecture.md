# Nightshift architecture

| Status | |
|---|---|
| Source | The spine, `ARCHITECTURE-SPINE.md`, in the IR1 architecture folder under `_bmad-output/planning-artifacts/architecture/`, kept in the repository. Status draft |
| Proposed | Every item labelled `[PROPOSED]` |
| Accepted | Every item labelled `[ACCEPTED]` or `[ACCEPTED: ARCH]`. None is validated by Orvex |
| Built | Nothing |
| Tested | Nothing. Every test named here is planned |
| Still assumed | Every item labelled `[ASSUMPTION]` or `[GUESS]`, and every `[OPEN]` item |

## Summary

Nothing is built or tested. IB-1, IB-2 and IB-3 stay open `[ACCEPTED]`.

**What runs where (§4).**
- Per node: the node agent (its makeup `[PROPOSED]`), the node actuator, the SMART pod on OMK only `[ACCEPTED: ARCH]`, and the GPU device plugin on GPU nodes in local and hosted mode `[PROPOSED]` (CM-D1).
- Once per cluster: one cluster controller, at most one acting `[ACCEPTED: ARCH]`. One executor, one credential issuer and one privacy gateway `[ASSUMPTION]`. At least 2 executor write gates and one audit service `[ACCEPTED: ARCH]`. The execution-record reconciler `[ACCEPTED]`, placement `[OPEN]`. Nightshift Prometheus and the Sigstore policy-controller `[PROPOSED]`. The model server in local mode and Flux controllers `[ACCEPTED: ARCH]`. The model server also runs in hosted mode, for L2 only, while L3 goes to the hosted model (CM-D1 `[RULING]`).
- Centrally at Orvex: approval service, fleet rule pipeline and channel, release pipeline, key custody, watchdog, lease service and usage collection `[ACCEPTED]`. The rollout orchestrator is `[PROPOSED]`. Hosting is `[OPEN]`.

**What changes between OMK and EKS v1 (`deployment-models.md`).**
- One stack runs on both. Differences are limited to hardware signals, host access and cloud services `[ACCEPTED]`.
- EKS v1 means managed node groups on EC2 with Amazon Linux only `[ACCEPTED: ARCH]`. SMART runs on OMK only `[ACCEPTED: ARCH]`. Host actions on Amazon Linux are untested `[OPEN]`.
- The floor is Kubernetes 1.30 on both `[ACCEPTED]`. That OMK meets it is `[ASSUMPTION]`. OMK's CNI, storage class, versions and audit-log access are `[OPEN]`.

**What happens on failure (§12).**
- Audit service down: every action and credential issue stops `[ACCEPTED: ARCH]`. Executor or issuer down: every action stops `[ACCEPTED]`. Gate down: every Nightshift API write stops `[ACCEPTED: ARCH]`.
- Controller down: detection and proposals stop, kill switches keep working `[ACCEPTED]`. Model server down: L1 handles the incident `[ACCEPTED]`.
- Privacy gateway or lease service down: automatic actions continue until the 4 h `[GUESS]` lease lapses, then every action needs approval `[ACCEPTED]`.
- What never happens: no failure widens permissions or allows an action without an acknowledged audit record `[ACCEPTED: ARCH]`.

IB-1, IB-2 and IB-3 are open implementation blockers `[ACCEPTED]`. Nothing here solves any of them `[ACCEPTED]`.

## 1. Labels

- `[ACCEPTED]`: a decision recorded in PRD revision 8, an item in the IR1 confirmation list, Farah's Q1 to Q7 decisions, or one of the round-2 fixes R2-3, R2-4, R2-6 and R2-7. An ADR-IR1 round-2 fix counts as accepted only where PRD revision 8 carries the rule.
- `[ACCEPTED: ARCH]`: a decision of the technology and architecture rounds, recorded in `docs/architecture/technology-decisions.md`, the spine memlog, PRD §15 DC-1 to DC-8, or `research/open-questions.md` UA-8 to UA-11.
- `[ACCEPTED: FC]`: a decision of the failure catalogue round, recorded in `docs/reliability/failure-catalogue.md`.
- `[ACCEPTED: PRIV]`: a decision of the privacy review round, D1 to D14, recorded in `docs/security/privacy-review.md`.
- `[ACCEPTED: TM]`: a decision of the threat model round, T1 to T7, recorded in `docs/security/threat-model.md`.
- `[RULING]`: a decision of the cost round, recorded in `docs/economics/cost-model.md` §2.1, for example CM-D1 (Phase 7 note, 26 November 2026).
- A tag names a round of decisions and carries no date. None of these decisions is validated by Orvex. Accepted means decided as design, not implemented or tested.
- `[PROPOSED]`: a recommendation not yet accepted. This covers every technology-decisions recommendation Farah has not accepted, and every unconfirmed ADR-IR1 round-2 fix that PRD revision 8 does not carry.
- `[ASSUMPTION]`: a reading taken as a basis until confirmed.
- `[GUESS]`: a value with no evidence yet.
- `[OPEN]`: not decided.

## 2. Document set

The spine feeds four documents and five diagrams `[ACCEPTED: ARCH]`.

| Document | Holds |
|---|---|
| `architecture.md` (this document) | Paradigm, components, AD-1 to AD-4, AD-6 to AD-15, AD-20 to AD-22, AD-26, AD-27, conventions, stack, operational envelope, decisions, open items, items owned elsewhere |
| `deployment-models.md` | AD-16, AD-23, AD-24, OMK and EKS differences |
| `intelligence.md` | AD-25, L1 to L3, model serving |
| `safety-and-fleet-learning.md` | AD-5, AD-17, AD-18, AD-19, kill switches, short paths, rollout |
| `diagrams/system-context.mmd` | Nightshift, its people and Orvex central |
| `diagrams/component-architecture.mmd` | Components inside one cluster |
| `diagrams/deployment-omk.mmd` | Placement on OMK |
| `diagrams/deployment-eks.mmd` | Placement on EKS managed node groups |
| `diagrams/remediation-flow.mmd` | One action from detection to audit |

Every `[OPEN]` row of the spine's *Deferred* list appears in the open items table of the document that owns it. Rows owned outside these four documents appear in §15 *Items owned elsewhere* `[ACCEPTED: ARCH]`.

### Rendered diagrams

Each Mermaid source (`.mmd`) is the authority. The SVG and PNG files beside it are renders of that source, made with Mermaid CLI. A render shows the design. It does not validate it, and nothing it shows is built or tested. Phase 7 note, 28 November 2026: this subsection was added at delivery.

**System context.** Nightshift, its people and Orvex central. PNG: [`diagrams/system-context.png`](diagrams/system-context.png).

![System context](diagrams/system-context.svg)

**Component architecture.** Components inside one cluster. PNG: [`diagrams/component-architecture.png`](diagrams/component-architecture.png).

![Component architecture](diagrams/component-architecture.svg)

**Deployment on OMK.** PNG: [`diagrams/deployment-omk.png`](diagrams/deployment-omk.png).

![Deployment on OMK](diagrams/deployment-omk.svg)

**Deployment on EKS managed node groups.** PNG: [`diagrams/deployment-eks.png`](diagrams/deployment-eks.png).

![Deployment on EKS](diagrams/deployment-eks.svg)

**Remediation flow.** One action from detection to audit. PNG: [`diagrams/remediation-flow.png`](diagrams/remediation-flow.png).

![Remediation flow](diagrams/remediation-flow.svg)

## 3. Design paradigm

- Nightshift is an observe, decide and act loop `[ACCEPTED: ARCH]`.
- Observe is the node agent and the controller's detection modules. Decide is the controller with its advisory policy engine and the L1 to L3 intelligence levels. Act is the executor and the node actuator `[ACCEPTED]`.
- Four enforcement points form a boundary the loop cannot cross without their consent: the credential issuer, the executor, the executor write gate and the node actuator `[ACCEPTED: ARCH]`.
- Each enforcement point denies by default and checks every action itself. Decide never overrules an enforcement refusal, whatever observe and decide conclude `[ACCEPTED: ARCH]`.
- A refusal is audited and flows back to observe as a record, never as a retry that skips a check (FR-69, NFR-14) `[ACCEPTED]`. A refusal that comes from a Nightshift identity also alerts Orvex (FR-69) `[ACCEPTED]`.

**Dependency direction `[ACCEPTED: ARCH]`.** Decide depends on observe. Act depends on decide only for requests. No enforcement point depends on the controller's judgement. The kill-switch path does not depend on the controller.

See `diagrams/component-architecture.mmd` and `diagrams/remediation-flow.mmd`.

## 4. Components

AD-11 places each component at one scope, and nowhere else `[ACCEPTED]`. Replica counts are part of that rule.

**Per node `[ACCEPTED]` unless labelled**

| Component | Role | Count |
|---|---|---|
| Node agent | Read-only signals and platform-service logs | 1 per node. Its makeup, one pod with `node_exporter` and Fluent Bit, is `[PROPOSED]` |
| SMART pod (`smartctl_exporter`), OMK only | SMART reads, never privileged (AD-24) | 1 per node where it works `[ACCEPTED: ARCH]` |
| Node actuator | The only host writer, own identity, no shell | 1 per node |
| GPU device plugin | GPU nodes that serve the in-cluster model server | Local and hosted mode `[PROPOSED]`. Hosted mode keeps the GPU for L2 (CM-D1, `docs/economics/cost-model.md` §2.1) |

**Once per cluster**

| Component | Role | Count |
|---|---|---|
| Cluster controller | Observe and decide, read-only RBAC (AD-10) | 1, at most one acts (AD-13) `[ACCEPTED: ARCH]` |
| Executor | Only API writer, enforcement point | 1 `[ASSUMPTION]` |
| Credential issuer | Per-action credentials, enforcement point | 1 `[ASSUMPTION]` |
| Executor write gate | Admission webhook, enforcement point | At least 2 `[ACCEPTED: ARCH]` |
| Privacy gateway | The single exit (AD-22) | 1 `[ASSUMPTION]` |
| Audit service | Hash chain, intent records, epochs, single-use records, pushed and leased state (AD-12) | 1 `[ACCEPTED: ARCH]` |
| Execution-record reconciler (NFR-20) | Compares Nightshift's records with the API audit log and actuator logs (AD-26) | `[ACCEPTED]`. Count and placement `[OPEN]` |
| Nightshift Prometheus | Short-retention metrics, scrape status for coverage | 1 `[PROPOSED]` |
| Sigstore policy-controller | Image signature check in Nightshift namespaces | 1 or more `[PROPOSED]` |
| Model server | Local inference on the cluster's GPU. Local mode: L2 and L3. Hosted mode: L2 only. Eligible L3 requests, on services on the hosted allowlist, go to the hosted model through the privacy gateway (CM-D1, privacy-review D3, D10) | Local mode `[ACCEPTED: ARCH]`. Hosted mode, for L2: CM-D1 `[RULING]` (`docs/economics/cost-model.md` §2.1) |
| Flux controllers | Reference delivery design | 1 set, unless OD-15 replaces Flux `[ACCEPTED: ARCH]` |

**Centrally at Orvex `[ACCEPTED]`:** approval service, fleet rule pipeline and fleet rule channel, release pipeline, key custody, watchdog with its own dead-man alert, lease service and usage collection. The rollout orchestrator (AD-18) is `[PROPOSED]`. Where Orvex central runs, its provider, environments and operations are `[OPEN]`.

**AD-11 replicas.** The executor, credential issuer, privacy gateway and audit service run one replica each `[ASSUMPTION]`, except that the audit service's single replica is AD-26 `[ACCEPTED: ARCH]`. The controller has no standby in v1 `[ACCEPTED: ARCH]`.

**AD-11 priority (NFR-21).** The node agent, node actuator and executor run with guaranteed resources and a priority class that keeps them from being evicted before customer pods, and that never pre-empts running customer pods `[ACCEPTED]`. The mechanism is `[ASSUMPTION]`. `preemptionPolicy: Never` alone does not establish eviction ordering, so the ordering is unproven (TD-14, TD §9.2) `[OPEN]`.

### Where each AD lives

| AD | Title | Document |
|---|---|---|
| AD-1 to AD-4 | Authority class, approvals, binding, effective grant | This document §5 |
| AD-5 | Grants only tighten outside the release pipeline | `safety-and-fleet-learning.md` §3 |
| AD-6 | Independent enforcement and the executor write gate | This document §6 |
| AD-7 to AD-9 | Ownership, request state, Orvex keys | This document §5 |
| AD-10 | The loop never crosses the enforcement boundary | This document §6 |
| AD-11 | Where each component runs | This document §4 |
| AD-12, AD-13 | State owners, controller fencing | This document §7 |
| AD-14, AD-15 | Request contract, API login and RBAC | This document §6 |
| AD-16 | Kubernetes floor and supported platforms | `deployment-models.md` §2 |
| AD-17 to AD-19 | Signed artefacts, rollout, grant change during a step | `safety-and-fleet-learning.md` §4 to §6 |
| AD-20, AD-21 | Snapshot delivery, grant binding in v1 | This document §6 |
| AD-22 | One way out of the cluster | This document §8 |
| AD-23, AD-24 | Delivery and installer, node telemetry | `deployment-models.md` §3 and §4 |
| AD-25 | Intelligence stays behind L1 | `intelligence.md` §2 |
| AD-26 | Audit trail and anchors | This document §7 |
| AD-27 | Every failure fails safe | This document §9 |

## 5. Authority and approvals

### AD-1: Authority class follows live impact and target owner

- **Binds:** FR-23, FR-51, FR-52, FR-53, FR-68, FR-78
- **Prevents:** two components assigning different authority to the same action.
- **Rule:** Every approval-required action has exactly one authority class `[ACCEPTED]`:

  | Target owner (AD-7) | Impact *none* | Impact *affects customer production* |
  |---|---|---|
  | Orvex (platform service, node, host) | `orvex` | `cross-boundary` |
  | Customer, including managed databases and queues (Q5) | `customer`. A customer-owned target always counts as customer impact | `customer` |
  | Unknown or unresolvable | `cross-boundary`, path (b) only. No grant ever applies | `cross-boundary`, path (b) only. No grant ever applies |

  - **Unknown owner.** The unknown-owner row follows PRD §3 *Approver*: `cross-boundary`, path (b) only `[ACCEPTED]`.
  - **Impact** comes from one versioned impact classifier, shipped in the signed release and used by every enforcement point `[ACCEPTED]`.
  - **Classifier inputs.** The classifier's complete input list is versioned with the classifier. The read rights each enforcement point needs for that list go in the RBAC matrix `[ACCEPTED: ARCH]`.
  - **Missing inputs.** A classifier input a component cannot see counts as *affects customer production* `[ACCEPTED]`.
  - **Acceptance (ADR-IR1 C-1).** A component accepts an action only when the presented set satisfies the class **it** computes `[ACCEPTED]`:
    - a `customer` set satisfies `customer` only.
    - an `orvex` set satisfies `orvex` only.
    - a **path (b)** set (customer half plus a live Orvex-authority token with the Orvex approver's signature) satisfies `cross-boundary`, and also `orvex` or `customer`.
    - a **path (a)** set (customer half plus a `consent-sufficient` grant) satisfies `cross-boundary` **only**.
  - **Class changes and mismatches.** The class the component computes is compared with the class in the snapshot `[ACCEPTED]`:

    | Computed versus snapshot | Result |
    |---|---|
    | Same class | Accept, if the set satisfies it |
    | Different **owner** | Refuse. The request is cancelled (AD-7) |
    | Same owner, computed class **stricter** (`cross-boundary` where the snapshot says `orvex`) | Refuse. The request is cancelled and re-proposed (FR-24, AD-8) |
    | Same owner, computed class weaker (`orvex` where the snapshot says `cross-boundary`), with a **path (b)** set | Accept. Both halves are present. No cancel |
    | Same owner, computed class weaker, with a **path (a)** set | Refuse. The request is cancelled |

    These are the only class changes possible. A customer-owned target is always `customer`, an unknown owner is always `cross-boundary`, and `orvex` and `customer` differ by owner `[ACCEPTED]`.
  - **Test.** The acceptance rule is covered by the planned ADR-IR1 G14 and PRD PT-36 `[ACCEPTED]`.
  - **Scope.** Automatic actions (impact *none*, FR-51) are unchanged `[ACCEPTED]`.
  - **Single tenant (Q7, UA-7).** Every cluster is single-tenant, so "the customer" is one tenant `[ACCEPTED]`. Not validated by Orvex.

### AD-2: Each class names its required approvals

- **Binds:** FR-23, FR-52, FR-53, FR-68, FR-78, OOS-16
- **Prevents:** a customer key authorising an Orvex operation, an Orvex key authorising customer production, and the approval service authorising anything alone.

  | Class | Customer half | Orvex half |
  |---|---|---|
  | `customer` | Customer-authority token plus the customer approver's signature (FR-52) | Never required. An Orvex half never substitutes for the customer half |
  | `orvex` | Never sufficient. Present only inside a path (b) set (AD-1) | Orvex-authority token plus the Orvex approver's own signature (AD-9). A grant never satisfies this class |
  | `cross-boundary` | Customer-authority token plus the customer approver's signature | Either **(a)** an effective grant in mode `consent-sufficient`, which satisfies `cross-boundary` only, or **(b)** an Orvex-authority token plus the Orvex approver's own signature over the same snapshot |

- **Rule:**
  - The table above holds for every action `[ACCEPTED]`.
  - **Customer approval is mandatory** whenever customer production is affected (Q4, UA-4). This reads the Orvex brief's "a person" as "the customer's person" `[ACCEPTED]`. Not validated by Orvex.
  - **Path (b) is available** where AD-4 allows it `[ACCEPTED]`.
  - For a `customer`-class action, Orvex operators are informed and cannot approve. For a `cross-boundary` action, both chains are reminded, and an Orvex co-approval never replaces the customer's (FR-59) `[ACCEPTED]`.

### AD-3: Two-layer binding and one canonical snapshot

- **Binds:** FR-14, FR-24, FR-52, FR-54, FR-56, FR-57
- **Prevents:** replaying a grant or a signature onto another cluster, target or grant, components hashing different bytes, and an approval surviving a change to the grant it relies on.
- **Rule:**
  - **A grant** lives in the signed bundle. It names its grant ID and allowlist entry ID, one target class (a deterministic selector, AD-7), the mode and a validity period `[ACCEPTED]`.
    - Its identity is `(grant ID, grant content hash)`, and it never names a cluster. Granularity is one action per target class `[ACCEPTED]`.
    - **Grant content hash.** It is the SHA-256 of the grant record (schema identifier, grant ID, allowlist entry ID, target class, mode, validity period), encoded with the snapshot's deterministic CBOR profile (ADR §4.2). It excludes the policy version and other bundle metadata, signatures, audit fields, revocation state and fleet-rule tightening `[ACCEPTED]`. The selector definition is not covered in v1 (AD-21).
    - **Grant schema.** The schema identifier `nightshift.policy-grant.v1` and the validity fields `valid_from` and `valid_until` were decided at Phase 0 closure (`research/open-questions.md`) `[ACCEPTED]`.
    - **Duplicates.** The lookup key is (allowlist entry ID, target class). A bundle in which any lookup key or grant ID appears more than once is refused. The release pipeline refuses to sign it, and every component refuses to load it, as for a wrongly signed bundle (FR-52, FR-54). No component chooses between duplicates `[ACCEPTED]`. A component that refuses such a bundle audits the refusal (ADR-IR1 §4.2, FR-69) `[ACCEPTED]`.
  - **The decision snapshot** contains the PRD §3 *Decision snapshot* fields `[ACCEPTED]`. Holding them in the closed CDDL schema of ADR §4.2, which refuses unknown keys, is `[PROPOSED]` (R2-8). The fields are:
    - the PRD §3 fields: action ID, target, parameters, each precondition result, impact class and blast radius.
    - cluster ID, approval request ID, target owner, target class and authority class.
    - grant ID, grant content hash and the effective grant mode at proposal.
    - for drains and other evictions, the set of affected customer pods (namespace, name and UID).
    - `proposed_at`, `request_expires_at`, and a random `request_nonce` from the approval service. Its 16-byte length is `[PROPOSED]` (R2-9).
    - the policy version: the signed, monotonically increasing version of the bundle the snapshot was built against, recorded for audit only `[ACCEPTED]`.
    - the schema identifier `nightshift.decision-snapshot.v1`.

    That identifiers are ASCII and follow Kubernetes naming rules is `[PROPOSED]` (R2-12). The snapshot schema does not change `[ACCEPTED: ARCH]`.
  - **What an approver signs.** Each approver signs `["nightshift.approval.v1", half, snapshot_hash]`, where `half` is `"customer"` or `"orvex"`, in the same CBOR profile, so a signature for one half never verifies as the other `[PROPOSED]` (R2-10). How this maps to a WebAuthn challenge is IB-1 `[OPEN]`. The IB-1 candidate is in `docs/security/threat-model.md` §4 `[PROPOSED]`.
  - **Encoding.** CBOR under the RFC 8949 §4.2.1 core deterministic encoding requirements, plus the ADR §4.2 profile: no floating point, no tags, no null, text-string keys, integers within the signed 64-bit range, digests as byte strings, every schema field required `[ACCEPTED]`.
  - **Hash.** The snapshot hash is the SHA-256 of those bytes. Every component re-encodes the snapshot and recomputes the hash itself, and never trusts a hash or bytes it is handed. A decoder rejects input that does not re-encode to the identical bytes `[ACCEPTED]`.
  - **Three separate checks** `[ACCEPTED]`:
    - **Snapshot integrity and signatures** cover every field, including the policy version. An altered byte changes the hash, fails signature verification and is refused. Signature verification ships only once IB-1 is resolved `[OPEN]`.
    - **Decision binding.** Each component works out every bound field itself and compares it with the snapshot. Bound fields are all fields except the request identity and time fields and the policy version. The grant is bound by an exact match of grant ID, grant content hash and effective mode (AD-4).
    - **Policy version** is audit metadata only. No component compares it with its own bundle version, and a version change alone never refuses or cancels a request (AD-21).

    The approval service builds a snapshot once, at proposal, against the target cluster's deployed bundle (AD-21). No component rebuilds it from live state to compare hashes. A newer bundle therefore leaves the snapshot bytes, hash and signatures unchanged `[ACCEPTED]`.
  - **Live-derived bound fields (F5)** `[OPEN]`. Precondition results, blast radius, impact class and the affected-pod set come from live state, which can change between proposal and a step. How they are compared is not decided.
    - Safe direction: until it is decided, the binding rule above applies as written, and any difference refuses `[ACCEPTED]`. A drain whose pod set changes on a busy node is then refused, which fails safe `[ASSUMPTION]`.
    - Proposed subset rule, not applied: cluster, request, action, target, owner, target class and the grant triple are compared exactly. The class follows the AD-1 table. Live-derived fields are re-evaluated against the entry's own preconditions, and a live affected-pod set matches when it is a subset of the snapshot's set, so a pod outside the set is still refused (FR-68) `[PROPOSED]`.
  - **Rollback.** Because versions only increase, a rollback is published as the earlier content under a new, higher version. Unchanged grants keep their content hash `[ACCEPTED]`.
  - **Signatures.** Every signature covers the snapshot hash `[ACCEPTED]`.

### AD-4: Effective grant and fail-closed handling

- **Binds:** FR-42, FR-53, FR-54, FR-56, FR-65, FR-68, FR-78, FR-79
- **Prevents:** components disagreeing on grant state, and a release rollback restoring a revoked grant.
- **Rule:**
  - **New grants start strict (Q1).** Every new grant is issued in mode `co-approval-required`. It moves to `consent-sufficient` only through a later release, once incident data for that action and target class exists `[ACCEPTED]`. The evidence threshold is IB-3 `[OPEN]`.
  - **Effective grant.** It is the most restrictive of the bundle grant, any fleet-rule tightening (AD-5) and the grant revocation list `[ACCEPTED]`.
    - Every enforcement point looks up the grant **itself**, by (allowlist entry, target class), and does not rely on what the snapshot names. A revoked grant found by that lookup refuses both paths, whatever the snapshot says (FR-52) `[ACCEPTED]`.
    - The grant named in the snapshot must equal the lookup result: the same grant ID, grant content hash and effective mode, or `none` on both sides `[ACCEPTED]`.
      - A grant outside its validity period counts as `none` `[ACCEPTED]`.
      - A looser effective mode is a mismatch, as is a stricter one, including one caused by a fleet rule being added or lifted `[ACCEPTED]`.
      - A mismatch is a snapshot change. It cancels the **whole** request, including a complete path (b) set, and needs a new proposal and new approvals `[ACCEPTED]`.
    - The lookup runs at credential issue, at the start of each step, in the executor write gate on every write under an approval set (FR-68), and in the node actuator before each approved host action (FR-78, AD-6). The approval service runs the same lookup before issuing any token `[ACCEPTED]`.
    - The gate's lookup is not claimed as working until IB-2 is solved (AD-20). Until then the executor's step-start lookup is the mid-action check (AD-19) `[ACCEPTED: ARCH]`.
  - **The revocation list** only grows and is signed, with an `issued_at` time. It holds grant revocations and Orvex approver key revocations (AD-9). Its signing format is AD-17 `[ACCEPTED]`. It is the only way to revoke a grant. A fleet rule may only tighten a grant (AD-5) `[ACCEPTED: ARCH]`.
    - It is carried in every remediation lease (FR-79), pushed to online clusters, and kept outside the bundle, so a bundle rollback cannot restore a revoked grant `[ACCEPTED]`.
    - Inside the cluster it is held as AD-12 states. "The cluster's list version" is the highest list version the checking component has verified `[ACCEPTED: ARCH]`.
    - It counts as **fresh** for at most 15 min `[GUESS]` after its signed `issued_at` (FR-79). That makes the revocation window 15 min at most for a partitioned cluster, instead of the 4 h `[GUESS]` lease life `[ACCEPTED: ARCH]`.
    - Orvex central re-signs the list every 5 min `[GUESS]`, whether or not an entry changed. Freshness runs from the signed `issued_at` and is measured against the lease's trusted time source. When the push stream is down, the cluster polls every 5 min `[GUESS]` `[ACCEPTED: ARCH]`.
    - Withdrawing a grant is done by revoking it, never by deleting it. Revocation also blocks path (b) until a new grant ID is released `[ACCEPTED]`. To stop only the consent-sufficient path, tighten the grant to `co-approval-required` (AD-5) `[PROPOSED]` (R2-16).
  - **Promotion needs a threshold.** The release pipeline refuses any `consent-sufficient` grant until a promotion threshold is defined **and met** (IB-3). No grant is promoted until the failure catalogue exists and real incident data exists. Each promotion carries its evidence, needs human authorisation and 2-of-3 signatures, and follows staged rollout (FR-14, FR-56, AD-18) `[ACCEPTED]`.

  | Effective grant state | Path (a) | Path (b) |
  |---|---|---|
  | Bundle missing or invalid signature | refused | refused (nothing runs, FR-54) |
  | Snapshot names a different grant than the lookup finds (grant ID, content hash or effective mode differs) | refused (request cancelled) | refused (request cancelled) |
  | Newer policy version, grant ID, content hash and effective mode unchanged | as for the grant's state | as for the grant's state |
  | Grant expired at proposal (counts as no grant). This row applies only at proposal `[ACCEPTED: ARCH]` | refused | allowed |
  | Grant expires after proposal, while the request is pending or after tokens are issued (a mismatch) | refused (request cancelled) | refused (request cancelled) |
  | Grant expires during a step | AD-19 (DQ-4) applies `[ACCEPTED: ARCH]` | AD-19 (DQ-4) applies `[ACCEPTED: ARCH]` |
  | Grant revoked | refused | **refused** |
  | Mode `co-approval-required` (the starting mode) | refused | allowed |
  | No grant ever issued (Q2) | refused | allowed |
  | Owner unknown (AD-1, PRD §3 *Approver*) | refused (no grant ever applies) | allowed |
  | Revocation list not fresh (older than 15 min `[GUESS]`) or unreadable | refused | allowed only if the token set carries a signed revocation-list version at least as new as the cluster's, and a check time inside the token validity (FR-79). This trusts the approval service's list check |

  - The table above is `[ACCEPTED]`, except the rows labelled otherwise.
  - **Kill switches.** The Orvex kill switch (FR-65) and the customer kill switch (FR-26) are not grant states. While either is on, the action is refused in every class `[ACCEPTED]`. Their checkpoints and effects are in `safety-and-fleet-learning.md` §2.
  - **No state** ever makes a customer approval alone sufficient for a `cross-boundary` action `[ACCEPTED]`.

### AD-7: One source for target owner and target class

- **Binds:** AD-1, AD-3, AD-6, FR-51, FR-68, FR-78
- **Prevents:** components resolving ownership differently, and a relabelled object moving into a looser class.
- **Rule:**
  - **Source.** Owner and target class come only from the signed bundle's ownership map and deterministic target-class selectors. They never come from labels or annotations a customer or a cluster admin can change `[ACCEPTED]`.
  - **Managed services.** Managed databases and queues are **customer-owned** (Q5) `[ACCEPTED]`.
  - **Unresolved owner.** A target no definition resolves has owner *unknown* (AD-1) `[ACCEPTED]`.
  - **Binding and refusal.** Owner and class are bound in the snapshot. Every enforcement point resolves them again. An owner mismatch is always refused. A class mismatch follows the AD-1 table `[ACCEPTED]`.
  - **Selector changes** are release changes (AD-21) `[ACCEPTED: ARCH]`.
  - **Never evictable by Nightshift.** The ownership map marks the executor write gate pods as never evictable by Nightshift (R2-7) `[ACCEPTED]`. The same mark covers the audit service, the executor, the credential issuer and the privacy gateway `[ACCEPTED: ARCH]`.

### AD-8: Request state, single use and clocks

- **Binds:** FR-24, FR-52, FR-53, FR-59, NFR-14
- **Prevents:** a set being used twice or never, partial reuse of a set, and two-chain sets expiring before they are complete.
- **Rule:**
  - **Request state.** The approval service alone moves a request between states. Enforcement points refuse and report. A reported snapshot change, or a revocation affecting the snapshot's grant, makes the approval service cancel the request. This covers any change of the grant or its effective mode, and the grant's expiry (AD-3, AD-4). The whole request is cancelled, including a complete path (b) set. A policy version change alone cancels nothing `[ACCEPTED]`.
  - **Refusals and re-proposal.** The refusing component writes an audit record. The executor reports the refusal to the approval service through the privacy gateway. The controller re-proposes after a cancel `[ACCEPTED: ARCH]`.
  - **Multi-member sets.** The approval service releases no token until the set is complete. Token validity starts at completion and is bounded by the request's 60 min `[GUESS]` expiry. A denial on either chain denies the set `[ACCEPTED]`.
  - **Lifetimes.** An approval token expires within 15 min `[GUESS]` of issue (FR-52). A write credential expires within 15 min `[GUESS]` (FR-53) `[ACCEPTED]`.
  - **Single use.**
    - Single use is counted only by the issuer, at credential issue, in a durable per-cluster record keyed by approval request ID. The record's home is AD-12 `[ACCEPTED]`.
    - The record is also indexed by cluster, action and target `[ACCEPTED: ARCH]`.
    - Every member of a set is single use, and is consumed with its set `[ACCEPTED]`.
    - A retry with the same NFR-14 idempotency key gets the same credential `[ACCEPTED]`.
    - A multi-write action, such as an A-6 drain, uses one credential. The executor and the actuator check that the credential refers to a consumed, unexpired set `[ACCEPTED]`. Until IB-2 is solved, the gate checks only that a consumed set or automatic credential exists for this cluster, action and target (AD-20) `[ACCEPTED: ARCH]`. Phase 7 note, 26 November 2026: under T2 this limit lasts until IB-1 and IB-2 are both solved `[ACCEPTED: TM]`.
    - When an action reaches a terminal or safe state, the executor appends an *action closed* record (AD-12) `[ACCEPTED: ARCH]`. The issuer and the actuator read it. Once it exists, the issuer issues no new credential for that request, and the actuator runs no further host command for it. The gate does not read it `[ACCEPTED: ARCH]`.
  - **Time.** Checks run at credential issue and at the start of each step. Grant validity uses the trusted time source of the lease (FR-79) `[ACCEPTED]`. Which lifetime each enforcement point checks, the clock each uses, and the skew tolerance are `[OPEN]` (F17).

### AD-9: Orvex approver keys ship in the signed release (Q3)

- **Binds:** FR-23, FR-52, FR-53, FR-56, FR-57, FR-68, FR-78, OQ-17
- **Prevents:** the approval service authorising an Orvex half by itself, and a customer key satisfying an Orvex half (or the reverse).
- **Rule:**
  - **Pinning.** The public keys of authorised Orvex approvers are pinned in the signed release `[ACCEPTED]`.
  - **Signing.** Each Orvex approver signs the snapshot hash with their own key. Enforcement points verify an Orvex half only against release-pinned Orvex keys, and a customer half only against customer-pinned keys (AD-12) `[ACCEPTED]`.
  - **Roster changes.** Adding an Orvex approver key is a full release change (FR-56). Planned removal is too `[ACCEPTED]`.
  - **Fast revocation.** A compromised Orvex approver key is revoked by a signed entry on the append-only revocation list carried in the lease (AD-4) `[ACCEPTED]`.
    - The entry needs 2-of-3 signatures (FR-57, AD-17) `[ACCEPTED]`.
    - It can only **remove** trust. There is no entry type that adds a key, restores a revoked one, or deletes an entry, so a revoked key ID never verifies again. A replacement needs a new key ID through a full release `[ACCEPTED]`.
    - **Enforcement.** Every enforcement point and the approval service refuse any Orvex half signed by a revoked key, including sets already issued `[ACCEPTED]`. In the cluster this depends on signature verification, which ships only once IB-1 is resolved `[OPEN]`.
    - **Stale list.** When the list is not fresh (AD-4), an Orvex half is accepted only from a token set carrying a signed list version no older than the cluster's (FR-79) `[ACCEPTED]`.
    - **Residual risk.** A compromised 2-of-3 revocation quorum can revoke legitimate approvers and stall every Orvex half until a release adds new keys. It cannot grant any approval (ADR-IR1 §5) `[ACCEPTED]`.

## 6. Enforcement

### AD-6: Independent enforcement and the executor write gate (Q6)

- **Binds:** FR-53, FR-68, FR-78, trust boundaries table
- **Prevents:** a single compromised component deciding authority for an API write.
- **Rule:**
  - **Three in-cluster checks.** The issuer, the executor and the actuator each evaluate AD-1 to AD-4 and AD-9 themselves `[ACCEPTED]`.
    - Each uses its own verified copy of the signed bundle and the revocation list it holds, and verifies the snapshot's integrity and signatures before using any field `[ACCEPTED]`. Signature verification ships only once IB-1 is resolved `[OPEN]`.
    - The actuator does this before each approved host action (FR-78 (g)). How it receives the snapshot bytes is AD-20 `[ASSUMPTION]`.
  - **The executor write gate** is a validating admission webhook with `failurePolicy: Fail`. Its `matchConditions` restrict it to requests whose `request.userInfo` is the executor identity. That identity is the only identity on issuer-minted credentials, and there is exactly one per cluster `[ACCEPTED]`.
  - **What it gates:** every write by that identity, using rules `resources: ["*", "*/*"]` with operations CREATE, UPDATE, DELETE and CONNECT, both cluster-scoped and namespaced. CONNECT is the admission operation for `pods/exec` and `pods/attach` (ADR-IR1 C-2) `[ACCEPTED]`. This covers Node UPDATE (cordon and uncordon, a PATCH is admitted as an UPDATE), `pods/eviction` CREATE, `pods` DELETE and every other resource and subresource. It denies by default any write that does not map to an allowlisted action `[ACCEPTED]`.
  - **Write signatures.** Each allowlist entry declares the write signatures it may make, and no two entries' signatures overlap. The gate maps a raw write to an entry by its signature. A write that maps to no signature is denied `[ACCEPTED: ARCH]`. The signatures themselves are `[PROPOSED]` in `failure-catalogue.md` section 6. Their name-pattern source (FC-3) and the host command strings (FC-1) stay `[OPEN]`. Phase 7 note, 28 November 2026: this sentence said that the signatures are `[OPEN]`.
  - **What it checks** (FR-68) `[ACCEPTED]`:
    - ownership, from the signed ownership map (AD-7), never from namespace labels.
    - impact, from the shared classifier, on live state.
    - that a consumed approval set or automatic credential exists in the issuer's single-use record for this cluster, action and target, inside its validity (AD-12).
    - for an eviction, that the pod is in the snapshot's affected-pod set (FR-68).
    - for a write under an approval set, the approver assertions, verified against the pinned approver keys (FR-52). This is Farah's decision T2 (`docs/security/threat-model.md` §4) `[ACCEPTED: TM]`. Signature verification ships only once IB-1 is resolved `[OPEN]`.
    - for a write under an approval set, the grant: the snapshot's integrity (its re-encoded hash must equal the consumed set's snapshot hash), its own lookup in its own verified copy of the signed bundle, the revocation list and fleet-rule tightening it holds with the AD-4 stale-list rule, and the AD-4 match rule. This check is not claimed as working until IB-2 is solved (AD-20).

    Until IB-2 is solved, the gate claims only the checks in AD-20 `[ACCEPTED: ARCH]`. Under T2 the interim limit lasts until IB-1 and IB-2 are both solved. Until then the gate does not claim the affected-pod-set check, the grant check or the assertion check `[ACCEPTED: TM]` (Phase 7 note, 26 November 2026).
  - **Executor rights.** The executor identity's RBAC grants no rights on `admissionregistration.k8s.io`, `rbac.authorization.k8s.io` or `certificates.k8s.io`, on impersonation or Namespace writes, or on `pods/exec`, `pods/attach`, `pods/portforward`, `nodes/proxy` or `services/proxy`. It therefore cannot remove or rewire its own gate `[ACCEPTED]`.
  - **Two layers.** Interactive and proxy subresources are blocked twice: RBAC denies them, and admission gates them through CONNECT. Neither layer alone is relied on `[ACCEPTED]`.
  - **Gate availability (R2-7).** At least 2 replicas, a PodDisruptionBudget and anti-affinity. Gate pods are in the ownership map as never evictable by Nightshift (AD-7). An action left partial by a gate outage stops in its declared safe state and is escalated (AD-19) `[ACCEPTED: ARCH]`. These measures reduce outages and do not remove them `[ACCEPTED: ARCH]`.
  - **What it never sees.** Kubelet and other identities never call it, so a webhook outage cannot block their Node updates, provided the match conditions are total `[ACCEPTED]`.
  - **Version requirement.** The floor is Kubernetes 1.30 (R2-6) `[ACCEPTED]`. Below it, no API-write action runs (AD-16) `[ACCEPTED: ARCH]`. Version facts and platform scope are in `deployment-models.md`.
  - **Residual risk.** See the ADR-IR1 §6 residual-risk table. In particular, a cluster admin can remove or alter the webhook (OQ-23) `[ACCEPTED]`.

### AD-10: The loop never crosses the enforcement boundary

- **Binds:** FR-38, FR-53, FR-55, FR-68, FR-78, trust boundaries table
- **Prevents:** a decide-stage component acting, or a component gaining another's rights.
- **Rule:**
  - The controller holds read-only RBAC: `get`, `list` and `watch` on the objects it observes and the owner kinds FR-63 needs. It holds no write verb, no Lease and no Secret read `[ACCEPTED: ARCH]`.
  - The node agent holds read-only rights, and no component accepts its credential for a write (FR-55) `[ACCEPTED]`.
  - Only the executor writes cluster state through the Kubernetes API, and only the node actuator writes on a host (FR-68, FR-78) `[ACCEPTED]`.
  - No technology or deployment merges the controller, executor, credential issuer, executor write gate and node actuator, or gives one of them another's rights (TD P1) `[PROPOSED]`. The separation it protects is PRD §3 *Components*, FR-53, FR-55, FR-68 and FR-78 `[ACCEPTED]`.
  - Nightshift never updates itself (TD §3.12) `[ACCEPTED: ARCH]`.
  - The controller's policy class is advisory. The executor's evaluation of the same signed bundle is authoritative. A disagreement is a refusal plus an Orvex alert `[ACCEPTED]`.
  - **Safety controls.** The executor enforces one lock per resource, a 10 min `[GUESS]` cooldown after any change on a resource, and at most 2 `[GUESS]` automatic attempts per target per 24 h `[GUESS]` (FR-19). At most 1 `[GUESS]` automatic action runs at a time per cluster. Before taking a lock, the executor checks that the new action's blast radius does not overlap a running action or pending rollback (FR-61) `[ACCEPTED]`.
  - **Fleet rate.** Across the fleet, one fleet rule's actions start on at most 5% `[GUESS]` of clusters per hour, with a random start delay (FR-61) `[ACCEPTED]`.
  - The checking logic lives in one shared Go policy core library: the impact classifier, the snapshot encoder and decoder, authority-class computation, grant lookup and duplicate-key refusal, the effective-mode rule and the detection-only check. Its mitigation is PT-38's second-language encoder and DQ-7's grant-hash test vectors, which are test-time checks only `[ACCEPTED: ARCH]`.
  - **Common-mode residual risk** (TD §7). A bug in the shared library is present in the issuer, executor, gate and actuator at once. If it wrongly accepts an action, every checker that links it accepts it in the same way, and the layered checks give no protection against that bug. The controller and executor disagreement check cannot surface a bug both share. This is a residual risk for `docs/security/threat-model.md` `[ACCEPTED: ARCH]`.

### AD-14: The action request contract

- **Binds:** FR-40, FR-53, FR-68, NFR-14, NFR-22
- **Prevents:** the controller and the executor disagreeing on what a request carries.
- **Rule:**
  - A controller to executor action request carries the action ID, target, parameters, idempotency key, fencing epoch, the controller's advisory policy class, and for approval-required actions the decision snapshot bytes and approval set `[ACCEPTED: ARCH]`.
  - The advisory policy class takes one of the PRD §3 values: *automatic*, *approval required* or *forbidden* `[ACCEPTED: ARCH]`.
  - **Idempotency key.** It is a hash of the cluster, incident, action, target and step `[ACCEPTED: ARCH]`.
  - **After failover.** A controller that takes a new epoch reconciles open intent records before acting `[ACCEPTED: ARCH]`.
  - It also carries a trigger field: L1's own detection, or one fleet-rule ID `[ACCEPTED: ARCH]`.
  - The executor and the issuer each refuse and audit an action whose trigger is a detection-only rule or an unknown rule ID (FR-40, FR-53, FR-68) `[ACCEPTED: ARCH]`.
  - **Limit.** A compromised controller that leaves out the trigger citation is not caught by this check (TD-12, TD §9.2) `[ACCEPTED: ARCH]`.
  - How the trigger is bound into the credential or the snapshot, and whether the gate and the actuator also check it, are OD-22 `[OPEN]`.
  - The field lists of the executor to issuer request and the executor to actuator command are `[OPEN]` (F12).
  - The snapshot schema does not change `[ACCEPTED: ARCH]`.

### AD-15: Kubernetes API login and RBAC

- **Binds:** FR-38, FR-53, FR-68
- **Prevents:** a COSE credential presented as an API login, and unlisted RBAC rights.
- **Rule:**
  - The executor logs in to the Kubernetes API with a short-lived service account token from TokenRequest, minted by the credential issuer for the executor ServiceAccount, one per action. The executor pod does not auto-mount a token `[ACCEPTED: ARCH]`.
  - The issuer's `create` on `serviceaccounts/token` is limited by `resourceNames` to the executor ServiceAccount `[ACCEPTED: ARCH]`.
  - The issuer's COSE_Sign1 record is Nightshift's internal authorisation record for one action. The executor, the actuator and the gate read it. It is not an API login `[ACCEPTED: ARCH]`.
  - A token carries the whole RBAC of the executor ServiceAccount and can be used more than once in its life. Only the gate can scope it to one action, which depends on IB-2 `[ACCEPTED: ARCH]`.
  - **Residual risk for the threat model.** A compromised executor and a compromised gate together can write for the life of one token. This narrows ADR-IR1 R2-19, which says they still need an issuer credential `[ACCEPTED: ARCH]`.
  - FR-38 inspection allows, and the RBAC matrix lists, `create` on `tokenreviews` and `subjectaccessreviews` (they store nothing) and the issuer's limited `serviceaccounts/token` create `[ACCEPTED: ARCH]`.
  - In-cluster components authenticate each other with audience-bound projected ServiceAccount tokens checked by TokenReview, and use TLS from a Nightshift-internal CA `[PROPOSED]`.

### AD-20: Snapshot delivery to the gate and the actuator (DQ-5, IB-2)

- **Binds:** FR-52, FR-68, FR-78, DQ-5, IB-2
- **Prevents:** a gate or actuator trusting the executor's claim that a set is valid.
- **Rule:**
  - The executor's gRPC command over mutual TLS carries the snapshot bytes for an approved host action `[ASSUMPTION]`.
  - The actuator re-encodes the snapshot, recomputes the hash, verifies the signatures (blocked by IB-1) and applies the grant rule from its own copy of the signed bundle. It never trusts the executor's statement. Altered bytes fail the hash and signature checks. Withheld bytes mean refusal `[ACCEPTED: ARCH]`. DQ-5 stays `[OPEN]` for the actuator until tested.
  - How the gate gets the snapshot is `[OPEN]` and tied to IB-2. Working assumption: the gate reads the consumed set's snapshot from the audit service, by cluster, action and target, from the record the issuer wrote. This is usable only once IB-2 gives the gate a reliable lookup key `[ASSUMPTION]`.
  - The service account token ID binding is a candidate for IB-2 only. It is stable from Kubernetes 1.32, and beta and on by default from 1.30 `[PROPOSED]`.
  - Until IB-2 is solved, the gate claims only ownership from the signed map, live impact, and the existence of a consumed set or automatic credential for this cluster, action and target. Its grant check is not claimed as working. A gate that cannot find the snapshot refuses the write `[ACCEPTED: ARCH]`. Phase 7 note, 26 November 2026: under T2 this limit lasts until IB-1 and IB-2 are both solved `[ACCEPTED: TM]`.
  - No snapshot field is added to the AdmissionReview `[ACCEPTED: ARCH]`.

### AD-21: Grant binding in v1 (DQ-1, DQ-2, DQ-6)

- **Binds:** FR-52, FR-56, AD-3, AD-7
- **Prevents:** components differing on what a grant hash covers, which bundle a snapshot uses, and version comparisons.
- **Rule:**
  - The grant hash does not cover the selector definition in v1. Selector changes are release changes (DQ-1) `[ACCEPTED: ARCH]`.
  - The approval service builds the snapshot against the target cluster's deployed bundle (DQ-2) `[ACCEPTED: ARCH]`.
  - That bundle is the last bundle version the cluster reported through the privacy gateway. A difference in bundle version between the cluster's checkers is caught by the grant comparison (AD-4) `[ACCEPTED: ARCH]`.
  - There is no minimum policy version check. The policy version stays audit metadata (DQ-6) `[ACCEPTED: ARCH]`.

## 7. Shared state, fencing and audit

### AD-12: One owner for each piece of shared state

- **Binds:** FR-26, FR-53, FR-66, NFR-14, NFR-16, NFR-19, NFR-22, AD-8
- **Prevents:** two writers of the same record, and components reading state from different places.
- **Rule:**
  - The audit service alone holds the audit trail's SQLite hash chain, intent records (NFR-14), the controller's fencing epochs (AD-13) and the issuer's single-use records `[ACCEPTED: ARCH]`.
  - The audit service offers only append and read. No API exists to update or delete a record `[ACCEPTED: ARCH]`.
  - **Internal expiry.** The audit service itself expires payload bytes on their own timers and whole anchored segments after both anchors are confirmed, with the expiry record written first (privacy-review D2, D12) `[ACCEPTED: PRIV]`. This is not an API, and no update or delete API is added. Farah's Phase 7 ruling adds this to AD-12 (Phase 7 note, 26 November 2026). It is decided by design, not tested.
  - The credential issuer is the only writer of single-use records. It writes one at credential issue, keyed by approval request ID and indexed by cluster, action and target (AD-8). The audit service checks the writer by TokenReview. The executor, the gate and the actuator only read these records from the audit service `[ACCEPTED: ARCH]`. The TokenReview check depends on AD-15's in-cluster authentication, which is `[PROPOSED]`.
  - **Pushed and leased state.** The privacy gateway fetches the remediation lease, the revocation list, the hold-state document and the Orvex kill-switch state from Orvex central, and writes them to the audit service. Each checking component reads them there and verifies their signatures itself. If an update is withheld, the copy goes stale, and a stale copy means refusal under AD-4, AD-17 and FR-79 `[ACCEPTED: ARCH]`.
  - **Action records.** The audit service also holds:
    - the *action closed* record, written by the executor when an action reaches a terminal or safe state, and read by the issuer and the actuator. The gate does not read it (AD-8) `[ACCEPTED: ARCH]`.
    - a shared *action halted* record, written by the executor and read by the issuer and the actuator before the next credential or host command (AD-19) `[ACCEPTED: ARCH]`.
  - **Record authority for dedupe.** The audit service record is authoritative for decisions and credentials. The actuator's node-local execution record is authoritative for executed host actions. Dedupe and reconciliation check both, by idempotency key (AD-14) `[ACCEPTED: ARCH]`.
  - The customer kill-switch state is a namespaced custom resource in the Nightshift namespace. Only the customer admin role writes it, except a holder of cluster-admin (OQ-23). The executor and the node actuator read it and act on nothing if they cannot read it. The issuer also checks both kill switches at credential issue. It reads the customer switch from the resource and the Orvex switch from the audit service copy. The gate does not read either switch. Every flip is audited, anchored and notified to Orvex `[ACCEPTED: ARCH]`. During an audit service outage a flip takes effect at once. The executor and the actuators buffer its record and write it when the audit service returns (privacy-review D6) `[ACCEPTED: PRIV]`. That buffer must be durable, so that a restart does not lose the record (threat-model T7) `[ACCEPTED: TM]`. The durable buffer design is `[OPEN]` (privacy-review PR-10). Until it exists, FR-26 is not fully met during an audit outage. Its exact kind and name are `[OPEN]`. Customers are assumed to use it through an API (OQ-13) `[ASSUMPTION]`.
  - **Customer approver keys.** They live in a custom resource in the Nightshift namespace, writable only by the customer admin role. A holder of cluster-admin stays the OQ-23 residual risk `[ACCEPTED: ARCH]`. Its exact kind and name are not stated `[OPEN]`.
    - Only a customer admin role manages the customer's approvers, their pinned keys and the escalation chain. Changes need re-authentication. Any change to the pinned keys is audited as its own hash-chain record, anchored, and notified to the previous approvers, the customer admin and Orvex. No Orvex identity without cluster-admin can add or change a customer approver or key (FR-66) `[ACCEPTED]`.
    - Any Orvex break-glass use of cluster-admin is audited, anchored and notified to the customer (FR-66) `[ASSUMPTION]`.
  - The approval service at Orvex central alone owns approval request state (AD-8) `[ACCEPTED]`.
  - **Tenant scope at central.** Orvex central enforces tenant-scoped authorisation on every API (FR-37). Approval tokens are signed with per-tenant keys that no cluster holds, and customer-authority and Orvex-authority tokens use separate keys (FR-52, FR-57) `[ACCEPTED]`.

### AD-13: Controller fencing (NFR-22)

- **Binds:** NFR-14, NFR-19, NFR-22, FR-19, FR-61
- **Prevents:** two controllers acting at the same time.
- **Rule:** This is a design to be specified here and tested by the NFR-22 failover test. It is not proven `[ACCEPTED: ARCH]`.
  - At most one controller acts, through a fencing epoch from the audit service. The audit service stores epochs durably and issues them in strictly increasing order `[ACCEPTED: ARCH]`.
  - Each epoch has a time to live of 60 s `[GUESS]`. The controller renews it every 15 s `[GUESS]`. The renewal interval stays below the time to live with room for at least three attempts. A change to one value means rechecking the other `[ACCEPTED: ARCH]`.
  - Epochs are append-only records. An epoch expires at its issue record's time plus the time to live. Nothing is deleted `[ACCEPTED: ARCH]`.
  - A new controller waits for the previous epoch to expire, unless the Kubernetes API reports the old controller pod deleted or reports a different pod UID. A name match is not enough. If the API is unreadable, the new controller waits the full time to live `[ACCEPTED: ARCH]`.
  - That check only shortens the wait. A pod confirmed gone through the API can still run briefly on an unreachable node `[ACCEPTED: ARCH]`.
  - **Failover time.** Failover is the 60 s `[GUESS]` epoch wait plus the time Kubernetes takes to replace the controller pod. There is no standby controller in v1. Replacement time is `[OPEN]` and unmeasured `[ACCEPTED: ARCH]`.
  - The epoch check covers only action-related writes: intent records, action requests to the executor and approval requests. The audit service rejects these from a non-current epoch. The executor and the issuer reject any request with an epoch lower than the highest they have accepted `[ACCEPTED: ARCH]`.
  - The executor and the issuer read the highest accepted epoch from the audit service when they start, and refuse every request if they cannot read it `[ACCEPTED: ARCH]`.
  - Detection, prediction, warning, incident and read records are accepted without a current epoch, because they change nothing in the cluster `[ACCEPTED: ARCH]`. During an audit service outage they cannot be written, and AD-26 applies `[ACCEPTED: ARCH]`.
  - Every audit record carries the controller instance identity and the epoch held at write time, or `none` during the wait `[ACCEPTED: ARCH]`. Observation records carry the epoch held, or `none` `[ACCEPTED: ARCH]`. The executor, the issuer, the gate and the actuator write the epoch of the request they are serving, copied from the action request. Records they write with no request carry `none`. The audit service checks the epoch only on the controller's action-related writes `[ACCEPTED: ARCH]`.
  - The controller instance identity is the pod name plus the pod UID `[ACCEPTED: ARCH]`.
  - NFR-19 forbids any action without an acknowledged audit record. The design is meant to stop a stale controller from acting, which the NFR-22 failover test must show `[ACCEPTED: ARCH]`.
  - While an old controller is unreachable but running, two controllers may write incident records for the same signal. Neither can act without a current epoch. FR-62 grouping puts the duplicates under one parent incident. Once one controller holds the current epoch, only it opens new incidents `[ACCEPTED: ARCH]`. FR-62 is a Should, and if it is cut the duplicates stay separate `[ACCEPTED]`. The trail may briefly show two observations of the same signal `[ACCEPTED: ARCH]`.
  - The NFR-22 failover test also checks that no action runs twice and that duplicate incident records group under one parent `[ACCEPTED: ARCH]`.
  - During the wait, detection, warnings and the audit trail continue, and the kill-switch path does not depend on the controller `[ACCEPTED: ARCH]`.

### AD-26: Audit trail and anchors

- **Binds:** FR-34, FR-66, NFR-15, NFR-16, NFR-17, NFR-19, NFR-20
- **Prevents:** an action without a durable record, and an unchecked trail.
- **Rule:**
  - The audit trail is a SQLite hash chain held by the audit service, one replica. Each record carries the SHA-256 of the previous record `[ACCEPTED: ARCH]`. Its storage on a PersistentVolume is `[PROPOSED]`.
  - **Audit content.** Every decision, refusal and execution is audited with the class, owner, target class, grant ID and hash, effective mode, path and every approver identity. The trail also keeps the snapshot bytes (FR-69, NFR-15) `[PROPOSED]`.
  - **Independent execution records (NFR-20).** The executor and each node actuator write their own execution records, independently of the controller. A reconciler compares Nightshift's records with the Kubernetes API audit log and the actuators' node-local logs, where readable. Any Nightshift write without a matching record alerts Orvex and the customer `[ACCEPTED]`. Where neither source is readable, a compromised executor could act unrecorded (OQ-19) `[ACCEPTED]`.
  - The chain head is anchored at Orvex central and at the customer sink at least every 5 min `[GUESS]`, through the privacy gateway (NFR-16) `[ACCEPTED]`. The recommended sink is S3-compatible storage with Object Lock in compliance mode, or Ceph RGW Object Lock on OMK where available `[PROPOSED]`.
  - The customer reads the trail within 1 min `[GUESS]` of each record (NFR-17) `[ACCEPTED]`.
  - If a record cannot be durably written and acknowledged, the action it records does not run (NFR-19) `[ACCEPTED]`.
  - The audit service keeps one replica. Its outage stops every action and credential issue. That is the safe failure, and its cost is that self-healing stops for the outage `[ACCEPTED: ARCH]`.
  - **During an audit service outage**, every write to the audit service stops, including observation records. Detection continues in memory. Read records buffer under NFR-19. Incident and warning records buffer in the controller within the NFR-7 cap. Actions stop `[ACCEPTED: ARCH]`. The buffer size is `[OPEN]`.
  - Anchors detect later rewriting of anchored records only, not omission. A cluster admin can stop or alter the trail (NFR-16, OQ-23) `[ACCEPTED]`. Reconciliation against the Kubernetes API audit log depends on OQ-19 `[OPEN]`.

## 8. One way out

### AD-22: One way out of the cluster

- **Binds:** FR-31, FR-34, FR-71, FR-80, NFR-8
- **Prevents:** a component sending data outside the cluster unrecorded.
- **Rule:**
  - Every byte Nightshift sends outside the cluster leaves through the privacy gateway: to a hosted model, to Orvex central, to the approval service and notification channels, to the watchdog and to the customer anchor sink (FR-71) `[ACCEPTED]`. Meeting it depends on the `[PROPOSED]` items below and on OD-16 `[OPEN]`.
  - Every connection is opened by the cluster, outbound. No inbound port is opened in customer clusters `[PROPOSED]`.
  - Central pushes (Orvex kill switch, rule revocations, the revocation list, the hold-state document and lease renewal) arrive over cluster-initiated gRPC streams with mutual TLS `[PROPOSED]`. The privacy gateway fetches them and writes them to the audit service (AD-12) `[ACCEPTED: ARCH]`. If a stream is down, the cluster polls every 5 min `[GUESS]`, and the lease is the backstop `[ACCEPTED: ARCH]`.
  - **What leaves.** Approval requests and notifications that leave the cluster carry only L1-generated fields and links back to the in-cluster audit trail. Model text is untrusted. It appears only in the in-cluster view, marked as untrusted, and never in a message that leaves the cluster (FR-67, FR-80) `[ACCEPTED]`.
  - A default-deny egress NetworkPolicy covers every Nightshift namespace. Only the privacy gateway may leave. The local model server has no egress `[PROPOSED]`. Enforcement depends on the CNI (OD-16) `[OPEN]`. Core NetworkPolicy has no FQDN peers, so restricting the gateway by name is also OD-16 `[OPEN]`.
  - How Flux's registry traffic passes the gateway is `[OPEN]`.

See `diagrams/system-context.mmd`.

## 9. Failure

### AD-27: Every failure fails safe

- **Binds:** NFR-10, NFR-12, NFR-19, FR-26, FR-65, FR-79
- **Prevents:** a failure path that widens permissions or acts without a record.
- **Rule:**
  - No failure of any component widens permissions or allows an action without an acknowledged audit record `[ACCEPTED: ARCH]`.
  - If Nightshift fails, it starts no new action. An action in flight is left in its declared safe state or rolled back, and the incident is escalated once Nightshift or the watchdog can do so (NFR-10) `[ACCEPTED]`.
  - After a refused write, no automatic rollback runs. The action stops in its safe state and is escalated (AD-19) `[ACCEPTED: ARCH]`.
  - A kill-switch stop counts as a safe stop. No automatic rollback runs. The action stops in its declared safe state and is escalated (`safety-and-fleet-learning.md` §2) `[ACCEPTED: ARCH]`.
  - **Executor restart.** After an executor restart the action never continues. It stops in its declared safe state and is escalated, as in DQ-4 (AD-19). The controller re-proposes it as a new request with new approvals. AD-8 and FR-53 are unchanged `[ACCEPTED: ARCH]`.
  - Every row of the failure table in §12 is binding, and a cell without a source is `[OPEN]` `[ACCEPTED: ARCH]`.

## 10. Consistency conventions

| Concern | Convention |
| --- | --- |
| Action class names | `orvex`, `customer`, `cross-boundary` `[ACCEPTED]` |
| Token authority (the key that signed) | `customer`, `orvex` `[ACCEPTED]` |
| Grant modes | `consent-sufficient`, `co-approval-required` `[ACCEPTED]` |
| Identifiers | *Action ID* = allowlist entry ID (A-n), as in FR-65. *Request ID* = approval request. *Grant ID* = policy grant. Never interchangeable `[ACCEPTED]` |
| Snapshot | Deterministic CBOR (RFC 8949 §4.2.1 plus the ADR §4.2 profile), SHA-256, schema `nightshift.decision-snapshot.v1` `[ACCEPTED]` |
| Signed in-cluster objects | COSE over deterministic CBOR `[ACCEPTED: ARCH]`. The library `veraison/go-cose` is `[PROPOSED]` |
| Audit records | Carry the controller instance identity (pod name plus pod UID) and the epoch held at write time, or `none` `[ACCEPTED: ARCH]` |
| Advisory policy class | *automatic*, *approval required*, *forbidden* (PRD §3, AD-14) `[ACCEPTED: ARCH]` |
| Idempotency key | Hash of cluster, incident, action, target and step (AD-14) `[ACCEPTED: ARCH]` |
| Refusals | Named from one enumerated list in the release, and audited (FR-69) `[ACCEPTED]` |
| Trigger | L1's own detection, or one fleet-rule ID (AD-14) `[ACCEPTED: ARCH]` |
| Implementation language | Go for every Nightshift-written component `[PROPOSED]` |
| Spelling | British, as in the PRD `[ACCEPTED]` |

## 11. Stack

| Name | Version |
| --- | --- |
| Kubernetes (floor) | 1.30 `[ACCEPTED: ARCH]` |
| TUF client `go-tuf` | v2 `[PROPOSED]` |
| Deterministic CBOR `fxamacker/cbor` | v2.10.0 `[PROPOSED]`. One encoding check is recorded in ADR §4.2. It is not a Nightshift test |
| Build provenance | SLSA v1.2 `[PROPOSED]` |
| Go, Prometheus, Fluent Bit, `node_exporter`, `smartctl_exporter`, llama.cpp, cosign, Flux | Version pinned at build `[OPEN]` |

## 12. Operational envelope

**Availability `[ACCEPTED: ARCH]`**
- The lease service and the approval service each target 99.9% `[GUESS]` monthly availability. Neither has a hosting design behind it `[OPEN]`.
- A 99.9% month allows about 43 min `[GUESS]` of outage.
- A lease service outage shorter than the 4 h `[GUESS]` lease life does not stop automatic actions. A longer one turns self-healing off fleet-wide, which fails safe (FR-79) `[ACCEPTED]`.
- An approval service outage holds approval-required actions. Pending requests expire at 60 min `[GUESS]` and are re-proposed if still needed (FR-24) `[ACCEPTED]`. The controller re-proposes (AD-8) `[ACCEPTED: ARCH]`.
- PRD V3-5 asks for an acceptance criterion for each availability target. None is set `[OPEN]`.

**Latency budget, all `[GUESS]`, none measured `[ACCEPTED: ARCH]`**

| Stage or path | Budget | Source |
|---|---|---|
| Detection | 2 min p95 | NFR-1 |
| Decision | 5 s for L1. A model call is capped at 30 s and never blocks detection or L1 (AD-25) | Farah, ARCH round |
| Credential issue | 10 s. Fails during an audit service outage | Farah, ARCH round |
| Execution | Per allowlist entry | FR-14 |
| Verification window and watch period | Per allowlist entry, counted in the budget | FR-14 |
| Approval delivery | 1 min | NFR-3 |
| Approver response | No target. Request expires at 60 min | FR-24, C04 |
| Automatic action, fixed part | About 2 min 15 s, plus the entry's execution and verification | Sum |
| Approval-required action | Fixed part plus 1 min plus the approver's response. SM-C5 counts incidents reaching critical level while waiting | Sum |
| Controller failover | 60 s from the epoch time to live, plus pod replacement time. Replacement time is `[OPEN]` and unmeasured. No standby in v1. Failover plus the fixed part stays under 4 min `[GUESS]` only if replacement takes under about 45 s `[GUESS]` | AD-13, Farah, ARCH round |
| Customer kill switch | 60 s | FR-26 |
| Orvex kill switch, online clusters | 5 min | FR-65 |
| Grant and key revocation | Pushed in 5 min, re-signed every 5 min, fresh for 15 min. Polled every 5 min when the stream is down | AD-4, Farah, ARCH round |
| Hold state | Re-signed every 5 min, fresh for 15 min. Polled every 5 min when the stream is down | AD-17, Farah, ARCH round |
| Fleet rule revocation | 15 min to 99% of online clusters | FR-45 |

The kill-switch and revocation paths do not depend on the controller or the approval service `[ACCEPTED: ARCH]`.

**If Nightshift fails (AD-27).** Every cell is sourced or `[OPEN]`.

| Component | What stops | What keeps running | Detection | Recovery |
|---|---|---|---|---|
| Cluster controller | Detection, warnings, proposals and approval requests (NFR-10) `[ACCEPTED]` | Node agent, audit service, executor in-flight safe state, kill switches (AD-13) `[ACCEPTED]` | Watchdog synthetic check fails, alert within 5 min `[GUESS]` (NFR-11) `[ACCEPTED]` | Restart. New controller waits for the epoch rule (AD-13) and reconciles intent records (NFR-14) `[ACCEPTED: ARCH]` |
| Node agent | That node's signals. Actions needing them are not offered (stale signal, FR-14) `[ACCEPTED]` | Every other node and component `[ACCEPTED]` | Coverage report marks the node missing (FR-6). Watchdog alerts below 90% `[GUESS]` coverage (NFR-11) `[ACCEPTED]` | DaemonSet restart `[OPEN]` |
| Executor | Every API write and host command `[ACCEPTED]` | Detection, warnings, approval requests, audit `[ACCEPTED]` | `[OPEN]` | Restart and reconcile intent records. Never repeat an action blindly (NFR-14) `[ACCEPTED]`. Read the highest accepted epoch from the audit service before accepting any request. An in-flight action never continues. It stays in its declared safe state and is escalated, and the controller re-proposes it as a new request (AD-13, AD-27) `[ACCEPTED: ARCH]` |
| Credential issuer | Credential issue, so every action (FR-53) `[ACCEPTED]` | Detection, warnings, approval requests, audit `[ACCEPTED]` | `[OPEN]` | Restart. Single-use records persist in the audit service (AD-12) `[ACCEPTED: ARCH]` |
| Executor write gate | Every Nightshift API write. API self-healing `[ACCEPTED: ARCH]` | Monitoring. Kubelet and other identities. Host actions through the actuator `[ACCEPTED]` | Each rejected write is audited (FR-69) `[ACCEPTED]` | Replicas and PodDisruptionBudget (AD-6). A cluster admin can still remove the gate (OQ-23) `[ACCEPTED: ARCH]` |
| Node actuator | Host actions on that node. None is offered there (FR-78, PRD §14) `[ACCEPTED]` | Everything else `[ACCEPTED]` | `[OPEN]` | DaemonSet restart. Node-local execution record kept (FR-78) `[ACCEPTED]`. That record is authoritative for executed host actions, and dedupe checks it with the audit service record by idempotency key (AD-12) `[ACCEPTED: ARCH]` |
| Audit service | Every action, credential issue, new fencing epochs, the gate's snapshot read, anchors (NFR-19, AD-12, AD-20) `[ACCEPTED: ARCH]`. Every write to it, including observation records. Reads of the pushed and leased state, which then goes stale (AD-12) `[ACCEPTED: ARCH]` | Detection in memory in the controller. Read records buffered under NFR-19 within NFR-7 `[ACCEPTED]`. Incident and warning records buffered in the controller within the NFR-7 cap. Buffer size `[OPEN]` (AD-26) `[ACCEPTED: ARCH]`. Kill switches take effect at once. Each flip record is buffered and written on recovery (D6) `[ACCEPTED: PRIV]`. The buffer must be durable (T7) `[ACCEPTED: TM]`, and its design is `[OPEN]` (PR-10) | Anchors stop, watchdog alerts (NFR-11). The outage is escalated (NFR-19) `[ACCEPTED]` | Restart on its PersistentVolume `[PROPOSED]` |
| Privacy gateway | Everything leaving the cluster: approval requests, notifications, telemetry, anchors, hosted model calls, lease renewal `[ACCEPTED]` | In-cluster detection, warnings, audit, kill switches. Automatic actions until the lease lapses after 4 h `[GUESS]` (FR-79). In hosted mode, L1 and local L2 on the in-cluster model server keep running. Hosted L3 is unavailable, and FR-77's L3 fallback applies: a template summary (FR-28), and escalation of an incident L1 cannot diagnose. No request bypasses the gateway (CM-D1, Farah's gateway-outage decision, 25 November 2026) `[ACCEPTED]`. Which incidents local L2 serves in hosted mode stays CM-Q9 `[OPEN]` | Watchdog sees the cluster go quiet and alerts (NFR-11) `[ACCEPTED]` | On reconnect, pending revocations and kill-switch state apply before any automatic action (FR-79) `[ACCEPTED]` |
| Model server | L2 and L3 `[ACCEPTED]`. In hosted mode the model server serves L2 only, because L3 runs on the hosted model through the privacy gateway (CM-D1) `[RULING]` | L1 handles the incident, fallback audited (FR-77, NFR-4) `[ACCEPTED]` | Fallback recorded in the audit trail and coverage report (FR-77) `[ACCEPTED]` | `[OPEN]` |
| Approval service | New tokens. Approval-required actions wait `[ACCEPTED]` | Automatic actions under a valid lease. Detection and warnings `[ACCEPTED]` | `[OPEN]` | Expired requests are re-proposed if still needed (FR-24) `[ACCEPTED]`. The controller re-proposes (AD-8) `[ACCEPTED: ARCH]` |
| Lease service | Lease renewal. After 4 h `[GUESS]` every action is proposed as approval required (FR-79) `[ACCEPTED]` | Monitoring, warnings, recording (FR-79) `[ACCEPTED]` | `[OPEN]` | On renewal, pending revocations and kill-switch state apply before any automatic action (FR-79) `[ACCEPTED]` |
| Watchdog | Synthetic checks and Orvex alerts `[ACCEPTED]` | Every cluster. The watchdog never triggers actions `[ACCEPTED]` | Its own dead-man alert (NFR-11) `[ACCEPTED]` | `[OPEN]` |
| Fleet update verification failure | The new artefact. It is refused and audited (FR-41, FR-54, FR-57) `[ACCEPTED]` | Current signed content `[ACCEPTED: ARCH]` | Audit record of the refusal (FR-54) `[ACCEPTED]` | A fixed artefact republished under a higher version (FR-57, AD-18) `[ACCEPTED: ARCH]` |

## 13. Decisions taken by Farah, not validated by Orvex

Each row is `[ACCEPTED]` or `[ACCEPTED: ARCH]` as a decision, and none is validated by Orvex. The IDs and the rework column follow `research/open-questions.md`.

| ID | Decision | Rework if wrong |
| --- | --- | --- |
| UA-1 (Q1) | Every grant starts `co-approval-required`. It moves to `consent-sufficient` only after incident data exists. OOS-16 forbids only standing pre-approval of the customer's half `[ACCEPTED]` | AD-2, AD-4, AD-5 |
| UA-2 (Q2) | A missing grant allows path (b), live Orvex co-approval `[ACCEPTED]` | AD-4 |
| UA-3 (Q3) | Orvex approver keys are pinned in the signed release. Each approver signs the snapshot hash. Adding a key is a release change. A compromised key is revoked by a 2-of-3-signed, remove-only entry on the revocation list in the lease `[ACCEPTED]` | AD-9, AD-2, AD-4 |
| UA-4 (Q4) | Customer approval stays mandatory when customer production is affected. This interprets "a person" as "the customer's person" `[ACCEPTED]` | AD-1, AD-2 |
| UA-5 (Q5) | Managed databases and queues are customer-owned in the ownership map `[ACCEPTED]` | AD-7, AD-1 |
| UA-6 (Q6) | A narrow webhook gates only the executor identity's writes, fails closed only for that identity, covers all resources and subresources, and needs Kubernetes 1.30 or later `[ACCEPTED]` | AD-6 |
| UA-7 (Q7) | Every cluster is single-tenant `[ACCEPTED]` | AD-1, AD-2, AD-8 |
| UA-8 | The Orvex Security Owner role holds the signing, revocation, hold and detection-only keys in hardware-backed storage. No individual is named `[ACCEPTED: ARCH]` as a design `[ASSUMPTION]` | None. TD-16, TD-17 |
| UA-9 | A revocation entry needs 2-of-3 signatures. Releasing a held rule needs the authorised person's signature plus 2-of-3 signatures `[ACCEPTED: ARCH]` | AD-4, AD-9 |
| UA-10 | The installer identity is a separate declared class with rights equivalent to cluster-admin, audited, anchored and notified to the customer `[ACCEPTED: ARCH]` | None. TD-24 |
| UA-11 | EKS in v1 means managed node groups on EC2 with Amazon Linux only `[ACCEPTED: ARCH]` | None. TD §6 |

## 14. Open items owned by this document

The IDs A-1 to A-31 in this table are open items of this document. They are not the allowlist candidates A-1 to A-6 of PRD FR-60. Other documents cite them as `architecture.md` A-n (Phase 7 note, 28 November 2026).

| # | Item | Section | Status |
|---|---|---|---|
| A-1 | IB-2, link from an API write to its exact credential. Token ID is a candidate only | AD-6, AD-15, AD-20 | `[OPEN]`. Not solved |
| A-2 | How the gate gets the snapshot (DQ-5 for the gate), tied to IB-2 | AD-20 | `[OPEN]` |
| A-3 | DQ-5 for the actuator, until tested | AD-20 | `[OPEN]` |
| A-4 | DQ-7, grant-hash test vectors (ADR-IR1 G16) | AD-10 | `[OPEN]` |
| A-5 | F5, comparison of live-derived snapshot fields. Safe direction and proposed subset rule recorded, not applied | AD-3 | `[OPEN]` |
| A-6 | F12, executor to issuer and executor to actuator field lists | AD-14 | `[OPEN]` |
| A-7 | F17, lifetime checked by each enforcement point, clock source and skew tolerance | AD-8 | `[OPEN]` |
| A-8 | OD-22, how the trigger is bound into the credential or the snapshot, and whether the gate and the actuator check it | AD-14 | `[OPEN]` |
| A-9 | Controller pod replacement time, unmeasured | AD-13, §12 | `[OPEN]` |
| A-10 | Customer approver key resource kind and name | AD-12 | `[OPEN]` |
| A-11 | Customer kill-switch resource kind and name | AD-12 | `[OPEN]` |
| A-12 | Controller buffer size for incident and warning records during an audit service outage | AD-26, §12 | `[OPEN]` |
| A-13 | OQ-19, whether Nightshift can read the Kubernetes API audit log, and reconciliation against it | AD-26 | `[OPEN]` |
| A-14 | Execution-record reconciler count and placement | §4 | `[OPEN]` |
| A-15 | NFR-21 eviction ordering, unproven | §4 | `[OPEN]` |
| A-16 | NFR-5 and NFR-6, unmeasured | §12, `intelligence.md` AD-25 | `[OPEN]` |
| A-17 | How Flux's registry traffic passes the privacy gateway | AD-22 | `[OPEN]` |
| A-18 | PRD V3-5 acceptance criterion for each availability target | §12 | `[OPEN]` |
| A-19 | Failure table cells: detection for the executor, credential issuer, node actuator, approval service and lease service. Recovery for the node agent, model server and watchdog | §12 | `[OPEN]` |
| A-20 | Versions of Go, Prometheus, Fluent Bit, `node_exporter`, `smartctl_exporter`, llama.cpp, cosign and Flux, pinned at build | §11 | `[OPEN]` |
| A-21 | OD-02, whether the node-agent containers fit NFR-5 | `technology-decisions.md` §9.1 | `[OPEN]` |
| A-22 | OD-03, Prometheus or VictoriaMetrics in each cluster | `technology-decisions.md` §9.1 | `[OPEN]` |
| A-23 | OD-05, certificate expiry source without reading Secrets, and the etcd latency source on OMK | `technology-decisions.md` §9.1 | `[OPEN]` |
| A-24 | OD-06, how read records are produced for scrapes and log reads | `technology-decisions.md` §9.1 | `[OPEN]` |
| A-25 | OD-15, whether Orvex's own delivery tool replaces Flux | `deployment-models.md` AD-23 | `[OPEN]` |
| A-26 | OD-17, central metrics store | `technology-decisions.md` §9.1 | `[OPEN]` |
| A-27 | OD-30, the installer ServiceAccount's exact rights. Also listed in §15 for the threat model | `deployment-models.md` AD-23 | `[OPEN]` |
| A-28 | OD-16, egress enforcement where the CNI does not enforce NetworkPolicy, and FQDN restriction for the gateway. Also `deployment-models.md` D-1 | AD-22 | `[OPEN]` |
| A-29 | Host actions on Amazon Linux managed node groups are untested. Also `deployment-models.md` D-3 | AD-16 (`deployment-models.md` §2) | `[OPEN]` |
| A-30 | PRD §15 AR-M-1, the end-to-end latency budget: the time from a signal crossing a level to a verified action, divided across detection, decision, approval delivery, approver response, credential issue, execution and verification, plus the kill-switch and revocation paths. No value is set here. Added in Phase 7 (28 November 2026), because no document tracked it before | §12 | `[OPEN]` |
| A-31 | Where Orvex central runs: hosting, provider, environments and operations, including the lease service. Owned by this document since Farah's Phase 7 ruling. The cost model uses a labelled proxy (cost-model CM-Q1, IN-31). Added to this table in Phase 7 (28 November 2026) | §4, §12, §15 | `[OPEN]` |

## 15. Items owned elsewhere

These items are open in the spine but owned by a document outside this set. None of those documents is created here. Phase 7 note, 26 November 2026: the named documents now exist.

| Item | Owning document | Status | Resolution |
|---|---|---|---|
| IB-1, WebAuthn mapping and assertion checks. No component ships signature verification (AD-3, AD-6, AD-9, AD-20) | `docs/security/threat-model.md` | `[OPEN]`. Not solved | To be resolved in `docs/security/threat-model.md` |
| IB-3, grant promotion threshold. No grant is promoted until the threshold is defined and met, and until the failure catalogue and real incident data exist (AD-4, AD-18) | `docs/reliability/failure-catalogue.md` | `[OPEN]`. Not solved | To be resolved in `docs/reliability/failure-catalogue.md` |
| Per-entry safe states (AD-19) | `docs/reliability/failure-catalogue.md` | `[PROPOSED]` in `failure-catalogue.md` section 7. Phase 7 note, 26 November 2026: the status was `[OPEN]` until Phase 7 | To be resolved in `docs/reliability/failure-catalogue.md` |
| Per-entry write signatures (AD-6) | `docs/reliability/failure-catalogue.md` | `[PROPOSED]` in `failure-catalogue.md` section 6. Name-pattern source (FC-3) and host command strings (FC-1) `[OPEN]`. Phase 7 note, 28 November 2026: the status was `[OPEN]` until Phase 7 | To be resolved in `docs/reliability/failure-catalogue.md` |
| A8, what the approver's client shows decoded from the signed snapshot bytes | `docs/security/threat-model.md` | `[OPEN]` | To be resolved in `docs/security/threat-model.md` |
| OD-12, Orvex approver signing mechanism | `docs/security/threat-model.md` | `[OPEN]` | To be resolved in `docs/security/threat-model.md` |
| OD-13, transparency log for image signatures (AD-17) | `docs/security/threat-model.md` | `[OPEN]` | To be resolved in `docs/security/threat-model.md` |
| OD-30, the installer ServiceAccount's exact rights (AD-23) | `docs/security/threat-model.md`, with this document A-27 | `[OPEN]` | To be resolved in `docs/security/threat-model.md` |
| OQ-23, who holds cluster-admin (AD-6, AD-12, AD-26) | `docs/security/threat-model.md` | `[OPEN]` | To be resolved in `docs/security/threat-model.md` |
| OQ-17, key holders and the Orvex approver key roster (AD-9, AD-17) | `research/open-questions.md`, with `docs/security/threat-model.md` | `[OPEN]` | To be resolved in `research/open-questions.md` |
| v1-blocking OQ-1, OQ-2, OQ-11, OQ-12, OQ-13, OQ-14, OQ-15, OQ-16, OQ-17, OQ-18 and OQ-23. The architecture assumes an API for OQ-13 `[ASSUMPTION]` | `research/open-questions.md` | `[OPEN]` | To be resolved in `research/open-questions.md` |
| OD-01, every unaccepted technology recommendation | `docs/architecture/technology-decisions.md` | `[OPEN]` | To be resolved in `docs/architecture/technology-decisions.md` |
| OD-04, Prometheus retention and log-buffer size and retention (technology-decisions §9.1) | `docs/security/privacy-review.md` | Updated. privacy-review §4.1 sets the periods as `[GUESS]` values | Set in `docs/security/privacy-review.md` §4.1. Until Phase 7 the status was `[OPEN]` (Phase 7 note, 26 November 2026) |
| Where Orvex central runs: hosting, provider, environments, operations. The 99.9% `[GUESS]` targets have no hosting design. The cost model uses a labelled proxy for it (cost-model CM-Q1, IN-31) | This document, by Farah's Phase 7 ruling. Until Phase 7 the owner was `docs/economics/cost-model.md` (Phase 7 note, 26 November 2026) | `[OPEN]` | Tracked as A-31 in §14 (Phase 7 note, 28 November 2026) |
| Hosted model vendor (OQ-21) | Product Owner | `[OPEN]` | To be resolved by the Product Owner |
| Common-mode residual risk of the shared policy core library (AD-10) | `docs/security/threat-model.md` | Residual risk `[ACCEPTED: ARCH]` | To be recorded in `docs/security/threat-model.md` |
| A compromised executor and gate can write for the life of one token (AD-15) | `docs/security/threat-model.md` | Residual risk `[ACCEPTED: ARCH]` | To be recorded in `docs/security/threat-model.md` |
