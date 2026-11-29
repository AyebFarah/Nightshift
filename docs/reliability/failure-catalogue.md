# Nightshift failure catalogue

| Status | |
|---|---|
| Source | The memlog of the BMAD run `architecture-nightshift-failure-catalogue`, in `_bmad-output/planning-artifacts/architecture/`. Inputs: PRD revision 7, the IR1 spine and the four architecture documents, `technology-decisions.md`, `research/open-questions.md` |
| Review | Reviewed and accepted by Farah. Before rendering, an AI consistency review of the inventory is recorded in the run memlog. The final edits, including the final D1 wording alignment, were checked by AI with grep, count and whitespace checks only. Acceptance does not validate the catalogue with Orvex, implement its rules or run its planned tests. Its open items, PRD tensions and IB-1, IB-2 and IB-3 stay open, and no action is operationally authorized |
| Built | Nothing |
| Tested | Nothing. Every test named here is planned |
| Validation | No decision here is validated by Orvex |

IB-1, IB-2 and IB-3 are open implementation blockers `[ACCEPTED]`. Nothing here solves any of them `[ACCEPTED]`.

**Labels.**
- `[ACCEPTED]` is accepted in the PRD or the spine.
- `[ACCEPTED: ARCH]` is a decision of the technology and architecture rounds, recorded in `technology-decisions.md`, the spine memlog, PRD §15 DC-1 to DC-8, or `research/open-questions.md` UA-8 to UA-11.
- `[ACCEPTED: FC]` is a decision of the failure catalogue round, recorded in this catalogue. The catalogue's FC decisions are recorded in the catalogue text.
- `[ACCEPTED: PRIV]` is a decision of the privacy review round, D1 to D14, recorded in `privacy-review.md`.
- `[ACCEPTED: TM]` is a decision of the threat model round, T1 to T7, recorded in `threat-model.md`.
- A tag names a round of decisions and carries no date. None of these decisions is validated by Orvex. Accepted means decided as design, not implemented or tested.
- `[PROPOSED]` is a proposal in this catalogue that waits for review.
- `[ASSUMPTION]` is assumed and not checked.
- `[GUESS]` is a number nobody has measured.
- `[OPEN]` is not decided.

No operational measurement, threshold or estimate in this document is validated. Nothing is measured `[ACCEPTED: FC]`. Each such value carries `[GUESS]` or `[ASSUMPTION]` where it appears, or is `[OPEN]` `[ACCEPTED: FC]`. Counts of catalogue entries and scenarios, dates, IDs and references are not estimates.

**Readers.** An Orvex reviewer judging coverage, and a builder implementing allowlist entries `[ACCEPTED: FC]`. Section 2 is the one-page summary. Section 9 holds one section per failure.

## 1. How to read the classes

- **Prediction** says whether measurable warning signs exist before the failure. Its values are Yes, Partial and No `[ACCEPTED: FC]`. A prediction value names a method. It does not mean the method is built `[ACCEPTED: FC]`.
- **Remediation** says what Nightshift is permitted to do. Its values are Auto (automatic), Appr (approval required), Proposal (proposal only), Report (report only) and Forbidden `[ACCEPTED: FC]`. A Proposal is never counted as an executable action `[ACCEPTED: FC]`. No catalogue failure is Proposal only. The class stays because FR-20 and FR-63 still create proposals elsewhere `[ACCEPTED: FC]`.
- Prediction and remediation are separate. A failure can be predictable and automatic at once `[ACCEPTED: FC]`.
- **Three statuses** stay apart `[ACCEPTED: FC]`:
  - The **permitted class** is the most permissive class that PRD revision 7 and Farah's decisions allow.
  - A **candidate** is a PRD FR-60 allowlist candidate. It is not yet an allowlist entry, because FR-14 fields are missing.
  - An **operationally authorized** action is an entry with every FR-14 field and no open blocker. **No action is operationally authorized today** `[ACCEPTED: FC]`.
- An allowlist candidate does not authorize remediation by itself. The action must meet its platform permissions, preconditions, safety checks and verification `[ACCEPTED: FC]`.
- The catalogue never loosens a class. A change to Auto needs a PRD change and the grant process `[ACCEPTED: FC]`.

## 2. Summary of the 20 failures

The OMK column assumes Kubernetes 1.30 or later `[ASSUMPTION]` (AD-16). Below 1.30, see section 3. The EKS column depends on the node actuator, as stated in each cell `[ACCEPTED: FC]`.

| ID | Failure | Prediction | OMK permitted | EKS permitted | Action status |
|---|---|---|---|---|---|
| F-01 | Hung network card | Partial | Appr, on a confirmed failure only, while the node is Ready. NotReady: handled as F-07, Report | Report (FR-3) | A-6 candidate |
| F-02 | Full memory | Yes | Report | Report | None. No safe distinct mechanism exists in v1 |
| F-03 | Filling disk | Yes | Auto (A-1). Appr (A-4 temp files). Forbidden (A-4 customer volume) | Auto (A-1) and Appr (A-4 temp files) only if the actuator works on Amazon Linux (AD-16 `[OPEN]`), otherwise Report. Forbidden (A-4 customer volume) | A-1 and A-4 temp files candidates |
| F-04 | Saturated network link | Partial | Report | Report | None |
| F-05 | Certificate expiry | Yes, only if expiry information is available | Report | Report | None |
| F-06 | Inode exhaustion | Yes | Report | Report | None |
| F-07 | Node not ready | No | Report | Report | None |
| F-08 | Pod crash loop | No | Report | Report | None |
| F-09 | PersistentVolume failure | No | Report | Report | None |
| F-10 | Database or queue disk growth | Yes | Appr (A-5), customer approval (UA-5) | Appr (A-5), customer approval (UA-5) | A-5 candidate |
| F-11 | etcd latency | Partial | Report | Report (FR-3) | None |
| F-12 | SMART disk failure | Partial | Appr, on a confirmed failure only | Report (FR-3) | A-6 candidate |
| F-13 | ECC memory errors | Partial | Appr, on a confirmed failure only. Correctable errors alone: Report | Report (FR-3) | A-6 candidate |
| F-14 | NIC errors | Partial | Appr, on a confirmed failure only. Error counters alone: Report | Report (FR-3) | A-6 candidate |
| F-15 | Kubelet failure | No | Report | Report | None |
| F-16 | DNS failure | No | Report | Report | None |
| F-17 | Audit service full or down | Partial | Report | Report | None |
| F-18 | Platform database or queue unhealthy, such as an unavailable replica or growing lag | Partial | Report | Report | None |
| F-19 | Lease lapse | No | Report | Report | None |
| F-20 | Failed remediation | No | Report | Report | The failed entry |

