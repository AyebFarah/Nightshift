# Nightshift safety and fleet learning

| Status | |
|---|---|
| Source | The spine, `ARCHITECTURE-SPINE.md`, in the IR1 architecture folder under `_bmad-output/planning-artifacts/architecture/`, kept in the repository. Status draft |
| Built | Nothing |
| Tested | Nothing. Every test named here is planned |
| Labels | As defined in `architecture.md` §1. None of the accepted items is validated by Orvex |

IB-1, IB-2 and IB-3 are open implementation blockers `[ACCEPTED]`. Nothing here solves any of them `[ACCEPTED]`.

This document holds AD-5, AD-17, AD-18 and AD-19, the kill switches and the short safety paths. The effective grant rule (AD-4) and the authority classes (AD-1, AD-2) are in `architecture.md`. Diagram: `diagrams/remediation-flow.mmd`.

## 1. Safety controls

- The executor enforces one lock per resource, a 10 min `[GUESS]` cooldown after any change on a resource, and at most 2 `[GUESS]` automatic attempts per target per 24 h `[GUESS]` (FR-19). At most 1 `[GUESS]` automatic action runs at a time per cluster. Before taking a lock, the executor checks that the new action's blast radius does not overlap a running action or pending rollback (FR-61) `[ACCEPTED]`.
- Across the fleet, one fleet rule's actions start on at most 5% `[GUESS]` of clusters per hour, with a random start delay (FR-61) `[ACCEPTED]`.
- No failure of any component widens permissions or allows an action without an acknowledged audit record (AD-27) `[ACCEPTED: ARCH]`.

## 2. Kill switches

- The Orvex kill switch (FR-65) and the customer kill switch (FR-26) are not grant states. While either is on, the action is refused in every class (AD-4) `[ACCEPTED]`.
- **Who reads which switch** `[ACCEPTED: ARCH]`:
  - The executor and the node actuator read the customer kill-switch resource and act on nothing if they cannot read it.
  - The issuer also checks both kill switches at credential issue. It reads the customer switch from the resource and the Orvex switch from the audit service copy.
  - The executor, the issuer and the node actuator check both switches at credential issue and at the start of each step.
  - The gate does not read either switch.
- **A kill-switch stop is a safe stop** `[ACCEPTED: ARCH]`. No automatic rollback runs. The action stops in its declared safe state and is escalated. FR-26 allows rollback or the declared safe state, and Nightshift uses the safe state.
- **Customer kill switch (FR-26).** It stops all remediation within 60 s `[GUESS]` in one of the customer's clusters, or in all of them at once. While it is on, queued actions do not start, an action in flight stops at its next safe step and is rolled back or left in its declared safe state, pending approval requests are cancelled, and unused tokens are rejected. Releasing it restarts nothing. Monitoring, warnings, notifications and the audit trail keep running `[ACCEPTED]`.
- **Orvex kill switch (FR-65).** Its scope is one cluster, one fleet rule or action ID across the fleet, or the whole fleet. It reaches online clusters within 5 min `[GUESS]` and has the same enforcement, audit and release properties as FR-26 `[ACCEPTED]`.
- The customer kill-switch state is a namespaced custom resource in the Nightshift namespace. Only the customer admin role writes it, except a holder of cluster-admin (OQ-23). Its readers are listed above. Every flip is audited, anchored and notified to Orvex (AD-12) `[ACCEPTED: ARCH]`. Its exact kind and name are `[OPEN]` (`architecture.md` A-11).
- The privacy gateway fetches the Orvex kill-switch state and writes it to the audit service. Each checking component reads it there and verifies its signature itself (AD-12) `[ACCEPTED: ARCH]`.
- The kill-switch path does not depend on the controller `[ACCEPTED: ARCH]`.

## 3. AD-5: Grants only tighten outside the release pipeline

