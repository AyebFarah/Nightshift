# Nightshift deployment models

| Status | |
|---|---|
| Source | The spine, `ARCHITECTURE-SPINE.md`, in the IR1 architecture folder under `_bmad-output/planning-artifacts/architecture/`, kept in the repository. Status draft |
| Built | Nothing |
| Tested | Nothing. Every test named here is planned |
| Labels | As defined in `architecture.md` §1. None of the accepted items is validated by Orvex |

IB-1, IB-2 and IB-3 are open implementation blockers `[ACCEPTED]`. Nothing here solves any of them `[ACCEPTED]`.

This document holds AD-16, AD-23 and AD-24 and the differences between OMK and EKS. Components and their counts are in `architecture.md` §4. Diagrams: `diagrams/deployment-omk.mmd` and `diagrams/deployment-eks.mmd`.

## 1. One stack on both platforms

- OMK and EKS run one stack. Differences are limited to hardware signals, host access and cloud services (TD §6) `[ACCEPTED]`.
- OMK's CNI, storage class, Kubernetes versions and audit-log access are `[OPEN]`.
- Every byte Nightshift sends outside the cluster leaves through the privacy gateway, on both platforms (AD-22) `[ACCEPTED]`.

| Topic | OMK | EKS |
|---|---|---|
| Supported nodes | OMK nodes. That every OMK cluster meets Kubernetes 1.30 is `[ASSUMPTION]` | Managed node groups on EC2 with Amazon Linux only `[ACCEPTED: ARCH]` |
| Not supported | None named | Fargate, EKS Auto Mode and Bottlerocket. Their nodes appear as *not available* in the coverage report `[ACCEPTED: ARCH]` |
| SMART pod | Runs in its own minimal pod where it works without `privileged: true` (AD-24) `[ACCEPTED: ARCH]` | Not deployed. SMART runs on OMK only `[ACCEPTED: ARCH]` |
| Host actions (A-1, A-4) | Through the node actuator (FR-78) `[ACCEPTED]` | Untested on Amazon Linux managed node groups `[OPEN]`. No host action is offered where the actuator does not work (PRD §14) `[ACCEPTED]` |
| Kubernetes versions | Unknown `[OPEN]` | 1.34 to 1.37 in standard support, and 1.31 to 1.33 in extended support (AWS documentation, checked at the time of the research). All meet the floor `[ACCEPTED]` |
| Node auto-repair | Not stated in the spine | Opt-in on managed node groups. It replaces or reboots nodes (AD-16) `[ACCEPTED: ARCH]` |
| Customer anchor sink | Ceph RGW Object Lock where available `[PROPOSED]` | S3-compatible storage with Object Lock in compliance mode `[PROPOSED]` |
| Egress enforcement | Depends on the CNI (OD-16) `[OPEN]` | Depends on the CNI (OD-16) `[OPEN]` |
| GPU (local and hosted mode, CM-D1) | GPU device plugin on GPU nodes `[PROPOSED]`. The GPU Operator is a privileged third-party component and belongs in the threat model `[PROPOSED]` | GPU device plugin on GPU nodes `[PROPOSED]` |

## 2. AD-16: Kubernetes floor and supported platforms

- **Binds:** FR-1, FR-3, FR-6, FR-68, FR-78, R5-5
- **Prevents:** API writes on a cluster where the gate cannot be scoped, and silent coverage gaps.
- **Rule:**
  - The Kubernetes floor is 1.30. Below it, no API-write action runs. Monitoring and host actions continue, and the coverage report says so. R5-5 is decided `[ACCEPTED: ARCH]`.
  - That every OMK cluster meets 1.30 is an assumption `[ASSUMPTION]`.
  - EKS in v1 means managed node groups on EC2 with Amazon Linux only. Fargate, EKS Auto Mode and Bottlerocket are not supported, and their nodes appear as *not available* in the coverage report. FR-1 applies to the supported node types (UA-11) `[ACCEPTED: ARCH]`. Not validated by Orvex.
  - Whether host actions (A-1, A-4) work on Amazon Linux managed node groups is untested (TD §6, TD §9.2) `[OPEN]`. No host action is offered where the actuator does not work (PRD §14) `[ACCEPTED]`.
  - EKS node auto-repair on managed node groups (opt-in) replaces or reboots nodes. It is another controller acting on nodes, which matters for FR-61, FR-63 and DQ-4. On EKS Auto Mode, which v1 does not support, it bypasses PodDisruptionBudgets (TD §6, AWS documentation) `[ACCEPTED: ARCH]`.

**Why the floor is 1.30 (AD-6).** The floor is Kubernetes 1.30 (R2-6) `[ACCEPTED]`. `matchConditions` are stable from 1.30, beta and on by default in 1.28 and 1.29, and alpha in 1.27 (kubernetes.io, checked at the time of the research). On 1.28 or 1.29 the feature could be disabled, which would make the `Fail` webhook gate kubelet too `[ACCEPTED]`.