Every class in this table is `[ACCEPTED: FC]`. The senior review changes to F-01, F-02, F-07, F-08, F-18 and F-19 are included. Farah accepted them as decisions D1 to D9 (AI_LOG section 8). Phase 7 note, 26 November 2026: the sentence read "Every class in this table is `[ACCEPTED: FC]`, except the changes to F-01, F-02, F-07, F-08, F-18 and F-19, which are `[ACCEPTED: FC]`." Every prediction value is provisional `[ACCEPTED: FC]`, and every warning and critical level is `[OPEN]` (OQ-12).

Model server failure is covered in `architecture.md` §12 and is not a catalogue entry `[ACCEPTED: FC]`. Its recovery stays `[OPEN]` there (`architecture.md` A-19).

**Prediction count:** Yes 5 (F-02, F-03, F-05, F-06, F-10). Partial 8 (F-01, F-04, F-11, F-12, F-13, F-14, F-17, F-18). No 7 (F-07, F-08, F-09, F-15, F-16, F-19, F-20). Total 20 `[ACCEPTED: FC]`.

## 3. Count scenarios

Each failure is counted once per scenario, by its most permissive permitted class. Action-level detail stays in section 9 `[ACCEPTED: FC]`.

| # | Scenario | Auto | Appr | Report | Total |
|---|---|---|---|---|---|
| 1 | OMK, Kubernetes 1.30 or later `[ASSUMPTION]` | 1 | 5 | 14 | 20 |
| 2 | EKS, actuator works on Amazon Linux | 1 | 1 | 18 | 20 |
| 3 | EKS, actuator does not work on Amazon Linux | 0 | 1 | 19 | 20 |
| 4 | OMK, below Kubernetes 1.30 | 1 | 0 | 19 | 20 |

The four rows are `[ACCEPTED: FC]`.

**Operationally authorized actions: 0 in every scenario** `[ACCEPTED: FC]`.

**Scenario conditions.**
- **Scenario 1.** Auto is F-03. Appr is F-01, F-10, F-12, F-13 and F-14 `[ACCEPTED: FC]`.
- **Scenarios 2 and 3.** Appr is F-10 only. F-03 is Auto only if the actuator works `[ACCEPTED: FC]`.
- **Scenario 4.** Below 1.30 no Kubernetes API write runs, and host actions continue (AD-16) `[ACCEPTED: ARCH]`. A-5 and A-6 are then not offered, so F-01, F-10, F-12, F-13 and F-14 become Report. F-03 stays Auto, because A-1 is a host action `[ACCEPTED: FC]`.
- **Actuator works on Amazon Linux** (scenario 2). Whether host actions work on Amazon Linux managed node groups is untested (AD-16, `deployment-models.md` D-3) `[OPEN]`. When the actuator does not work, A-1 and A-4 temp files are not offered on EKS, and F-03 becomes Report `[ACCEPTED: FC]`.
- **EKS versions.** All EKS versions in standard and extended support meet the 1.30 floor (AD-6, AWS documentation checked at the time of the research) `[ACCEPTED]`. No EKS row below 1.30 exists.

## 4. Allowlist candidates

| Candidate | Permitted class | Used by | Kind of write | Status |
|---|---|---|---|---|
| A-1, compress and clean rotated platform logs. PRD FR-60 calls it "rotate and compress" | Auto | F-03 | Host action, node actuator | Candidate `[ACCEPTED: FC]`. Name and scope `[ACCEPTED: FC]` |
| A-4, cleanup of Orvex temporary files | Appr | F-03 | Host action, node actuator | Candidate `[ACCEPTED: FC]` |
| A-4, cleanup on a customer volume | **Forbidden in v1** | Not applicable, forbidden | Not applicable, forbidden | Never offered, as automatic or as approval required `[ACCEPTED: FC]` |
| A-5, grow a platform-service volume | Appr | F-10 | Kubernetes API write | Candidate `[ACCEPTED: FC]` |
| A-6, cordon and drain a node | Appr | F-01, F-12, F-13, F-14 | Kubernetes API write | Candidate. Evidence rule `[OPEN]` `[ACCEPTED: FC]`. Ready nodes with a reachable kubelet only `[ACCEPTED: FC]` |

**A-2 and A-3.** A-2 (restart a stuck platform pod) and A-3 (clear a platform cache) are not offered in v1. They remain PRD FR-60 candidates, and this catalogue closes them `[ACCEPTED: FC]`.

**Changes against PRD FR-60, recorded as proposals.** The PRD is not edited `[ACCEPTED: FC]`. Phase 7 note, 28 November 2026: PRD revision 8 carries these changes as notes in the FR-60 table, labelled as Farah's proposals not validated by Orvex. The FR-60 requirement text is unchanged.
- A-4 on Orvex temporary files moves from Automatic to Appr `[PROPOSED]`.
- A-6 on a node with no customer pod moves from Automatic to Appr `[PROPOSED]`.
- A-4 on a customer volume moves from "approval required at most" to Forbidden. FR-60 allows the catalogue to forbid it `[PROPOSED]`.
- A-6 runs only on a node that is Ready and whose kubelet is reachable `[ACCEPTED: FC]`. Against FR-60 this is a proposal `[PROPOSED]`.
- A-1 handles rotated, closed log files only, recorded as TN-5 `[ACCEPTED: FC]`.
- **Cost.** More actions wait for a person. SM-4, the Orvex operator load, gets worse `[ACCEPTED: FC]`.

**Specific rules.**
- **A-1.** A-1 touches only rotated, closed log files under the platform service log directories. It never touches an active log file. No process may hold the file open. Its operations are compress, checksum and delete the original `[ACCEPTED: FC]`.
- **A-4 temporary files.** A-4 touches one declared Orvex temporary directory. Its only operation is delete `[ACCEPTED: FC]`.
- **A-1 and A-4 paths.** The two path sets never share a prefix. Both the mounts and the code enforce this `[ACCEPTED: FC]`. Neither is built.
- **A-6, node state.** A-6 runs only on a node that is Ready and whose kubelet is reachable. It exists for degrading hardware: F-01 while the node is still Ready, F-12, F-13 and F-14 `[ACCEPTED: FC]`.
- **A-6, evictions.** Evictions always use the eviction API and respect PodDisruptionBudgets. Nightshift never force deletes a pod. If an eviction is refused, the action stops in its safe state and escalates `[ACCEPTED: FC]`.
- **A-6, protected nodes.** A-6 is refused on a node that hosts the audit service, the executor, the credential issuer, the privacy gateway or an executor write gate pod. AD-7 marks them never evictable by Nightshift `[ACCEPTED: FC]`.
- **A-6, customer pods.** Reference to FR-78 (d): a drain on a node hosting a customer pod is cross-boundary and needs both halves `[ACCEPTED]`.
- **A-6, evidence.** NIC errors and correctable ECC errors never trigger disruptive remediation on their own. Sufficient evidence is required before a disruptive action is proposed. The sufficient-evidence rule is `[OPEN]` (FC-2) `[ACCEPTED: FC]`. Possible evidence types are independent signal sources or an uncorrectable hardware error. These are examples only, not authorization criteria, and they carry no thresholds `[ACCEPTED: FC]`.
- **Inodes.** A-4 does not act on inode levels. That would need a defined signal, a safe file-selection policy and a verification procedure `[ACCEPTED: FC]`.
- **DNS.** CoreDNS is not added to A-2 in v1 `[ACCEPTED: FC]`.