- **Binds:** FR-42, FR-56, FR-57
- **Prevents:** a fleet rule loosening Orvex's advance consent.
- **Rule:**
  - A fleet rule never loosens a grant `[ACCEPTED]`.
  - A fleet rule may only tighten a grant to `co-approval-required`. It cannot revoke a grant. Every grant revocation goes only on the 2-of-3-signed revocation list (AD-4, AD-17) `[ACCEPTED: ARCH]`.
  - **A tightening only grows.** A lapsed, held or revoked fleet rule never lifts a tightening it applied. Only a release under FR-56 removes it `[ACCEPTED: ARCH]`.
  - Granting, or moving a grant to `consent-sufficient`, is a policy change under FR-56. A named person authorises it, it is signed 2 of 3, and it rolls out in stages `[ACCEPTED]`.
  - The grants that apply to a cluster, and their modes, are readable by that cluster's customer `[ACCEPTED]`.
  - The customer is notified before a promotion to `consent-sufficient` takes effect on their cluster. The approval request shown to a customer approver says when no Orvex person will review the action. Customers have no veto (Q1) `[PROPOSED]` (R2-18).
  - **Residual risk.** Loosening a grant removes Orvex's runtime check on every cluster at once. Staged rollout gives no protection against this. Only the named person and the 2-of-3 signatures do (ADR-IR1 §5, OQ-17) `[ACCEPTED]`.

## 4. AD-17: Signed artefacts, revocation, hold state and keys

- **Binds:** FR-40, FR-41, FR-43, FR-45, FR-54, FR-56, FR-57, FR-79, R5-3
- **Prevents:** a detection-only key signing remediation content, a single key revoking trust, and clusters disagreeing on whether a rule is held.
- **Rule:**
  - Releases, policy bundles, fleet rules, the ownership map and the approver key roster use TUF metadata `[ACCEPTED: ARCH]`. The client library `go-tuf` v2 is `[PROPOSED]`.
  - Container images are signed with cosign `[PROPOSED]`. The transparency log choice is OD-13 `[OPEN]`.
  - Fleet rules live in one TUF repository with two terminating delegated roles on paths that never overlap: `rules/detection` and `rules/remediation`. The top-level targets role needs 2-of-3 signatures. The release pipeline tests that the paths do not overlap. The cluster loader enforces a strict detection-only schema by path and refuses a rule ID that appears under both paths `[ACCEPTED: ARCH]`. The detection-only key is limited to 5 `[GUESS]` rules per day (FR-40) `[ACCEPTED]`. The cluster-side enforcement of that limit is OD-20 `[OPEN]`.
  - **Fleet rule validity (FR-45).** Each rule carries a signed validity period of 7 days `[GUESS]` that Orvex central renews. A cluster stops using a lapsed rule to trigger actions, but still uses it for detection. A reconnecting cluster checks revocations before any rule-triggered action `[ACCEPTED]`. A lapse never lifts a grant tightening (AD-5) `[ACCEPTED: ARCH]`.
  - Only an entry on this 2-of-3-signed revocation list revokes a grant. A fleet rule cannot revoke one, and may only tighten it to `co-approval-required` (AD-5) `[ACCEPTED: ARCH]`.
  - Each revocation entry, for a policy grant or an Orvex approver key, is a COSE_Sign signed by at least two distinct keys of three pinned revocation keys. The whole list is wrapped in a COSE_Sign1 by the list key for order and freshness. A verifier checks two distinct pinned keys per entry, a higher list version, that every earlier entry is kept, and freshness `[ACCEPTED: ARCH]`.
  - Hold state is a signed rule-state document in deterministic CBOR with COSE. It travels in every lease and is also pushed. One pipeline hold key may place a hold. Releasing a hold needs the authorised person's own signature plus 2-of-3 signatures. The freshness bound is 15 min `[GUESS]`, and a stale state means the rule is held `[ACCEPTED: ARCH]`.
  - The hold state carries a monotonic version. Each cluster verifies it as it verifies the rule itself, and refuses a state older than the one it holds. A reconnecting cluster applies the latest hold state before any rule-triggered action (R5-3) `[ACCEPTED]`. A disconnected cluster in practice runs no rule-triggered action (TD-17) `[ACCEPTED: ARCH]`.
  - Orvex central re-signs the hold state every 5 min `[GUESS]`, whether or not it changed. Freshness runs from the signed issue time against the lease's trusted time source. When the push stream is down, the cluster polls every 5 min `[GUESS]` `[ACCEPTED: ARCH]`.
  - The controller, executor, issuer and node actuator each check the hold state themselves (R5-3) `[ACCEPTED]`.
  - Leases are COSE_Sign1 over deterministic CBOR, signed by the central lease key `[PROPOSED]`.
  - **Lease validity** (PRD §3 *Remediation lease*, FR-79) `[ACCEPTED]`. A lease is valid only if its signature verifies against the Orvex lease-signing key and that key is not revoked, it was issued for this cluster, the current time is within its validity period, and it is not older than the newest lease that component has accepted. The executor, the credential issuer and each node actuator run the same check. The lease is renewed every 15 min `[GUESS]` and valid for 4 h `[GUESS]`.
  - The Orvex Security Owner role holds the signing, revocation, hold and detection-only keys in hardware-backed storage. No individual is named (UA-8) `[ACCEPTED: ARCH]` as a design `[ASSUMPTION]`. Not validated by Orvex. Key holders are OQ-17 `[OPEN]`.