## 3. AD-23: Delivery and the installer identity

- **Binds:** FR-54, FR-56, FR-57, FR-66, OQ-23
- **Prevents:** a delivery tool installing content Nightshift has not verified, and an unlisted privileged identity.
- **Rule:**
  - Nightshift verifies its own TUF metadata and image signatures, whatever tool delivers it `[ACCEPTED: ARCH]`.
  - Flux is the reference design. It reconciles only the Nightshift source and impersonates a dedicated installer ServiceAccount with limited rights. The rollout orchestrator pins every artefact by digest per stage `[ACCEPTED: ARCH]`.
  - The installer identity is a separate declared class. Its use is audited, anchored and notified to the customer. It holds rights equivalent to cluster-admin, a residual risk next to OQ-23 (UA-10) `[ACCEPTED: ARCH]`. Not validated by Orvex.
  - Runtime Orvex identities hold no cluster-admin role (PRD DC-4, FR-66) `[ACCEPTED]`.
  - The Sigstore policy-controller is scoped to Nightshift namespaces by a namespace label `[PROPOSED]`. ADR-IR1 §6 rejects namespace labels as a basis for ownership because they can be changed. Whether label scoping weakens FR-54 is not verified (TD §7) `[OPEN]`.
  - The installer's exact rights are OD-30 `[OPEN]`. Whether Orvex's own delivery tool replaces Flux is OD-15 `[OPEN]`. Both are in the open items of `architecture.md`.
- How Flux's registry traffic passes the privacy gateway is `[OPEN]` (AD-22, `architecture.md` A-17).

## 4. AD-24: Read-only telemetry on the node

- **Binds:** FR-1, FR-2, FR-55, FR-78
- **Prevents:** a telemetry container gaining host write access.
- **Rule:**
  - `node_exporter` and Fluent Bit run unprivileged, with read-only root filesystems, `seccomp: RuntimeDefault`, all capabilities dropped and only read-only mounts. Fluent Bit keeps its position database in `emptyDir` `[ACCEPTED: ARCH]`.
  - SMART runs on OMK in its own minimal pod, with its own ServiceAccount and no token. It has no egress, and it accepts only the Prometheus scrape. It gets only the device access and capability it needs. It never runs with `privileged: true` `[ACCEPTED: ARCH]`.
  - If SMART cannot work that way on some hardware, SMART is switched off on that hardware, and the FR-2 gap is recorded under PRD §14 `[ACCEPTED: ARCH]`. The raw device access risk remains and goes to the threat model as an accepted exception (`AI_LOG.md` §11 D) `[ACCEPTED: ARCH]`.
  - Which device access and capability SMART needs per disk type is `[OPEN]`. Whether the `ethtool` and `netdev` collectors work with all capabilities dropped is `[OPEN]` (TD §3.1).
  - Fluent Bit mounts the node's container log directory, which includes customer logs, so a compromised agent can read every pod's log file on its node (TD §7) `[ACCEPTED: ARCH]`. Confining the mount to platform-service log paths, where the platform's log layout allows it, is `[PROPOSED]`.
  - The GPU Operator on OMK GPU nodes is a privileged third-party component on every GPU node, and belongs in the threat model (TD §7) `[PROPOSED]`.

## 5. Egress on each platform

- A default-deny egress NetworkPolicy covers every Nightshift namespace. Only the privacy gateway may leave. The local model server has no egress `[PROPOSED]`.
- Enforcement depends on the CNI (OD-16) `[OPEN]`. Core NetworkPolicy has no FQDN peers, so restricting the gateway by name is also OD-16 `[OPEN]`.

## 6. Open items owned by this document

| # | Item | Section | Status |
|---|---|---|---|
| D-1 | OD-16, egress enforcement where the CNI does not enforce NetworkPolicy, and FQDN restriction for the gateway | §1, §5 | `[OPEN]` |
| D-2 | OMK's CNI, storage class, Kubernetes versions and audit-log access | §1 | `[OPEN]` |
| D-3 | Whether host actions (A-1, A-4) work on Amazon Linux managed node groups | §1, AD-16 | `[OPEN]` |
| D-4 | Device access and capability SMART needs per disk type | AD-24 | `[OPEN]` |
| D-5 | Whether the `ethtool` and `netdev` collectors work with all capabilities dropped | AD-24 | `[OPEN]` |
| D-6 | Whether namespace-label scoping of the Sigstore policy-controller weakens FR-54 | AD-23 | `[OPEN]` |

OD-15 and OD-30 are open items of `architecture.md` (A-25, A-27). OD-30 is also listed there under *Items owned elsewhere* for the threat model.