## 5. Risky actions (OQ-11 proposal)

OQ-11 asks who marks an action *risky*. This section is a proposal. The Product Owner confirms it `[ACCEPTED: FC]`.

- **Who.** The catalogue proposes the marking, and the Product Owner confirms it `[PROPOSED]`.
- **Unit.** Risk is marked per allowlist entry and target class `[PROPOSED]`.
- **Rules kept from PRD §3** `[ACCEPTED]`:
  - The blast radius covers more than one node or more than one platform-service instance.
  - The effect is irreversible.
- **Contextual risks added by the catalogue** `[PROPOSED]`:
  - Cleanup on a node already under memory or I/O pressure.
- Every risky action is approval required (FR-21) `[ACCEPTED]`.

| Entry and target class | Risky | Reason |
|---|---|---|
| A-1, platform logs on one node | Yes when the node is under memory or I/O pressure, otherwise no `[PROPOSED]` | Contextual risk |
| A-4, Orvex temporary files | Yes across two nodes (PT-05) `[ACCEPTED]`. Yes under memory or I/O pressure `[PROPOSED]` | Rule 1. Contextual risk |
| A-4, customer volume | Not applicable, forbidden | Not applicable, forbidden |
| A-5, one platform-service volume | Yes `[ACCEPTED]` | Rule 2. A volume cannot shrink |
| A-6, one node | Yes, always. Approval required in every case `[ACCEPTED: FC]` | Approval required in every case |

## 6. Write signatures (AD-6 proposal)

AD-6 requires each allowlist entry to declare its write signatures, with no overlap between entries. The gate maps a raw write to an entry by its signature and denies a write that maps to none `[ACCEPTED: ARCH]`.

| Entry | Verb | Resource | Name pattern | Status |
|---|---|---|---|---|
| A-1 | Host command: compress, checksum, delete the original | Not a Kubernetes write | Rotated, closed log files under the platform service log directories. Never an active log file. No process holds the file open | Path rule `[ACCEPTED: FC]`. Command strings `[OPEN]` (FC-1) |
| A-4 temp files | Host command: delete only | Not a Kubernetes write | Files in one declared Orvex temporary directory | Path rule `[ACCEPTED: FC]`. Command strings `[OPEN]` (FC-1) |
| A-4 customer volume | Not applicable, forbidden | Not applicable, forbidden | Not applicable, forbidden | Forbidden `[ACCEPTED: FC]` |
| A-5 | UPDATE | `persistentvolumeclaims`, storage request only | Platform-service claims from the ownership map `[OPEN]` (FC-3) | `[PROPOSED]` |
| A-6 | UPDATE, and CREATE | `nodes` with `spec.unschedulable` only, and `pods/eviction` | Ready nodes with a reachable kubelet, and pods on that node in the snapshot's affected-pod set (FR-68). Used by F-01, F-12, F-13 and F-14 only `[ACCEPTED: FC]` | `[PROPOSED]`. Pattern source `[OPEN]` (FC-3) |

- The two Kubernetes signatures do not overlap. A-6 evicts pods and updates nodes, and A-5 updates claims `[PROPOSED]`.
- The two host path sets never share a prefix. Both the mounts and the code enforce this `[ACCEPTED: FC]`. A host command never matches a Kubernetes signature.
- A-6's rollback, uncordon, uses A-6's own `nodes` UPDATE signature `[PROPOSED]`.
- A Kubernetes write signature never authorizes a host action. Host remediation is not operationally authorized until its command signature and validation requirements are defined `[ACCEPTED: FC]`.

## 7. Safe states after each step (AD-19 proposal)

AD-19 requires every multi-step entry to declare a safe state after each step `[ACCEPTED: ARCH]`.

| Entry | Steps | Safe state after each step | Status |
|---|---|---|---|
| A-1 | Per rotated, closed file: compress, compare checksums, delete the original | The original stays until the compressed copy's checksum matches. After the delete, a verified compressed copy exists | `[PROPOSED]` |
| A-4 temp files | Per file in the declared directory: delete | Files not yet reached stay untouched | `[PROPOSED]` |
| A-5 | One step: raise the storage request | Request raised, expansion pending or done. The volume cannot shrink | `[PROPOSED]` |
| A-6, step 1 | Cordon the node | Node cordoned. No pod evicted yet | `[PROPOSED]` |
| A-6, step 2 | Evict the pods through the eviction API, one eviction request per pod, respecting PodDisruptionBudgets | Node cordoned with some pods evicted. Pods not yet evicted keep running on the node | `[ACCEPTED: ARCH]` |

- **Node not Ready.** A-6 never runs on a node that is not Ready `[ACCEPTED: FC]`.
- **Refused eviction.** The action stops in step 2's safe state and escalates. Nightshift never force deletes a pod `[ACCEPTED: FC]`.
- **Kill switch.** A kill-switch stop is a safe stop. FR-26 allows a rollback or the declared safe state, and Nightshift uses the safe state. No automatic rollback runs. The action stops in its declared safe state and is escalated `[ACCEPTED: FC]`.
- **Refused write and grant change.** After a refused write, no automatic rollback runs. The action stops in its safe state and is escalated (AD-19) `[ACCEPTED: ARCH]`.
- **Executor restart.** The action never continues. It stays in its declared safe state and is escalated, and the controller re-proposes it as a new request (AD-27) `[ACCEPTED: ARCH]`.

## 8. IB-3 candidate evidence

IB-3 is the evidence a grant needs before it moves from `co-approval-required` to `consent-sufficient`. **IB-3 is not solved** `[ACCEPTED]`. No grant is promoted `[ACCEPTED: FC]`.

| Measure | Value |
|---|---|
| Incident count per entry and target class | `[OPEN]` |
| Verification pass rate | `[OPEN]` |
| Zero failed rollbacks over an observation window | Window `[OPEN]` |

The three measures are a candidate list only `[ACCEPTED: FC]`. No number is given, and none is invented `[ACCEPTED: FC]`. Real incident data does not exist yet `[ACCEPTED]`. The values are FC-4.

## 9. Failure entries

Each entry names the component, the failure and every required field. Where a field has no content because no action runs, the entry says "None, report only".