## 5. AD-18: Rollout, rollback and emergency patches

- **Binds:** FR-40, FR-43, FR-45, FR-56, FR-57, FR-81, R5-1, R5-2, R5-4, DQ-3
- **Prevents:** a rollback, patch or orchestrator bypassing signing, and clusters treating unfinished verifications differently.
- **Rule:**
  - One TUF repository with stage targeting by the central distribution service. The orchestrator is not a trust root. Clusters verify TUF metadata and image signatures themselves, so a compromised orchestrator can delay or misroute a release but cannot make a cluster accept an unsigned or older version `[PROPOSED]`.
  - The orchestrator evaluates the FR-43 and FR-56 halt conditions and pins every artefact by digest per stage. Promotion between stages needs the same human authorisation as the release `[PROPOSED]`.
  - Hold and release documents travel in the lease, not through the orchestrator (AD-17) `[ACCEPTED: ARCH]`.
  - If the orchestrator is down, no new release or rule reaches clusters, and running clusters keep their current signed content. That is a safe failure `[ACCEPTED: ARCH]`.
  - A rollback is republished under a new, higher version. It always needs 2-of-3 signatures and a recorded human decision. It skips the stage minimums and goes to every cluster that received the failed release `[ACCEPTED: ARCH]`.
  - A rollback that would loosen anything, such as restoring a consent-sufficient grant, follows the full staged path. A rollback never restores a revoked grant or key. A rollback that changes a grant record cancels pending requests on that grant `[ACCEPTED: ARCH]`.
  - An emergency patch never bypasses signing or the 2-of-3 rule. Only the stage minimums may be shortened, with a recorded human decision `[ACCEPTED: ARCH]`.
  - An unfinished verification never counts as a pass. After the FR-43 7 day `[GUESS]` bound it goes to the person authorised under FR-40. No new timeout is set (R5-1, R5-2) `[ACCEPTED: ARCH]`. How the rollout pipeline collects finished verification results from canary clusters is `[OPEN]` (R5-1).
  - Detection-only incidents from rollout appear in the first daily summary after full rollout. If the rule is halted or revoked, they stay in the audit trail only. Orvex and customer summaries follow the same timing (R5-4) `[ACCEPTED: ARCH]`.
  - A grant's promotion to `consent-sufficient` follows staged rollout like other policy changes, and stays blocked by IB-3 `[ACCEPTED]`.
- Cohort assignment, and how cohorts cover OMK, EKS and every hardware family, is `[OPEN]`.
- R5-8 and CL-10 are `[OPEN]`.

## 6. AD-19: A grant change during a step