### F-01: Hung network card

| Field | Content |
|---|---|
| Component | NIC on a node `[ACCEPTED]` (FR-2) |
| Platform | OMK. EKS hardware is not available (FR-3) `[ACCEPTED]` |
| Symptoms | Traffic stops on one interface while the host runs `[PROPOSED]` |
| Detection | `ethtool` counters (resets, TX timeouts), `netdev` link flaps and kernel log lines through Fluent Bit (TD §3.1) `[ACCEPTED]`. A hang is inferred, not read from one metric `[ACCEPTED]`. Whether `ethtool` works with all capabilities dropped is `[OPEN]` (`deployment-models.md` D-5) |
| Prediction | Partial. Method: rising reset and timeout counts before the hang `[PROPOSED]`. Inference reliability per NIC model is `[OPEN]` (OQ-5) |
| Diagnosis | L1 rule names the device and node. FR-30 explains the hardware fault in plain language `[ACCEPTED]` |
| Remediation | OMK: Appr, on a confirmed failure only `[ACCEPTED: FC]`, while the node is Ready. If the hung NIC makes the node NotReady, the case is handled as F-07 and is Report `[ACCEPTED: FC]`. EKS: Report `[ACCEPTED: FC]` |
| Allowlist entry | A-6 candidate `[ACCEPTED: FC]` |
| Preconditions | Node fault confirmed by hardware or condition signals from two sources (PRD A-6) `[PROPOSED]`. Sufficient-evidence rule `[OPEN]` (FC-2). Node Ready, kubelet reachable, and no pod on the node that AD-7 marks never evictable `[ACCEPTED: FC]` |
| Verification | Pods rescheduled and ready. Node cordoned (PRD A-6) `[PROPOSED]` |
| Rollback kind | Rollback procedure: uncordon (PRD A-6) `[PROPOSED]` |
| Safe state | Section 7, A-6. Step 1 `[PROPOSED]`. Step 2 `[ACCEPTED: ARCH]` |
| Write signature | Section 6, A-6 `[PROPOSED]` |
| Escalation | On a failed verification or rollback, FR-18 and FR-25 `[ACCEPTED]`. With a customer pod on the node, the action is `cross-boundary` and needs both halves (FR-78 (d)) `[ACCEPTED]` |
| Risk | Section 5, A-6 `[ACCEPTED: FC]` |
| PRD | FR-2, FR-3, FR-30, FR-51, FR-60, FR-68, OQ-5 |

### F-02: Full memory

| Field | Content |
|---|---|
| Component | Node memory, or a platform cache's memory `[ACCEPTED]` (FR-1, FR-5) |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | Memory pressure, OOM kills, evictions `[PROPOSED]` |
| Detection | `meminfo`, the node MemoryPressure condition and OOM kill events (FR-1, FR-4) `[ACCEPTED]` |
| Prediction | Yes. Method: linear trend, time to critical = (critical level minus current) ÷ growth rate (FR-8) `[ASSUMPTION]`. Levels `[OPEN]` (OQ-12). Not built `[ACCEPTED: FC]` |
| Diagnosis | L1 attributes growth to a process, pod or platform cache `[PROPOSED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]`. No safe distinct mechanism exists in v1 `[ACCEPTED: FC]` |
| Allowlist entry | None, report only |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Incident at critical level (FR-7). FR-25 triggers apply `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-1, FR-4, FR-5, FR-7, FR-8, NFR-2, NFR-21, FR-60 |

### F-03: Filling disk

| Field | Content |
|---|---|
| Component | Node filesystem `[ACCEPTED]` (FR-1) |
| Platform | OMK. EKS only if the actuator works on Amazon Linux (AD-16, D-3) `[OPEN]` |
| Symptoms | Filesystem use rises toward its critical level `[PROPOSED]` |
| Detection | `filesystem` collector and kubelet stats (FR-1, PRD A-1) `[ACCEPTED]` |
| Prediction | Yes. Linear trend (FR-8, PT-02) `[ASSUMPTION]`. Levels `[OPEN]` (OQ-12). Not built `[ACCEPTED: FC]` |
| Diagnosis | L1 attributes growth to platform logs, Orvex temporary files or a customer volume `[PROPOSED]` |
| Remediation | Auto (A-1, rotated platform logs). Appr (A-4, Orvex temporary files). **Forbidden (A-4, customer volume)** `[ACCEPTED: FC]` |
| Allowlist entry | A-1 and A-4 temp files candidates `[ACCEPTED: FC]` |
| Preconditions | A-1: disk above its warning level and growing, growth attributed to that service's logs, free space at least the size of the largest file (PRD A-1) `[PROPOSED]`. A-1 touches only rotated, closed log files under the platform service log directories, and no process holds the file open `[ACCEPTED: FC]`. A-4: disk above its warning level, growth attributed to the named files (PRD A-4) `[PROPOSED]`. A-4 touches only the one declared Orvex temporary directory `[ACCEPTED: FC]`. Levels `[OPEN]` |
| Verification | A-1: filesystem use from kubelet stats and the node agent falls and holds for the watch period `[ACCEPTED: FC]`. The PRD wording also requires growth to stop, and this is recorded as TN-5 `[ACCEPTED: FC]`. A-4: disk falls below its warning level (PRD A-4) `[PROPOSED]` |
| Rollback kind | A-1: rollback procedure, decompress. A-4 temp files: none needed (PRD) `[PROPOSED]` |
| Safe state | Section 7, A-1 and A-4 `[PROPOSED]` |
| Write signature | Section 6. Path rules `[ACCEPTED: FC]`. Command strings `[OPEN]` (FC-1) |
| Escalation | On a failed verification or rollback, FR-18 and FR-25. Missing or stale signal, FR-16 `[ACCEPTED]` |
| Risk | Section 5, A-1 and A-4 `[PROPOSED]` |
| PRD | FR-1, FR-8, FR-14, FR-16, FR-19, FR-51, FR-60, FR-78, PT-02, PT-03, PT-04, PT-26 |

### F-04: Saturated network link

| Field | Content |
|---|---|
| Component | Node network link `[ACCEPTED]` (FR-1) |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | Throughput at link capacity, latency and drops `[PROPOSED]` |
| Detection | `netdev` byte counters against link speed `[ASSUMPTION]`. Levels `[OPEN]` (OQ-12) |
| Prediction | Partial. Method: trend on link use (FR-11 example) `[PROPOSED]`. Not built `[ACCEPTED: FC]` |
| Diagnosis | L1 names the interface and top pods where readable `[PROPOSED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]` |
| Allowlist entry | None, report only |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Incident and warning. FR-25 triggers apply `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-1, FR-7, FR-11 |

### F-05: Certificate expiry

| Field | Content |
|---|---|
| Component | Cluster TLS certificates `[ACCEPTED]` (FR-4) |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | TLS handshakes fail after the expiry date `[PROPOSED]` |
| Detection | Source `[OPEN]` (OD-05, `architecture.md` A-23). Nightshift does not read TLS Secrets (FR-38) `[ACCEPTED]` |
| Prediction | Yes, only if expiry information is available. Method: time to a known expiry date (FR-11) `[ACCEPTED: FC]`. Not built |
| Diagnosis | L1 names the certificate and its owner where known `[PROPOSED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]` |
| Allowlist entry | None, report only |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Warning within the horizon `[OPEN]` (OQ-12). FR-25 triggers apply `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-4, FR-11, FR-38, OD-05 |

### F-06: Inode exhaustion

| Field | Content |
|---|---|
| Component | Node filesystem inodes `[ACCEPTED]` (FR-1) |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | File creation fails while free space remains `[PROPOSED]` |
| Detection | `node_filesystem_files` and `node_filesystem_files_free` (TD §3.1) `[ACCEPTED]` |
| Prediction | Yes. Method: linear trend as for disk (FR-11) `[PROPOSED]`. Levels `[OPEN]`. Not built `[ACCEPTED: FC]` |
| Diagnosis | L1 names the filesystem `[PROPOSED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]` |
| Allowlist entry | None, report only. A-4 is not extended to inodes `[ACCEPTED: FC]` |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Incident and warning. FR-25 triggers apply `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-1, FR-7, FR-11 |

### F-07: Node not ready

| Field | Content |
|---|---|
| Component | Node, host unreachable from both sources `[PROPOSED]` |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | Node Ready condition false or unknown, and no node agent reports `[PROPOSED]` |
| Detection | Node conditions (FR-4) and the node agent's absence in the coverage report (FR-6) `[ACCEPTED]` |
| Prediction | No `[ACCEPTED: FC]` |
| Diagnosis | L1 separates F-07 (both sources silent) from F-15 (agent reports, kubelet does not) `[PROPOSED]`. A hung NIC that makes the node NotReady is handled here `[ACCEPTED: FC]` |
| Remediation | Report on OMK and EKS. Kubernetes already taints and evicts on a NotReady node, and evictions need a reachable kubelet. A-6 never runs on a node that is not Ready `[ACCEPTED: FC]` |
| Allowlist entry | None, report only |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Incident. FR-25 triggers apply `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-4, FR-6, FR-25 |

### F-08: Pod crash loop

| Field | Content |
|---|---|
| Component | One pod, platform or customer `[ACCEPTED]` (FR-4) |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | Repeated container restarts, CrashLoopBackOff `[PROPOSED]` |
| Detection | Pod restart counts and events (FR-4) `[ACCEPTED]` |
| Prediction | No `[ACCEPTED: FC]` |
| Diagnosis | L1 reads exit codes and recent log lines where allowed `[PROPOSED]` |
| Remediation | Report on both platforms. Nightshift does not delete and recreate a crash-looping pod `[ACCEPTED: FC]` |
| Allowlist entry | None, report only |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Repeated failure triggers escalation (FR-25) `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-4, FR-25, FR-60 |

### F-09: PersistentVolume failure

| Field | Content |
|---|---|
| Component | A PersistentVolume and its claim `[ACCEPTED]` (FR-4) |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | Claim pending or lost, mount errors, pods stuck starting `[PROPOSED]` |
| Detection | PersistentVolume and claim status and events (FR-4) `[ACCEPTED]` |
| Prediction | No `[ACCEPTED: FC]` |
| Diagnosis | L1 names the volume, the claim and the affected pods `[PROPOSED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]` |
| Allowlist entry | None, report only |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Incident. FR-25 triggers apply `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-4, FR-7, FR-25 |

### F-10: Database or queue disk growth

| Field | Content |
|---|---|
| Component | Persistent volume of a managed database or queue, such as the Orvex illustration's Kafka `[ACCEPTED]` (FR-5) |
| Platform | OMK and EKS. Online expansion depends on the storage class `[OPEN]` (FC-7) |
| Symptoms | Volume use rises toward its critical level `[PROPOSED]` |
| Detection | Platform service metrics (FR-5) and volume use `[ACCEPTED]` |
| Prediction | Yes. Linear trend, as in the A-5 precondition (FR-8) `[ASSUMPTION]`. Levels `[OPEN]`. Not built `[ACCEPTED: FC]` |
| Diagnosis | L1 names the service, the volume and the predicted time to critical `[PROPOSED]` |
| Remediation | Appr (A-5) on both platforms `[ACCEPTED: FC]`. Managed databases and queues are customer-owned (UA-5), so the customer approves (AD-1) `[ACCEPTED]` |
| Allowlist entry | A-5 candidate `[ACCEPTED: FC]` |
| Preconditions | Predicted time to critical within the disk warning horizon. New size within the tested release's limits (PRD A-5) `[PROPOSED]` |
| Verification | Volume size and free space match the request. Growth headroom restored (PRD A-5) `[PROPOSED]` |
| Rollback kind | Irreversible. A volume cannot shrink (PRD A-5) `[ACCEPTED]` |
| Safe state | Section 7, A-5 `[PROPOSED]` |
| Write signature | Section 6, A-5 `[PROPOSED]` |
| Escalation | FR-18, FR-25 `[ACCEPTED]`. A change beyond the tested limits becomes a proposal (FR-20) `[ACCEPTED]` |
| Risk | Risky by rule 2 `[ACCEPTED]` |
| PRD | FR-5, FR-8, FR-20, FR-21, FR-51, FR-60, OQ-15, OQ-16 |

### F-11: etcd latency

| Field | Content |
|---|---|
| Component | etcd and the API server's storage path `[ACCEPTED]` (FR-4) |
| Platform | OMK where visible. EKS control plane is AWS-owned and not available (FR-3) `[ACCEPTED]` |
| Symptoms | Slow API requests and slow leader writes `[PROPOSED]` |
| Detection | etcd or API server storage metrics, where OMK exposes them. Source `[OPEN]` (OD-05, `architecture.md` A-23) |
| Prediction | Partial. Method: latency trend `[PROPOSED]`. Visibility `[OPEN]`. Not built `[ACCEPTED: FC]` |
| Diagnosis | L1 reports the metric and its trend `[PROPOSED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]` |
| Allowlist entry | None, report only |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Incident. FR-25 triggers apply `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-3, FR-4, OD-05 |

### F-12: SMART disk failure