- **Binds:** FR-43, FR-52, FR-68, NFR-10, DQ-4
- **Prevents:** a multi-step action continuing under changed authority.
- **Rule:**
  - This rule covers a grant change and a grant's expiry during a step (AD-4) `[ACCEPTED: ARCH]`.
  - The gate wins. A write already admitted completes. Every later write in that action is refused `[ACCEPTED: ARCH]`.
  - **Until IB-2 is solved**, the gate's grant check is not claimed as working (AD-20). The executor's step-start lookup is then the mid-action check. The executor writes a shared *action halted* record in the audit service, and the issuer and the actuator read it (AD-12) `[ACCEPTED: ARCH]`.
  - The action stops in its declared safe state and is escalated. Verification never counts as a pass after a partial stop, and the incident moves to *waiting for a person*. Continuing needs a new request with new approvals `[ACCEPTED: ARCH]`.
  - After a refused write, no automatic rollback runs. The action stops in its safe state and is escalated `[ACCEPTED: ARCH]`.
  - A kill-switch stop counts as a safe stop. No automatic rollback runs. The action stops in its declared safe state and is escalated (§2) `[ACCEPTED: ARCH]`.
  - FR-43's "finish the current step" covers a rule withdrawn for misfire with no authority change, and does not apply here `[ACCEPTED: ARCH]`.
  - Every multi-step allowlist entry declares a safe state after each step. For A-6 that is a cordoned node with some pods evicted `[ACCEPTED: ARCH]`. Per-entry safe states are `[PROPOSED]` in `failure-catalogue.md` section 7. Until Phase 7 this read `[OPEN]` (Phase 7 note, 26 November 2026).
- After an executor restart the action never continues. It stops in its declared safe state and is escalated, as in DQ-4. The controller re-proposes it as a new request with new approvals (AD-27) `[ACCEPTED: ARCH]`.

## 7. Short safety paths

All values are `[GUESS]`, and none is measured `[ACCEPTED: ARCH]`.

| Path | Budget | Source |
|---|---|---|
| Customer kill switch | 60 s | FR-26 |
| Orvex kill switch, online clusters | 5 min | FR-65 |
| Grant and key revocation | Pushed in 5 min, re-signed every 5 min, fresh for 15 min. Polled every 5 min when the stream is down | AD-4, Farah, ARCH round |
| Hold state | Re-signed every 5 min, fresh for 15 min. Polled every 5 min when the stream is down | AD-17, Farah, ARCH round |
| Fleet rule revocation | 15 min to 99% of online clusters | FR-45 |

The kill-switch and revocation paths do not depend on the controller or the approval service `[ACCEPTED: ARCH]`.

## 8. Approvals while nobody answers

- For a `customer`-class action, Orvex operators are informed and cannot approve. For a `cross-boundary` action, both chains are reminded, and an Orvex co-approval never replaces the customer's (FR-59, AD-2) `[ACCEPTED]`.
- A request expires at 60 min `[GUESS]`. The controller re-proposes it if still needed (FR-24, AD-8) `[ACCEPTED: ARCH]`.
- The reminder cadence with two chains is `[OPEN]` (OQ-2).

## 9. Open items owned by this document

| # | Item | Section | Status |
|---|---|---|---|
| S-1 | Reminder cadence with two chains (FR-59, OQ-2) | §8 | `[OPEN]` |
| S-2 | R5-1, how the rollout pipeline collects finished verification results from canary clusters | AD-18 | `[OPEN]` |
| S-3 | R5-3 propagation target, under OQ-9 | PRD §15 R5-3, OQ-9 | `[OPEN]` |
| S-4 | R5-8 and CL-10 | AD-18 | `[OPEN]` |
| S-5 | Cohort assignment, and coverage of OMK, EKS and every hardware family | AD-18 | `[OPEN]` |
| S-6 | OD-20, cluster-side enforcement of the detection-only key's daily limit | AD-17 | `[OPEN]` |

These open items appear here but are owned elsewhere, and are listed in `architecture.md` §15: OD-13 (threat model), OQ-17 key holders (`research/open-questions.md`), IB-3 and per-entry safe states (failure catalogue). The customer kill-switch resource kind and name is `architecture.md` A-11.