| Field | Content |
|---|---|
| Component | A physical disk on a node `[ACCEPTED]` (FR-2) |
| Platform | OMK. SMART is off on hardware that needs `privileged: true` (AD-24) `[ACCEPTED: ARCH]`. EKS: not available (FR-3) `[ACCEPTED]` |
| Symptoms | SMART health failing, reallocated or pending sectors `[PROPOSED]` |
| Detection | `smartctl_exporter` in its own minimal pod (AD-24) `[ACCEPTED: ARCH]`. Device access per disk type `[OPEN]` (D-4) |
| Prediction | Partial. Method: SMART attribute trends `[PROPOSED]`. Not built `[ACCEPTED: FC]` |
| Diagnosis | FR-30 names the device, the node, the effect and the recommended action `[ACCEPTED]` |
| Remediation | OMK: Appr, on a confirmed failure only. EKS: Report `[ACCEPTED: FC]` |
| Allowlist entry | A-6 candidate `[ACCEPTED: FC]` |
| Preconditions | Two-source confirmation (PRD A-6) `[PROPOSED]`. Sufficient-evidence rule `[OPEN]` (FC-2). Node Ready, kubelet reachable, and no pod on the node that AD-7 marks never evictable `[ACCEPTED: FC]` |
| Verification | Pods rescheduled and ready. Node cordoned (PRD A-6) `[PROPOSED]` |
| Rollback kind | Rollback procedure: uncordon (PRD A-6) `[PROPOSED]` |
| Safe state | Section 7, A-6. Step 1 `[PROPOSED]`. Step 2 `[ACCEPTED: ARCH]` |
| Write signature | Section 6, A-6 `[PROPOSED]` |
| Escalation | FR-18, FR-25 `[ACCEPTED]` |
| Risk | Section 5, A-6 `[ACCEPTED: FC]` |
| PRD | FR-2, FR-3, FR-30, FR-60, OQ-5 |

### F-13: ECC memory errors

| Field | Content |
|---|---|
| Component | Memory on a node `[ACCEPTED]` (FR-2) |
| Platform | OMK. EKS: not available (FR-3) `[ACCEPTED]` |
| Symptoms | Correctable error counts rise, or an uncorrectable error occurs `[PROPOSED]` |
| Detection | `edac` collector (TD §3.1) `[ACCEPTED]`. Coverage per memory controller is not verified (OQ-5) `[OPEN]` |
| Prediction | Partial. Method: correctable error count trend `[PROPOSED]`. Not built `[ACCEPTED: FC]` |
| Diagnosis | FR-30 plain-language explanation `[ACCEPTED]` |
| Remediation | OMK: Appr, on a confirmed failure only. Correctable errors alone: Report. EKS: Report `[ACCEPTED: FC]` |
| Allowlist entry | A-6 candidate `[ACCEPTED: FC]` |
| Preconditions | Sufficient-evidence rule `[OPEN]` (FC-2). An uncorrectable error is an example of evidence only `[ACCEPTED: FC]`. Node Ready, kubelet reachable, and no pod on the node that AD-7 marks never evictable `[ACCEPTED: FC]` |
| Verification | Pods rescheduled and ready. Node cordoned (PRD A-6) `[PROPOSED]` |
| Rollback kind | Rollback procedure: uncordon (PRD A-6) `[PROPOSED]` |
| Safe state | Section 7, A-6. Step 1 `[PROPOSED]`. Step 2 `[ACCEPTED: ARCH]` |
| Write signature | Section 6, A-6 `[PROPOSED]` |
| Escalation | FR-18, FR-25 `[ACCEPTED]` |
| Risk | Section 5, A-6 `[ACCEPTED: FC]` |
| PRD | FR-2, FR-3, FR-30, FR-60, OQ-5 |

### F-14: NIC errors

| Field | Content |
|---|---|
| Component | NIC on a node `[ACCEPTED]` (FR-2) |
| Platform | OMK. EKS: not available (FR-3) `[ACCEPTED]` |
| Symptoms | Rising receive or transmit error counters, CRC errors, drops `[PROPOSED]` |
| Detection | `ethtool` and `netdev` error counters (TD §3.1) `[ACCEPTED]`. Collectors with all capabilities dropped `[OPEN]` (D-5) |
| Prediction | Partial. Method: error counter trend `[PROPOSED]`. Not built `[ACCEPTED: FC]` |
| Diagnosis | FR-30 plain-language explanation `[ACCEPTED]`. L1 separates F-14 (errors) from F-01 (hang) `[PROPOSED]` |
| Remediation | OMK: Appr, on a confirmed failure only. Error counters alone: Report. EKS: Report `[ACCEPTED: FC]` |
| Allowlist entry | A-6 candidate `[ACCEPTED: FC]` |
| Preconditions | Sufficient-evidence rule `[OPEN]` (FC-2). Independent signal sources are an example of evidence only `[ACCEPTED: FC]`. Node Ready, kubelet reachable, and no pod on the node that AD-7 marks never evictable `[ACCEPTED: FC]` |
| Verification | Pods rescheduled and ready. Node cordoned (PRD A-6) `[PROPOSED]` |
| Rollback kind | Rollback procedure: uncordon (PRD A-6) `[PROPOSED]` |
| Safe state | Section 7, A-6. Step 1 `[PROPOSED]`. Step 2 `[ACCEPTED: ARCH]` |
| Write signature | Section 6, A-6 `[PROPOSED]` |
| Escalation | FR-18, FR-25 `[ACCEPTED]` |
| Risk | Section 5, A-6 `[ACCEPTED: FC]` |
| PRD | FR-2, FR-3, FR-30, FR-60, OQ-5 |

### F-15: Kubelet failure

| Field | Content |
|---|---|
| Component | Kubelet on a node whose host is alive `[PROPOSED]` |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | Node status goes stale while the node agent still reports the host `[PROPOSED]` |
| Detection | Node conditions (FR-4) compared with node agent reports (FR-1). Conflicting signals `[PROPOSED]` |
| Prediction | No `[ACCEPTED: FC]` |
| Diagnosis | L1 reads kubelet log lines through Fluent Bit where available `[PROPOSED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]` |
| Allowlist entry | None, report only. No kubelet restart exists on the allowlist `[ACCEPTED]` |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Conflicting signals trigger escalation (FR-25) `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-1, FR-4, FR-13, FR-25 |

### F-16: DNS failure

| Field | Content |
|---|---|
| Component | Cluster DNS, such as CoreDNS `[PROPOSED]` |
| Platform | OMK and EKS. CoreDNS ownership as an EKS add-on `[OPEN]` (FC-6) |
| Symptoms | Name resolution fails or times out in pods `[PROPOSED]` |
| Detection | Signal source `[OPEN]` (FC-5) |
| Prediction | No `[ACCEPTED: FC]` |
| Diagnosis | L1 reports DNS pod health where it reads it `[PROPOSED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]` |
| Allowlist entry | None, report only. CoreDNS is not added to A-2 in v1 `[ACCEPTED: FC]` |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Incident. FR-25 triggers apply `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-5, FR-25 |

### F-17: Audit service full or down

| Field | Content |
|---|---|
| Component | Nightshift audit service, one replica (AD-26) `[ACCEPTED: ARCH]` |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | Audit writes fail. Anchors stop `[ACCEPTED]` |
| Detection | The watchdog sees anchors stop and alerts (NFR-11) `[ACCEPTED]` |
| Prediction | Partial. "Full" follows a disk trend on its volume. "Down" has no warning `[ACCEPTED: FC]` |
| Diagnosis | The audit outage is escalated (NFR-19) `[ACCEPTED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]`. Detection continues in memory. Incident and warning records buffer in the controller. Writes to the audit service stop. Actions that need an acknowledged audit record stop `[ACCEPTED: FC]`. Buffer size `[OPEN]` (`architecture.md` A-12) |
| Allowlist entry | None, report only. Nightshift never grows its own audit volume `[ACCEPTED: FC]` |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | Every action and credential issue stops (AD-26) `[ACCEPTED: ARCH]` |
| Write signature | None, report only |
| Escalation | NFR-19, NFR-11 `[ACCEPTED]` |
| Risk | None, report only |
| PRD | NFR-7, NFR-11, NFR-19, PT-28 |

### F-18: Platform database or queue unhealthy

| Field | Content |
|---|---|
| Component | A managed platform database or queue, such as an unavailable replica or growing lag `[ACCEPTED: FC]`. Customer-owned (UA-5) `[ACCEPTED]` |
| Platform | OMK and EKS `[ACCEPTED: FC]` |
| Symptoms | A replica is unavailable, or replication or consumer lag grows `[PROPOSED]` |
| Detection | FR-5 health metrics and platform logs `[ACCEPTED: FC]` |
| Prediction | Partial. Method: lag or replica health trend, provisional `[ACCEPTED: FC]`. Levels `[OPEN]` (OQ-12). Not built |
| Diagnosis | L1 names the service and the unhealthy replica or the lag `[PROPOSED]` |
| Remediation | Report on both platforms. These services are customer owned (UA-5), and no safe action exists in v1 `[ACCEPTED: FC]` |
| Allowlist entry | None, report only |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | None, report only |
| Write signature | None, report only |
| Escalation | Incident. FR-25 triggers apply `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-5, FR-7, FR-25, UA-5 |

### F-19: Lease lapse

| Field | Content |
|---|---|
| Component | The cluster's remediation lease from Orvex central `[ACCEPTED]` (FR-79) |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | Renewal fails. Automatic actions stop when the lease lapses `[ACCEPTED]` |
| Detection | The executor, the issuer and each actuator check the lease themselves (FR-79). The watchdog sees a quiet cluster (NFR-11) `[ACCEPTED]` |
| Prediction | No `[ACCEPTED: FC]` |
| Diagnosis | L1 reports the last renewal and the gateway state `[PROPOSED]`. Known countdown after renewal fails, not a prediction `[ACCEPTED: FC]`. The lease life of 4 h is `[GUESS]` `[ACCEPTED: FC]` |
| Remediation | Report on both platforms. Without a valid lease, every action is proposed as approval required (FR-79) `[ACCEPTED]` |
| Allowlist entry | None, report only |
| Preconditions | None, report only |
| Verification | None, report only |
| Rollback kind | None, report only |
| Safe state | Monitoring, warning and recording continue (FR-79) `[ACCEPTED]` |
| Write signature | None, report only |
| Escalation | On renewal, pending revocations and kill-switch state apply before any automatic action (FR-79) `[ACCEPTED]` |
| Risk | None, report only |
| PRD | FR-79, PT-37 |

### F-20: Failed remediation

| Field | Content |
|---|---|
| Component | Any allowlist entry whose verification fails and whose rollback then fails `[ACCEPTED: FC]` |
| Platform | OMK and EKS `[ACCEPTED]` |
| Symptoms | The verification check fails or the failure recurs in the watch period. The rollback then fails `[ACCEPTED]` |
| Detection | The verification module records the result (FR-17). Rollback failure is recorded (FR-18) `[ACCEPTED]` |
| Prediction | No `[ACCEPTED: FC]` |
| Diagnosis | L1 records which step failed `[PROPOSED]` |
| Remediation | Report on both platforms `[ACCEPTED: FC]`. Nightshift stops all actions on that resource and escalates (FR-18). Automatic actions stay stopped on that blast radius, and for the same action ID across the cluster, until a person clears them (FR-61 (d)). Every further action on the resource is approval required until a person closes the incident (FR-58) `[ACCEPTED]` |
| Allowlist entry | The entry that failed `[ACCEPTED: FC]` |
| Preconditions | Not applicable |
| Verification | Not applicable. Nothing is retried `[ACCEPTED]` |
| Rollback kind | The failed entry's own kind, which did not succeed `[ACCEPTED: FC]` |
| Safe state | Whatever state the failed rollback left. It may be partially changed. **Nightshift does not repair it automatically** `[ACCEPTED: FC]` |
| Write signature | The failed entry's signature. No further write runs `[ACCEPTED]` |
| Escalation | Failed rollback is an escalation trigger (FR-25). Other automatic actions elsewhere continue (FR-61 (d), PT-09) `[ACCEPTED]` |
| Risk | Recovery needs a person (FR-18, FR-58) `[ACCEPTED]` |
| PRD | FR-17, FR-18, FR-25, FR-58, FR-61, PT-09 |

## 10. Blockers per action

| Action | Class | IB-1 | IB-2 | Action-specific blockers |
|---|---|---|---|---|
| A-1 | Auto | Does not apply. Automatic, with no approval signature (FR-78 (f)) `[ACCEPTED]` | Does not apply. Host action, no gate `[ACCEPTED]` | Host command strings `[OPEN]` (FC-1). OQ-12 levels `[OPEN]`. EKS actuator untested (AD-16, D-3) `[OPEN]`. Needs a valid lease (FR-79), and the lease service has no hosting design `[OPEN]` |
| A-4 temp files | Appr | Blocks it `[ACCEPTED]` | Does not apply. Host action `[ACCEPTED]` | Host command strings `[OPEN]` (FC-1). OQ-12 levels `[OPEN]`. DQ-5 for the actuator `[OPEN]` until tested (`architecture.md` A-3). EKS actuator (AD-16) `[OPEN]` |
| A-4 customer volume | Forbidden | Not applicable, forbidden | Not applicable, forbidden | Never offered `[ACCEPTED: FC]` |
| A-5 | Appr | Blocks it `[ACCEPTED]` | Blocks it, together with IB-1, under T4 (`docs/security/threat-model.md` TM-29) `[ACCEPTED: TM]`. Farah's Phase 7 ruling (26 November 2026). Two separate points. (1) IB-2 is unsolved: the gate cannot tie a write to its exact credential (`architecture.md` A-1) `[OPEN]`. Until then the gate's grant check is not claimed (AD-20) `[ACCEPTED: ARCH]`. (2) AD-20's working assumption is that the gate reads the snapshot from the audit service, which is usable only once IB-2 gives a reliable lookup key `[ASSUMPTION]`. That lookup is not built and not guaranteed. How the gate gets the snapshot is `[OPEN]` (`architecture.md` A-2) | Storage class expansion `[OPEN]` (FC-7). OQ-12 levels `[OPEN]`. Name pattern `[OPEN]` (FC-3). Customer approval (UA-5) `[ACCEPTED]`. Kubernetes 1.30 or later on OMK `[ASSUMPTION]` |
| A-6 | Appr | Blocks it `[ACCEPTED]` | Same as A-5 | Sufficient-evidence rule `[OPEN]` (FC-2). Name pattern `[OPEN]` (FC-3). Hardware coverage (OQ-5) `[OPEN]`. Ready nodes with a reachable kubelet only, and refused on a node hosting a pod that AD-7 marks never evictable `[ACCEPTED: FC]`. Kubernetes 1.30 or later on OMK `[ASSUMPTION]` |

- **IB-1** blocks approval-required actions only, because no component ships approval-signature verification (AD-6, AD-20) `[ACCEPTED]`.
- **IB-2** concerns the executor write gate, so only Kubernetes API writes: A-5 and A-6 `[ACCEPTED: FC]`. Under T4, A-5 and A-6 stay blocked until IB-1 and IB-2 are both solved `[ACCEPTED: TM]` (Farah's Phase 7 ruling, 26 November 2026).
- **IB-3** blocks every grant promotion. It blocks no single action. See section 8 `[ACCEPTED: FC]`.

**Residual risk (AD-15).** A token carries the executor ServiceAccount's whole RBAC and can be used more than once in its life. Only the gate can scope it to one action, and that depends on IB-2 `[ACCEPTED: ARCH]`. This applies to every Kubernetes API write in the catalogue: A-5 and A-6 `[ACCEPTED: FC]`. It is a residual risk, not a blocker `[ACCEPTED: FC]`. A compromised executor and gate together can write for the life of one token. This belongs to `docs/security/threat-model.md` `[ACCEPTED: ARCH]`.

## 11. Remaining discrepancies

**PRD tensions for a later PRD revision.** PRD revision 7 is not edited and its metrics do not change `[ACCEPTED: FC]`. Phase 7 note, 28 November 2026: PRD revision 8 carries TN-1 to TN-5 as notes on FR-11, SM-8, the FR-60 A-1, A-4 and A-6 rows, PT-05 and PT-23, as Farah's proposals not validated by Orvex. Requirement text, IDs and metrics are unchanged, so each tension stays open under OQ-11 and OQ-16.

| # | PRD item | Tension |
|---|---|---|
| TN-1 | SM-8 | A-1 covers one failure type. Whether it reaches 30% of incidents depends on incident frequency (OQ-3), which is unknown. The target cannot be shown `[ACCEPTED: FC]` |
| TN-2 | PT-23 | PT-23 tests A-4 on temporary files moving from automatic to held. A-4 on temporary files is now approval required. When the target becomes customer attached, A-4 is Forbidden, so the result is refused, not held `[ACCEPTED: FC]` |
| TN-3 | PT-05 and FR-60 | PT-05 expects A-4 on a customer volume to be held as an approval request. It is now forbidden and refused. FR-60's starting classes for A-4 and A-6 are tightened |
| TN-4 | FR-11 | It needs a replay test per predictable item. None exists, and none is claimed |
| TN-5 | PRD A-1 and FR-60 | They say rotate and compress and require growth to stop. Under this catalogue A-1 handles closed rotated files only, so it frees space but cannot stop an active log from growing. Carried to the Phase 7 consistency pass `[ACCEPTED: FC]` |

## 12. Open items

**Owned by this catalogue.**

| # | Item | Section | Status |
|---|---|---|---|
| FC-1 | Host command strings for A-1 and A-4 temporary files | §6 | `[OPEN]` |
| FC-2 | A-6 sufficient-evidence rule | §4 | `[OPEN]` |
| FC-3 | Name patterns from the signed ownership map for A-5 and A-6 | §6 | `[OPEN]` |
| FC-4 | IB-3, grant promotion threshold. Values of incident count, pass rate and observation window. Needs real incident data | §8 | `[OPEN]`. Not solved |
| FC-5 | DNS signal source | F-16 | `[OPEN]` |
| FC-6 | CoreDNS ownership as an EKS add-on | F-16 | `[OPEN]` |
| FC-7 | Online volume expansion per storage class for A-5 | F-10 | `[OPEN]` |

**Owned elsewhere.** These appear here and are resolved in the named document.

| Item | Owner | Status |
|---|---|---|
| IB-1, approval-signature verification | `docs/security/threat-model.md` | `[OPEN]`. Not solved |
| IB-2, link from an API write to its credential | `architecture.md` A-1 | `[OPEN]`. Not solved |
| OQ-12, warning and critical levels and horizons | `research/open-questions.md` | `[OPEN]` |
| OQ-5, hardware coverage, including `edac` | `research/open-questions.md` | `[OPEN]` |
| OQ-16, Orvex illustration rows for A-5 and A-6 | `research/open-questions.md` | `[OPEN]` |
| OD-05, certificate expiry and etcd latency sources | `architecture.md` A-23 | `[OPEN]` |
| DQ-5 for the actuator | `architecture.md` A-3 | `[OPEN]` |
| Host actions on Amazon Linux managed node groups | `deployment-models.md` D-3, `architecture.md` A-29 | `[OPEN]` |
| OMK Kubernetes versions, including 1.30 or later | `deployment-models.md` D-2 | `[OPEN]`. 1.30 or later is `[ASSUMPTION]` |
| SMART device access per disk type | `deployment-models.md` D-4 | `[OPEN]` |
| `ethtool` and `netdev` with all capabilities dropped | `deployment-models.md` D-5 | `[OPEN]` |
| Controller buffer size during an audit service outage | `architecture.md` A-12 | `[OPEN]` |
| Lease service hosting | `docs/architecture/architecture.md` §14 A-31 (§15 until 28 November 2026). The cost model uses a labelled proxy. Until Phase 7 the owner was `docs/economics/cost-model.md` (Phase 7 note, 26 November 2026) | `[OPEN]` |
| AD-15 token reuse residual risk | `docs/security/threat-model.md` | `[ACCEPTED: ARCH]` as a residual risk |

Nothing in this catalogue is built or tested `[ACCEPTED]`.
