# AI Usage Log: Nightshift

## 1. How I used Claude Code and BMAD

I developed the Nightshift design package using Claude Code with Claude Opus 5.5 and the BMAD method. I used BMAD to structure the work across the product brief, requirements, architecture and review stages.

I treated Claude Code as a development and documentation assistant. I provided the project context, defined the scope, established the constraints, answered design questions, evaluated suggestions and made the final decisions.

I did not simply accept generated content. I reviewed proposed solutions, challenged assumptions, requested corrections and changed decisions whenever I considered another approach safer or more appropriate for Nightshift.

Throughout the project, I followed three principles:

- **I own the decisions.** Technical and architectural choices recorded in this repository represent my decisions or explicitly identified proposals awaiting my approval.
- **I distinguish verification from generation.** A document being reviewed or passing an automated consistency check does not mean that its technical implementation has been tested.
- **I document uncertainty honestly.** Open questions, assumptions, implementation blockers and decisions that still require validation remain visible.

This log describes my actual involvement in the project. It does not claim that Nightshift has been implemented or tested in a production environment.

## 2. Project progress

The work has progressed through the following stages:

| Phase | Description | Status |
|---|---|---|
| Phase 0 | Environment setup and AD-3 baseline | Closed |
| Phase 1 | Product requirements and PRD closure | Closed |
| Phase 2 | Technology decisions | Closed |
| Phase 3 | Complete architecture | Closed |
| Phase 4 | Failure catalogue | Closed |
| Phase 5 | Privacy and security review | Closed |
| Phase 5.1 | D14 review and bounded correction round | CLOSED — CONDITIONAL PASS |
| Phase 6 | Cost model | Closed |
| Phase 6 closure | Wording corrections and final audit | CLOSED, CONDITIONAL PASS on documentation |
| Phase 7 | Final consistency and delivery | In progress. Final read-only audit and its corrections done on 28 November 2026. Delivery pending |

---

## 3. Environment setup

I prepared the development VM to work with Claude Code and BMAD.

I used Claude Code to obtain environment inspection commands and then ran them myself.

I verified the following:

- Python 3.12.16
- Node.js 22.22.1
- Claude Code 2.1.319
- 4 GB of swap memory
- Approximately 82 GB of available disk space

I also discovered that the existing virtual environment had been created with Python 3.13. I rebuilt it with Python 3.12 to avoid potential compatibility issues with libraries that did not yet provide ready-made packages for newer Python versions.

**Result:** The environment was ready for the project, and the initial BMAD setup was completed.

## 4. Product brief

I used the BMAD product brief workflow to establish the product direction and translate the Orvex internship brief into a structured product document.

I provided the project context and answered questions concerning:

- Target customers and operational context.
- Production environments.
- Success criteria and measurable objectives.
- Local GPU and hosted-model assumptions.

I also directed the work to cover all eight capabilities specified by Orvex:

1. Watch the whole stack.
2. See trouble coming.
3. Fix what is safe.
4. Ask before anything risky.
5. Explain itself plainly.
6. Protect customer data.
7. Learn across the fleet.
8. Cost what it is worth.

I reviewed the generated brief against these capabilities, the permission categories and the assumptions attached to numerical targets.

I also checked three important research claims against their original documentation:

- K8sGPT automatic remediation is described as experimental.
- EKS node auto-repair stops initiating new repairs when more than 20% of nodes in a node group are unhealthy.
- Datadog remediation includes guardrails.

All three claims were confirmed.

**Decisions I made:**

- I accepted four proposed additions to improve the product brief.
- I introduced an operator workload success target because automation should not create more operational work than it removes.
- I made the EKS description more precise.
- I retained the GPU and hosted-model scenarios as assumptions rather than established infrastructure decisions.

**Remaining limitation:** Eleven of the fourteen research entries in the addendum remain unchecked. I have not established that no public tool provides fleet learning.

## 5. PRD development and revisions

### 5.1 Initial PRD and revision 2

I used the BMAD PRD workflow to transform the product brief into a more detailed and testable requirements document.
I requested structured requirements, acceptance criteria, traceability and explicit treatment of unresolved questions.

The resulting PRD revision 2 contained:

- 104 requirements: 82 functional requirements and 22 non-functional requirements.
- 33 planned proof-of-concept tests.
- 23 open questions.
- Allowlist candidates A-1 to A-6.
- Trust-boundary definitions.
- A documented implementation cut order.

I also requested reconciliation of review findings and updates to the coverage and open-question documents.
I used focused reviews to identify inconsistencies and improve the document.

### 5.2 PRD cleanup

I requested a targeted cleanup rather than another complete rewrite.

The work included:

- Correcting the FR-72 sample size to 299.
- Replacing named owners with organizational roles.
- Removing references to an external planning document.
- Adding an open-findings section.
- Correcting inconsistencies discovered during the previous reviews.

The consistency checks reported zero errors after the cleanup.

However, I distinguish these results from manual verification. The review of the four fixes made after round 4 was performed in the same working session, so it was not an independent verification.

The cleanup also identified CL-1 to CL-10. CL-1 to CL-9 were addressed in the document, while CL-10 remained open under OQ-9.

### 5.3 IR1: Cross-boundary approval authority

I worked on the architecture decision concerning approval authority across the customer and Orvex boundary.
I used the BMAD architecture and review workflows to structure the decision and examine its security implications.

The resulting documents included:

- `ADR-IR1-cross-boundary-authority.md`
- `ARCHITECTURE-SPINE.md`
- `PRD-CHANGESET-IR1.md`
- Supporting decision and review records.

The architecture introduced AD-1 to AD-9 and addressed customer authority, Orvex authority, cross-boundary operations, grants, approval paths and revocation.
I made the following design decisions:

1. Every policy grant starts in co-approval-required mode.
2. If a grant is missing, live Orvex co-approval remains possible.
3. Orvex approver public keys are pinned in the signed release.
4. Customer approval is mandatory whenever customer production is affected.
5. Quornex-managed databases and queues are considered customer-owned.
6. A narrow admission webhook protects the executor identity.
7. Every cluster is single-tenant.
8. Cross-boundary authorization must satisfy the correct approval path rather than allowing a customer approval to authorize unrelated Orvex operations.

I also introduced a fast revocation mechanism based on a 2-of-3-signed, remove-only entry in the revocation list.
During the review, I refined the admission webhook design to cover the necessary resources and subresources for the executor identity, with Kubernetes 1.30 as the minimum version.

I retained three implementation blockers:

- **IB-1:** Defining the WebAuthn/passkey signature verification and approval-message mapping.
- **IB-2:** Establishing how an API write is linked to the exact credential used at the authorization gate.
- **IB-3:** Defining the evidence threshold required to promote a grant to consent-sufficient mode.

These decisions have not been validated by Orvex.

### 5.4 AD-3 policy version and PRD revision 4

I worked on the policy-version handling associated with AD-3.

I requested a focused examination of the existing rule because it needed to address policy updates, grant changes, revocation, expiry and rollback consistently.

I approved the following direction:

- A grant is identified by its ID and SHA-256 hash.
- The effective mode must match exactly.
- The policy version is audit metadata rather than part of the grant identity.
- Any grant change, revocation or expiry cancels the entire request.
- Each component independently checks the relevant grant.
- A rollback is republished under a higher policy version.
- An expired grant is treated as no grant.

I accepted this as the AD-3 baseline and closed Phase 0.

The changes were applied to the IR1 decision record, architecture spine, PRD revision 4, the change-set addendum and the associated decision logs.

### 5.5 PRD revision 5

I provided ten additional design decisions for PRD revision 5.

The main decisions concerned:

- Counting the first ten completed verifications for the misfire check and halting at the third failure.
- Maintaining detection when a rule is held while requiring approval for its actions.
- Sending detection-only incidents to the customer audit trail immediately.
- Returning every cluster to previous content under a higher version after a failed release.
- Requiring an evidence threshold, human authorization and 2-of-3 signatures for grant promotion.
- Qualifying kill-switch wording for cluster administrators.
- Keeping Kubernetes 1.30 as an assumption with an architecture fallback.
- Retaining CL-10 under OQ-9.
- Keeping OQ-23 open.
- Distinguishing the customer setting "detect only" from the rule type "detection only".

I also requested that unresolved findings R5-1 to R5-7 be documented without inventing missing thresholds, timeouts or version values.

### 5.6 Phase 1 closure and PRD revision 6

I treated Phase 1 as a dedicated closure exercise rather than an opportunity to restart the PRD.

The review identified several issues involving misfire calculations, rule holds, grant promotion, detection-only incidents and consistency between requirements.

I used those findings to make seven additional decisions:

1. A rule held because it fires on more than 10% of canary clusters does not automatically override the halt conditions.
2. Grant promotion follows staged rollout and requires the IB-3 threshold, human authorization and 2-of-3 signatures.
3. Release testing runs once per stage when both cohorts reach 200 actions. OQ-9 remains open.
4. Actions attributed to a rule held at seven days require approval, and SM-4 accounts for the associated workload.
5. FR-72 retains 299 samples per category with the GUESS label. The 95% confidence level is per category.
6. OQ-4 and OQ-10 receive a third class for hosted mode only.
7. Warnings acted on by L1 remain outside precision calculations and are counted per rule.

I directed additional alignment fixes across FR-43, FR-40, FR-53, FR-68, FR-56, FR-66, section 3, section 9 and the open-question documentation.

I also requested follow-up wording corrections.

The consistency checks reported zero errors, with:

- 104 requirements.
- 104 traceability rows.
- 39 planned test scenarios.
- 23 open questions.

**Phase 1 is now closed.**

This means I have completed the planned PRD phase and moved forward with the remaining design deliverables. It does not mean that every stakeholder question has been answered or that the PRD has received unconditional production approval.

The PRD retains its documented conditional status and unresolved decisions.

---

## 6. Phase 2: Technology decisions

**Status: Closed**

Phase 2 focuses on selecting the technologies that will support the Nightshift architecture.

The objective is to identify appropriate technologies for collecting telemetry, storing operational evidence, detecting failures, managing policies, executing safe remediation and supporting local or hosted model inference.

I started this phase by creating:

`docs/architecture/technology-decisions.md`

I used the existing product brief, PRD, IR1 decision record, architecture spine and open questions as the starting point.

I structured the technology investigation around the following areas:

- Programming language and component implementation.
- Hardware and system monitoring.
- Kubernetes observability.
- Metrics, logs and telemetry collection.
- Detection engines and statistical methods.
- Local and hosted model inference.
- Policy evaluation and enforcement.
- Remediation execution.
- Software supply-chain security.
- Audit storage and communication.

The initial technology document contains proposed selections, supporting rationale and open decisions.

I made 16 design decisions, D1 to D16. They are recorded in `docs/architecture/technology-decisions.md`. Phase 7 note, 26 November 2026: technology-decisions.md records these decisions as TD-01 to TD-25 and OD-01 to OD-30. The file has no IDs named D1 to D16, so the D1 to D16 numbering was a working label of that round.

The updates included:

- Recording the selected decisions as `[ACCEPTED: ARCH]`. The later decision rounds use `[ACCEPTED: FC]` for the failure catalogue, `[ACCEPTED: PRIV]` for the privacy review and `[ACCEPTED: TM]` for the threat model.
- Updating the corresponding technology decision records and architecture sections.
- Clarifying the security boundaries, signing and revocation mechanisms, Kubernetes permissions, and deployment approach.
- Closing the relevant open decisions while keeping unresolved questions and implementation blockers documented.

I did not treat every recommendation as automatically validated. No question is sent to Orvex. The assumptions behind these decisions stay unvalidated by design.

### PRD revision 7

PRD revision 7 records eight design clarifications, DC-1 to DC-8.

The changes included:

- Updating `docs/product/PRD.md` to revision 7.
- Recording DC-1 to DC-8 in PRD sections 0, 12 and 15.
- Adding UA-8 to UA-11 to `research/open-questions.md` as unvalidated assumptions.
- Updating `docs/COVERAGE.md` for revision 7 and the supported EKS node types.

The original requirement text, IDs, priorities and acceptance criteria were preserved.

### Checks run by Claude Code

Claude Code ran the consistency script. It reported zero errors, with:

- 104 requirements and 104 corresponding traceability rows.
- 85 Must, 18 Should and 1 Could requirements.
- 39 defined PT scenarios, cited by 54 requirements.
- 23 matching open-question rows in the PRD and `research/open-questions.md`.
- Seven DQ entries in both files and three implementation blockers.
- 38 Markdown tables with consistent cell counts.

Claude Code also ran `git diff --check` on the edited files. It reported no error.

I have not repeated these checks myself. They show documentation consistency only. They do not show technical correctness or production readiness.

### Human acceptance checklist

I still need to complete these steps:

- [ ] Read `docs/architecture/technology-decisions.md`.
- [ ] Read the PRD revision 7 changes: section 0, section 12 and DC-1 to DC-8 in section 15.
- [ ] Read this log.

### Remaining limitations

The following points remain open:

- IB-1, IB-2 and IB-3 are still implementation blockers.
- The fencing design has not been proven against NFR-22.
- Some Kubernetes permissions and installer privileges still require clarification.
- Several technology decisions need further specification.
- Hardware and platform compatibility assumptions remain untested.
- Some design assumptions have not been validated by Orvex.

**Result:** The 16 technology decisions were recorded and PRD revision 7 was produced. The documentation consistency check reported zero errors. Phase 2 is closed. Open decisions stay documented.


---

## 7. Phase 3: Complete architecture

**Status: Closed**

Phase 3 turns the IR1 decisions and the technology decisions into a complete architecture for OMK and EKS.

I ran the `bmad-architecture` skill in the Coaching path. I answered its questions myself. I started from the nine design defaults. Later I answered the questions on:

- the issuer record store.
- the kill switch resource.
- the controller to executor request.
- the fencing values.
- which writes the epoch covers.
- the latency budget.
- snapshot delivery.
- DQ-3 and DQ-4.
- the rollout orchestrator.
- gate availability.

The spine is `ARCHITECTURE-SPINE.md` in the IR1 architecture folder under `_bmad-output/planning-artifacts/architecture/`. Its decision history is in `.memlog.md` in the same folder.

### Reconcile and adversarial review

The reconcile step used five read-only subagents, one for each input. The adversarial reviewer found 0 critical, 11 high, 13 medium and 6 low findings. Its report is `reviews/review-adversarial-system.md` in the spine folder.

I approved the label and source fixes. I decided the open design gaps myself. I left F5, F12 and F17 open on purpose.

### Corrections to my own statements

I corrected two of my earlier statements:

- **F20, controller failover.** I had said that failover plus the fixed part stays under 4 minutes. I removed that claim. Failover is 60 s plus the time to replace the controller pod. That time is unmeasured, and v1 has no standby.
- **F24, audit service outage.** I had said that detection records continue during an audit service outage. That was wrong. An outage stops every write to the audit service. Detection continues in memory. Incident and warning records buffer in the controller.

### Conflicts I resolved

I resolved five remaining conflicts myself:

- **Restart handling.** After an executor restart, the action never continues. It stops in its declared safe state and is escalated. The controller re-proposes it as a new request with new approvals.
- **Fleet rule revocation.** A fleet rule cannot revoke a grant. Only the 2-of-3-signed revocation list revokes a grant. A fleet rule may only tighten one.
- **The action halted record.** The executor writes it. The issuer and the actuator read it.
- **The action closed record.** The issuer and the actuator read it. The gate does not.
- **The epoch on other records.** The executor, issuer, gate and actuator copy the epoch from the request they serve. Records with no request carry none.

### Rendered documents

Claude Code rendered four documents and five diagrams from the spine:

- `docs/architecture/architecture.md`
- `docs/architecture/deployment-models.md`
- `docs/architecture/intelligence.md`
- `docs/architecture/safety-and-fleet-learning.md`
- `docs/architecture/diagrams/system-context.mmd`, `component-architecture.mmd`, `deployment-omk.mmd`, `deployment-eks.mmd` and `remediation-flow.mmd`

### Checks run by Claude Code

- The five diagrams are Mermaid source files. They are not rendered yet. I will render them to SVG and PNG on my own machine at the final delivery step. Claude Code re-read each file by hand for syntax. Mermaid syntax is not validated by a renderer.
- Claude Code ran `git diff --check`. It reported no error.

I have not repeated these checks myself. They show documentation consistency only. They do not show technical correctness.

### Human acceptance checklist

I still need to complete these steps:

- [ ] Read the Summary in `docs/architecture/architecture.md`.
- [ ] Read the four architecture documents.
- [ ] Open the five diagrams.
- [ ] Render the five diagrams and check the images at delivery.

### Remaining limitations

- IB-1, IB-2 and IB-3 are still implementation blockers. Nothing in Phase 3 solves them.
- F5, F12 and F17 stay open on purpose.
- UA-8 to UA-11 stay open as unvalidated assumptions. Orvex has not validated them.
- Section 15 of `architecture.md` lists the items owned elsewhere: IB-1, A8, OD-12, OD-13, OD-30, OQ-23 and two residual risks for the threat model, IB-3 and the per-entry safe states and write signatures for the failure catalogue, OQ-17 and the v1-blocking OQs for `research/open-questions.md`, OD-01 for `technology-decisions.md`, OD-04 for the privacy review, central hosting for the cost model, and the hosted model vendor for the Product Owner.
- Nothing is built or tested.

**Result:** The architecture spine and its four documents and five diagrams exist. Phase 3 is closed. The diagrams are not rendered yet and are not validated by a Mermaid renderer.

## 8. Phase 4: Failure catalogue

**Status: Closed**

Phase 4 produces the catalogue of 20 failures in `docs/reliability/failure-catalogue.md`. Each failure has detection, prediction, diagnosis, remediation class, verification, rollback, safe state, write signature, escalation and risk.

### Method

I ran the `bmad-architecture` skill in the Coaching path. I treated the IR1 spine as read only. I answered every design question myself. Claude did not proceed on its own leans.

### My decisions

- I replaced my first 6/8/6 split of the classes. It did not fit the sources. Prediction (Yes, Partial, No) and remediation (Auto, Appr, Report, Forbidden) are independent, and the counts are calculated, not forced.
- I decided the OQ-11 rule for risky actions, as a proposal for the Product Owner.
- I decided that crash loops, DNS and inodes are report only.
- I decided that A-4 on a customer volume is forbidden, and that A-4 on temporary files and A-6 need approval. These tighten PRD FR-60 and are recorded as proposals.
- I kept the IB-3 values open, and the host command strings open.
- I decided that no repair competes with EKS node auto-repair.
- Claude Code's consistency review found that the OMK counts assumed Kubernetes 1.30 or later. I then added a sixth scenario for OMK below 1.30.
- After a senior review I decided nine changes, D1 to D9:
  - A-6 runs only on Ready nodes with a reachable kubelet. F-07 becomes report only.
  - I replaced F-18 with a platform database or queue failure.
  - F-19 prediction became No, because a lease lapse is a known countdown.
  - I withdrew A-2 and A-3 from v1.
  - A-1 touches only closed, rotated logs. A-4 touches one declared temporary directory.
  - I corrected TN-1 and TN-2, and added TN-5.
  - I removed labels from cells that record no decision.
  - I cut the open items to FC-1 to FC-7.
  - I removed the Proposal column.

### Corrections I made to Claude

Claude said IB-1 and IB-2 block every action. I corrected it. IB-1 blocks only approval-required actions. IB-2 concerns only Kubernetes API writes. Later I asked Claude to say IB-2 blocks A-2. The spine, AD-20, says it does not. Claude stopped and reported the conflict, and I followed the spine.

### Review

A senior review found that A-6 on a NotReady node is unsound, because Kubernetes already taints and evicts there and evictions need a reachable kubelet. It also found that A-2 and A-3 created open items without being used. I accepted these recommendations. They are not overrules, because I accepted what was proposed.

### Checks run by Claude Code

Claude Code recomputed the four scenario counts from the 20 entries and reported a match: 1/5/14, 1/1/18, 0/1/19 and 1/0/19. It also checked the IDs, the labels and whitespace. These checks show consistency. They do not show technical correctness.

### Checks I ran myself

- I counted the failure IDs. The output was 20.
- I listed FC-1 to FC-7 and TN-1 to TN-5.
- I read sections 5, 6, 7 and 11, and F-01, F-12, F-13 and F-14.
- I recomputed the scenario counts.

### Human acceptance

I reviewed and accepted the failure catalogue.

### Remaining limitations

- FC-1 to FC-7 are open: host command strings, the A-6 evidence rule, name patterns, the IB-3 values, the DNS source, CoreDNS ownership on EKS and online volume expansion.
- TN-1 to TN-5 are PRD tensions carried to Phase 7.
- IB-1, IB-2 and IB-3 are not solved.
- Host actions on Amazon Linux are untested. That OMK meets Kubernetes 1.30 is an assumption.
- No action is operationally authorized. Nothing is built or tested.
- The OQ-11 rule is not confirmed by the Product Owner.

**Result:** The catalogue has 20 failures with full treatment. Phase 4 is closed as a documentation and design deliverable.

---

## 9. Phase 5: Privacy and security review

**Status: Closed**

### Objective

Phase 5 answers the privacy and security questions in the Orvex brief with two separate documents:

- `docs/security/privacy-review.md` covers customer data, minimisation, redaction, hosted inference, retention and the evidence a customer can check.
- `docs/security/threat-model.md` covers privileged agent access, untrusted inputs, authorisation, compromised components, the RBAC matrix and the security tests.

### Method

I started with a read-only inventory. Claude Code listed the existing privacy and security decisions and gaps across the PRD, the architecture, the IR1 spine, the technology decisions, the failure catalogue and the open questions.

I then gave Claude Code thirteen drafting decisions. For example, IB-1 got a proposed candidate and stayed open, the RBAC matrix went in the threat model, and A-5 and A-6 stayed blocked until IB-1 and IB-2 are solved. Claude Code drafted the privacy review first and stopped for my review. It drafted the threat model only after I asked for it.

I asked Claude Code to explain each section of the privacy review in plain language and to separate what was accepted from what was only proposed. That review found real errors, for example a hosted L2 request that the PRD does not support and a deletion rule that contradicted itself. I made decisions after each round and asked for focused correction passes.

Claude Code then reviewed both documents as a reviewer. It gave a CONDITIONAL PASS with findings RV-1 to RV-17. It wrote both documents and the review in the same working session, so this was not an independent review. Its correction report is kept as a historical process record in `_bmad-output/planning-artifacts/phase-5-correction-report.md`. It still shows TM-4 as undecided, because it predates my decisions T2 to T7.

Recommendations written by Claude Code stay labelled `[PROPOSED]` until I accept them. A decision I adopted is labelled `[ACCEPTED: PRIV]` or `[ACCEPTED: TM]`.

### Privacy decisions D1 to D12

D1 to D12 began as recommendations in an AI review of the privacy review. I reviewed them and adopted them. Accepting them means I agreed with the recommendations. They are not overrules of Claude.

1. **D1, retention.** NFR-18's 13 months is a minimum. The new store periods stay `[GUESS]` values. Anchors are kept for at least the life of the customer contract. Customer names in approval records at Orvex central are removed after 30 days `[GUESS]`, and only the snapshot hash and IDs remain.
2. **D2, deletion.** Payload bytes live outside the hash chain with their own timer. The chained records expire only as whole anchored segments at the long period. The conflict with AD-12 starts at 30 days and is carried to Phase 7.
3. **D3, L3 only.** Every hosted request is an L3 request. There is no hosted L2.
4. **D4, count for the Orvex approver.** On a cross-boundary action the Orvex approver sees the affected customer pods as a count, not by name. The tension with ADR-IR1 A8 is recorded.
5. **D5, no names in notifications.** Notifications and Orvex information messages carry no customer names. The approval client shows the full request.
6. **D6, options A.** A kill-switch flip during an audit outage takes effect at once, and its record is buffered and written on recovery. Orvex staff reach a customer's trail by request and export.
7. **D7, managed database and queue logs.** These logs are customer data and stay out of hosted requests until a later decision.
8. **D8, a record for every gateway flow.** Small flows keep their exact bytes. Larger flows keep the destination, size and hash.
9. **D9, default deletion points.** Each store with a stated period gets a default deletion point equal to that period, as a `[GUESS]`. Orvex or the customer can replace it.
10. **D10, hosted log allowlist.** Only services that the tested release declares free of customer content may feed a hosted request. Other incidents get L1 diagnosis only in hosted mode. Phase 7 note, 26 November 2026: under my Phase 7 ruling, no hosted request is built for those incidents. Whether local L2 serves them stays CM-Q9, open.
11. **D11, safety flows.** During an audit outage the gateway sends only the audit-outage escalation, the kill-switch notification to Orvex and watchdog traffic, each with a buffered record.
12. **D12, segment expiry.** A segment expires only after both of its anchors are confirmed. The expiry record is written first, and the expiry job removes nothing else.

### Privacy decision D13

Claude Code drafted the hosted request design in §6 of the privacy review on my instruction, as a proposal. FR-33 makes the field lists my approval. I read §6 myself and accepted it. This is my explicit acceptance, not an overrule.

D13 accepts the common header, request types HR-1 and HR-2 with their field lists, the summary exclusion, the output schema and the order of processing in the gateway. PR-8 is now accepted.

D13 does not enable hosted mode. Hosted mode stays disabled. It still needs FR-72's redaction gate passed per category and the customer's opt-in, and OQ-4 and OQ-10 still block it. The redactor's recall is unmeasured. The items in §6 that have their own open item keep their status: the excerpt line cap, the vendor and vendor path, node incidents as HR-2 and the allowlist verification. The extension of AD-25's output schema is carried to Phase 7.

### Privacy decision D14

The AI reviewer at closure found that the gateway checked hosted request fields by name only (P-1). I asked Claude Code to investigate it. It confirmed the finding against the documents and proposed a validation step. I accepted D14 with my own amendments.

- Every hosted request field is validated against signed schemas and value lists from the release. This covers numeric ranges, ID and alias formats, nested keys, array bounds and the schema version.
- Any invalid value or unknown field rejects the whole request. Nothing is cleaned and resent. The record keeps the field path and the rule, never the value or its hash.
- Every customer-controlled identifier is aliased: PVC names, workload names, mount paths, label keys and values, and anything L1 cannot classify. HR-2 can therefore serve A-5 without exposing names.
- The whole outbound vendor request is inside the privacy boundary. The model, instructions, headers and client library settings are fixed by the release.
- The excerpt stays the only free text, and the only field the redactor works on.

D14 adds to D13 and does not rewrite it. Its schemas, value lists and tests do not exist yet (PR-40). Passing them is now a condition for enabling hosted mode, which stays disabled.

In my review of D14 I asked how the envelope check covers the request after the client library has processed it. The D14 text placed the check before sending, but not after the library. I required:
- the check at the transmission boundary, with the choice of client recorded as PR-41
- alias mapping and returned-token rules
- excerpt sanitisation that falls back to L1 when it cannot be established

I also amended FR-32 in the PRD to match D14. The new tests are PV-14, rewritten, and PV-16 and PV-17. These are design requirements. None is built or tested.

### Phase 5.1 correction round

**Status: CLOSED — CONDITIONAL PASS**

I asked Claude Code to run the BMAD adversarial review on the Phase 5.1 changes. It reported 23 findings, F1 to F23. Claude Code edits these documents, so it is an AI review that was not independent of the author, not a human review.

I authorised one bounded correction round. I did not ask for every finding to be resolved.

My decisions in this round, recorded as *D14, Phase 5.1 amendment* in the privacy review:
- **Excerpt (F1).** An excerpt that cannot be sanitised rejects the whole request, HR-2 included. The excerpt is never dropped so that the rest can be sent.
- **Record before send (F6).** A vendor request is sent only after its record is durably written and acknowledged. Anything else means rejection and L1 fallback.
- **Transmission boundary (F7, F8).** I selected option A: a minimal HTTP client built from the signed release template. The vendor SDK and the relay are excluded from the initial hosted design. The relay is out of scope until it has its own validated and audited transmission boundary. This follows Claude Code's earlier recommendation, so it is not an overrule.
- **Retries and egress (F9, F10).** There is no automatic retry. A failed or uncertain send is not resent. A future retry would be a new request. Enforced egress is a condition for enabling hosted mode.
- **Final validation (F11).** The request is validated again after every change to the body, before the record and the send. The token cap rejects and never truncates.
- **Response schema (F12) and binding (F13).** Every HR-2 output field and per-action parameter has a strict schema. A response is bound to the gateway's own transaction, never to an ID in its content.
- **Aliasing (F14).** Aliasing depends on where a value comes from, not on what it looks like.

Claude Code also applied the smaller consistency fixes: F2 to F5, F15 to F17, F20 to F23. F18 and F19 are recorded as limitations RP-18 and as PR-40 work. They are not solved.

None of this is built or tested. PR-40 and PR-41 stay open until their specifications and tests exist. Hosted mode stays disabled.

**What the closure means.** Phase 5.1 is closed for administrative purposes only, as a CONDITIONAL PASS on the documentation. It does not enable hosted inference. It does not close IB-1, IB-2 or IB-3, PR-10 and the durable buffer, PR-40, PR-41 or any open vendor, allowlist, excerpt-cap, redactor-recall or audit-evidence condition. The earlier review items P-4 to P-7, T-1 to T-4 and C-3 are not resolved by this round.

### Threat model decisions T1 to T7

1. **T1.** A candidate design for IB-1 is written and labelled `[PROPOSED]`. IB-2 and IB-3 stay open, and the document explains why. I gave this direction in my drafting instructions.
2. **T2.** The admission gate verifies approver assertions, as FR-52 and the PRD trust-boundaries table already say. Claude Code's review found that the architecture gave the gate no such check and set out two alternatives. I chose the one that keeps FR-52 unchanged. Recording the check in the architecture is TM-38, carried to Phase 7.
3. **T3.** The IB-1 candidate is the design direction. Its details stay `[PROPOSED]` and untested, and IB-1 stays open.
4. **T4.** A-5 and A-6 stay blocked until IB-1 and IB-2 are both solved. I gave this in my drafting instructions and recorded it as T4 in the correction round. It widens IB-2's effect beyond the failure catalogue, and that tension is carried to Phase 7.
5. **T5.** The WebAuthn assertion comes on top of single sign-on with multi-factor authentication. It does not replace it.
6. **T6.** The INS and SEC tests and the RBAC matrix belong in the threat model. This resolves PRD §15 R5-7. The PRD wording is updated in Phase 7.
7. **T7.** Kill-switch flip records need a durable buffer during an audit outage, so that a restart does not lose them. The design of the buffer is open (PR-10). Until it exists, FR-26 is not fully met during an audit outage.

These are design decisions. None is implemented or tested, and none solves IB-1, IB-2 or IB-3.

### Checks run by Claude Code

During Phase 5 Claude Code ran grep checks on both documents:

- punctuation and banned words
- requirement IDs against each document's requirements table
- `[DERIVED]` sources
- label counts
- owners of the open items
- trailing whitespace

No consistency script exists for these documents. The checks at closure are listed in the closure report. They show documentation consistency only. They do not show technical correctness. Phase 7 note, 26 November 2026: no file is named closure report. The record of that round is _bmad-output/planning-artifacts/phase-5-correction-report.md.

### Human acceptance

I reviewed and accepted both documents as design drafts. I read and accepted §6 of the privacy review (D13).

### Remaining limitations

- IB-1, IB-2 and IB-3 are not solved. The IB-1 candidate is untested.
- TM-38: the architecture does not yet record the gate's assertion check. Whether a fail-closed webhook that verifies WebAuthn data stays available enough is unmeasured.
- The durable buffer for kill-switch flip records is not designed (PR-10).
- The D14 schemas, value lists and tests are not written (PR-40).
- Hosted mode stays disabled. Redactor recall (OQ-4) and the audit evidence customers need for hosted requests (OQ-10) are open.
- The deletion design conflicts with AD-12 and PT-19 and needs an amendment in Phase 7.
- The open items PR-1 to PR-41 and TM-1 to TM-38 that are still open stay listed in the two documents.
- Nothing is built, tested or penetration tested. Orvex has not validated any decision.

**Result:** The privacy review and the threat model exist and are accepted as design documents. Phase 5 is closed as a documentation and design deliverable. It does not mean that Nightshift is implemented, independently tested or approved for production.

---
## 10. Phase 6: Cost model

**Status: Closed. Draft 6 was reviewed by me, and Phase 6 closed as a CONDITIONAL PASS on documentation on 26 November 2026 (see the Addendum).**

### Objective

I asked Claude Code to build a monthly cost model for 100 and 10,000 clusters, comparing local GPU inference with hosted L3 inference. The model also addresses FR-47, FR-74, FR-75 and FR-76.

### What Claude produced

The work resulted in:
- Drafts 1 and 2 of the cost model.
- An AI audit reporting 27 findings.
- Drafts 3 and 4 incorporating corrections.
- Draft 5 fixing numerical display errors and a broken sentence.
- Draft 6, the final reviewed version.
- A validation script, `research/cost-validation/validate.py`.

The supporting research is in `_bmad-output/planning-artifacts/cost-research.md`.

### Decisions I made

I confirmed the main modelling rules, including:
- **CM-D1:** L1 remains in the cluster, L2 uses the local GPU, and eligible L3 requests use hosted inference. Hosted mode therefore still includes GPU costs.
- **CM-D2:** Telemetry retention at central is 90 days, and operator time scales with incident volume.
- I kept assumptions, guesses and confirmed facts clearly distinguished.
- I kept the validator in the repository as an arithmetic and consistency aid, not as proof that prices are correct.
- I left unresolved decisions open rather than inventing prices, measurements or operational details.

I also reviewed the architecture wording to keep CM-D1 consistent across the relevant documents and diagrams.

### What I checked

I reviewed the cost model and its assumptions, checked the calculation sections, and independently recomputed the eight FR-46 scenario cells by hand.

I also ran the validator. Draft 6 reports **514 checks passed and 0 failures**. After the Phase 6 closure round on 26 November 2026, which added checks to the validator, it reports **527 checks passed and 0 failures**.

### What Claude got wrong

During the iterations, I identified and sent back several errors:
- Draft 1 contained incorrect small-tier inference arithmetic.
- Draft 2 used an unsupported 12-month telemetry retention period and an unsupported audit-store estimate.
- Draft 4 contained two displayed numerical errors, corrected in Draft 5.
- A broken sentence also needed correction.

I also rejected the initial hosted-mode interpretation because it removed the local GPU, contrary to my CM-D1 decision.

### Results and limitations

The model estimates the following monthly totals at its base inputs:

| Mode | 100 clusters | 10,000 clusters |
|---|---:|---:|
| Local GPU | $55,059.80 | $5,318,967.23 |
| Hosted (local L2, hosted L3) | $55,063.58 | $5,319,345.23 |

These are estimates, not measured operating costs. Some prices and assumptions remain unconfirmed, and several components are still unpriced.

The audits and corrections were AI work performed within the same project; they were not independent human audits. The validator checks the document against its own inputs and formulas. It does not independently verify prices against the research file or external providers. Orvex has not validated the model.

**Result:** Draft 6 is reviewed, the eight scenario cells were recomputed by hand, and the validator reports 514 passing checks (527 after the closure round of 26 November 2026). Phase 6 is complete as a modelling and documentation exercise, not as proof of actual operating costs.

---
## 11. Decisions where I overruled Claude

The following examples document situations where I deliberately chose a different direction from a proposed Claude solution. These decisions demonstrate how I maintained control over the design.

### A. Grant starting mode

Counted as an official overrule: yes.

The initial proposal allowed consent-sufficient grants to be issued from the beginning.

I rejected that approach.

My decision was to make every grant start in co-approval-required mode. Promotion requires the IB-3 evidence threshold, human authorization and 2-of-3 signatures.

**Reason:** Approval authority should not be granted automatically before sufficient operational evidence exists.

**Impact:** The system initially behaves as if no consent-sufficient grant exists. Grant promotion remains blocked until the required conditions are defined and satisfied.

### B. Timing of the fleet rule misfire check

Counted as an official overrule: no. It stays in this log as an important design decision.

The proposed correction evaluated the first ten actions once the canary stage had finished.

I changed this approach.

My decision was to halt as soon as the third failure appears among the first ten finished verifications. Promotion still waits until the canary stage is complete.

**Reason:** Waiting until the end of the canary could allow additional failures to occur after the system already has sufficient evidence that the rollout is unsafe.

**Impact:** The halt condition becomes immediate while the promotion condition remains tied to completion of the canary stage.

### C. Grant promotion and staged rollout

Counted as an official overrule: no. It stays in this log as an important design decision.

The initial PRD wording treated grant promotion differently from ordinary policy changes because it did not directly cause a remediation misfire.

I rejected this distinction.

My decision was to make grant promotion follow staged rollout like other policy changes, with the additional requirements of the IB-3 threshold, human authorization and 2-of-3 signatures.

**Reason:** Changing who has authority to approve an operation is itself a security-sensitive change, even when no operational failure occurs.

**Impact:** Grant promotion cannot bypass the normal rollout safety mechanisms.

### D. SMART in v1

Counted as an official overrule: yes.

Claude recommended dropping SMART from Nightshift in v1 and sourcing it outside Nightshift. Its reason was that the upstream README runs the exporter privileged.

I decided to keep SMART in v1. It runs in its own minimal pod with no token and no egress except the Prometheus scrape. It gets only the device access it needs. It never runs with `privileged: true`. If it cannot run that way on some hardware, SMART is switched off on that hardware.

**Reason:** FR-2 is a Must, and hardware explanation is one of the two bets. Dropping a Must needs a PRD change that I do not want.

**Impact:** The raw device access risk remains. It goes to the threat model as an accepted exception.

### E. Releasing a held fleet rule

Counted as an official overrule: yes.

Claude recommended one authorised person's signature plus a decision record.

I decided to require that signature plus 2-of-3 signatures. This is the same threshold as signing a remediation rule.

**Reason:** Releasing a hold lets a failing rule spread again. It must be at least as hard as approving the rule.

**Impact:** Operators do slightly more work on rare events.

### F. Kill-switch flip records during an audit outage

Counted as an official overrule: yes.

When Claude Code drafted the privacy review, it recommended option A for a kill-switch flip during an audit outage. The flip takes effect at once, and its record is buffered and written when the audit service returns. That recommendation set no durability requirement for the buffer. Claude Code's later review (RV-14) saw that the record is lost if the buffering component restarts first. Its fix was to document that FR-26 limitation. Its final decision list offered a durable buffer only as an alternative, without recommending it.

I kept option A and added a requirement: the buffer that holds a flip record must be durable (T7).

**Reason:** FR-26 says every flip of the customer kill switch is audited. An audit outage is exactly the moment when a customer is most likely to use the switch. A silent gap in the customer's trail at that moment was not acceptable to me as a documented limitation.

**Impact:** By design, a restart of the buffering component during an audit outage no longer loses the flip record. The switch still takes effect at once. The durable buffer is a new design item (PR-10). Until it is designed and tested, FR-26 is not fully met during an audit outage, and both security documents say so.

### G. Unknown fields in a hosted request

Counted as an official overrule: yes.

In its investigation of P-1, Claude Code recommended keeping FR-32's behaviour of dropping unknown fields. Its reason was that dropping removes their content, so it is privacy-safe. It proposed rejecting only invalid values inside allowed fields.

I decided to reject the whole request when it holds any unknown top-level or nested field (D14).

**Reason:** An unknown field means L1 or the controller produced something the schema does not expect. Dropping it in silence hides that defect, or an attack, and sends the rest as if nothing had happened.

**Impact:** The gateway fails closed on any structural surprise. The incident gets L1 diagnosis only, and the rejection is recorded without its value. No field outside the schema leaves in either design. FR-32's wording was aligned with D14 in Phase 5.1.

---

## 12. Other important design decisions

Not every decision was an overrule. Some were choices I made after considering the available alternatives.

These include:

- Restricting the C-1 cross-boundary authorization rule by approval path.
- Allowing live Orvex co-approval when a grant is missing.
- Pinning Orvex approver public keys in the signed release.
- Introducing a fast revocation mechanism.
- Requiring customer approval when customer production is affected.
- Treating every cluster as single-tenant.
- Setting Kubernetes 1.30 as the floor. OMK meeting it stays an assumption.
- Maintaining explicit open questions instead of inventing answers.
- Treating Q1 to Q7 as my own design decisions instead of questions for Orvex stakeholders. I recorded them as unvalidated assumptions UA-1 to UA-7. No question is sent to Orvex, so they stay unvalidated by design.
- Adding a time to live and stale epoch rejection to Claude's controller fencing epoch design (C12). This refines Claude's design. It is not an overrule.
- Keeping AD-8 and FR-53 unchanged in the F15 restart rule, instead of bending them. After an executor restart the action stops, and the controller re-proposes it as a new request.

I also accepted three interpretations during the AD-3 work after evaluating their consistency with the design. These are not counted as overrules.

I adopted the privacy decisions D1 to D12 from AI recommendations, and D13 is my acceptance of a Claude draft. These are not counted as overrules. Of the threat model decisions, only T7 is counted, as F above. D14 follows Claude Code's recommendation except for unknown fields, which is counted as G.

Official overrule count: five. Seven decisions are documented.

---

## 13. Current limitations and unresolved questions

The following points remain open.

### Product and requirements

- The PRD retains a CONDITIONAL PASS status.
- Eleven open questions block unconditional v1 sign-off: OQ-1, OQ-2, OQ-11 to OQ-18 and OQ-23.
- OQ-4 and OQ-10 block hosted mode only.
- CL-10 remains open under OQ-9.
- Some findings from the PRD closure review still require explicit decisions or further clarification.

### Architecture and security

- IB-1: WebAuthn approval-message verification.
- IB-2: Credential-to-write binding at the admission gate.
- IB-3: Grant promotion evidence threshold.
- DQ-5 and DQ-7 remain open. AD-21 decides DQ-1, DQ-2 and DQ-6. AD-18 decides DQ-3. AD-19 decides DQ-4, and the per-entry safe states stay proposed. Until Phase 7 this line said that DQ-1 to DQ-7 remain open.
- R5-1 to R5-4 are addressed in `safety-and-fleet-learning.md` (AD-17, AD-18). R5-1 stays partly open, because how the rollout pipeline collects finished verification results is open. R5-6 and R5-8 stay open. R5-7 is resolved by decision T6 in the threat model, and PRD revision 8 cites T6. Until Phase 7 closure this line said that the PRD still called that mapping provisional.
- TM-38: FR-68 and AD-6 now list the gate's assertion check that T2 requires. ADR-IR1 §4.2 is a historical record and is not changed. Until Phase 7 closure this line said that the check was not yet in the architecture.
- The durable buffer for kill-switch flip records (T7, PR-10) is not designed.
- Hosted mode stays disabled. OQ-4 and OQ-10 block it.
- The Kubernetes floor of 1.30 is decided, which settles R5-5. That OMK meets 1.30 is an assumption.
- UA-1 to UA-11 have not been validated by Orvex.
- Some architecture decisions still require further review.

### Technology decisions

- OD-10, OD-11, OD-14, OD-18 and OD-23 to OD-29 are closed.
- OD-15, OD-19, OD-30 and the others stay open or updated.
- The technology selections are not all approved.
- OMK and EKS differences are covered in deployment-models.md. Open items stay listed there.

### Implementation and testing

Nightshift is currently a design and documentation project.

I have not claimed that the complete system has been implemented, deployed or tested.

The 39 planned PRD test scenarios are specifications, not executed tests.

No prototype is built in this package.

---

## 14. Next steps

 **Phase 7: Final consistency and delivery.** Synchronise the PRD, architecture, coverage document, README and AI usage log, then prepare the final repository and presentation. Render the five Mermaid diagrams to SVG and PNG and embed them in architecture.md. **Done at Phase 7 closure:** on 28 November 2026 I rendered all five diagrams to SVG and PNG on my local ASUS machine with Mermaid CLI 12.2.0, using Puppeteer with Chrome Headless Shell 158.0.8127.88, and copied the files to the VM. `architecture.md` §2 embeds the SVGs and links the PNGs. The latest audit verified all five PNGs at 2352 px wide and every SVG and PNG render newer than its Mermaid source. One minor visual issue remains: the right-most actuator note is clipped at the edge of `remediation-flow.png`.

**Phase 7 carry-forward list.** Each item is recorded in the document named. Items marked Resolved in Phase 7 are done. The rest stay open.

- **PRD wording.**
  - PRD §10 INS row and §15 R5-7 row still call the mapping provisional. They need to cite T6. **Resolved in Phase 7, Batch 2 (PRD revision 8).**
  - PV-1 to PV-17 (privacy review) and TS-1 to TS-22 (threat model) are proposed additions to PRD §10. **Resolved in Phase 7, Batch 2 (PRD revision 8).** PRD §10 references them and does not copy them.
  - The parts of D14 not yet in the PRD: aliasing, the vendor envelope and transmission boundary, the record acknowledged before the send, no automatic retry, and the response checks (privacy review §13.2). **Resolved in Phase 7, Batch 2 (PRD revision 8).**
  - FR-77 does not name a gateway rejection, a rejected model response or an audited L3 fallback. It needs an amendment (privacy review §13.2). **Resolved in Phase 7, Batch 2 (PRD revision 8).**
  - The trust-boundaries table says customer-production API writes are blocked by admission control. That does not hold for the AD-20 interim gate (threat model §11). **Resolved in Phase 7, Batch 2 (PRD revision 8).**
  - PR-30, PR-31, D7 and D10: points where the privacy review goes beyond the PRD text (privacy review §13.2). **Resolved in Phase 7, Batch 2 (PRD revision 8).**
- **Architecture amendments.**
  - TM-38: AD-6, FR-68 and ADR-IR1 §4.2 do not list the gate's assertion check that T2 requires. **Partly resolved in Phase 7.** FR-68 in Batch 2 and AD-6 in Batch 3. ADR-IR1 §4.2 is not changed. **Resolved in Phase 7, follow-on batch:** the AD-20 and AD-8 interim limit notes and the threat-model TM-38 row note.
  - PR-9: AD-12, possibly NFR-16, and the PT-19 wording need to allow internal expiry. **Partly resolved in Phase 7.** AD-12 in Batch 3. NFR-16 and the PT-19 wording are not changed. **Resolved in Phase 7, follow-on batch:** the NFR-16 and PT-19 sentences, and the PR-9 internal expiry notes in the privacy review.
  - The extension of AD-25's output schema by HR-1 and HR-2 (D13). **Resolved in Phase 7, Batch 3 (design documents).**
  - AD-3 wording on what an approver signs under WebAuthn. **Resolved in Phase 7, Batch 3 (design documents).** AD-3 stays neutral and points to IB-1.
- **Tensions that need my ruling.**
  - TM-29: T4 widens IB-2's effect beyond `failure-catalogue.md` §10. **Resolved in Phase 7, Batch 3 (design documents).**
  - TN-1 to TN-5 from the failure catalogue. **Resolved in Phase 7, Batch 2 (PRD revision 8),** except the A-6 part of TN-3. **Resolved in Phase 7, follow-on batch:** the A-6 part of TN-3, the FR-60 acceptance criterion and the PT-23 premise.
- **Stale references.**
  - `research/open-questions.md` still lists DQ-3 and DQ-6 as open for the threat model. AD-18 and AD-21 decide them. **Resolved in Phase 7, Batch 1 (stale references).**
  - `research/open-questions.md` refers to an "AI_LOG.md Entry 6" that does not exist. **Resolved in Phase 7, Batch 1 (stale references).**
  - `ARCHITECTURE-SPINE.md` refers to `AI_LOG.md` §7 D, which is §11 D. The spine is not edited in Phase 7.
  - `docs/COVERAGE.md` rows 2 to 8 still say "planned" for documents that now exist. **Resolved in Phase 7, Batch 1 (stale references).** **Resolved in Phase 7, follow-on batch:** the remaining COVERAGE status words and the revision 8 baseline.
- **Design work still open.**
  - IB-1, IB-2 and IB-3.
  - The durable buffer for kill-switch flip records (PR-10).
  - PR-40: the D14 schemas, value lists, alias coverage, vendor envelope and tests.
  - PR-41: the specification of the selected option A client and PV-14.
  - PR-40 also covers the response schema and per-action parameters, how a value's source travels with it, and the RP-18 gaps: names of deleted objects and the residual-check matching rule.
  - PR-32: the vendor credential and its custody. The relay is out of scope until it has its own transmission boundary design.
  - Enforced egress (OD-16, PR-14), now a condition for enabling hosted mode.
  - The fencing design against NFR-22.
  - FC-1 to FC-7.
  - The open PR and TM items in the two security documents.
- **Findings of the Phase 5 closure review.** An AI reviewer that had not written the documents read both of them at closure. Its findings are proposals for my decision. P-1 and P-3 are now covered by D14. None of the others is applied yet.
  - The list of conditions for enabling hosted mode does not name vendor selection, the vendor path, the allowlist content or OQ-10.
  - The canary detector in the gateway finds only planted strings, and no source plants them in production.
  - Vendor responses, retries and hosted requests held during an audit outage are not specified.
  - A per-cluster vendor credential also links requests to one customer (RP-16).
  - TS-11 says "once IB-2 is solved" where TH-6 needs IB-1 and IB-2. **Resolved in Phase 7, Batch 3 (design documents).**
  - Stale approvals are not covered as a threat of their own.
  - The RBAC matrix has no rows for Nightshift Prometheus or the watchdog's in-cluster parts.
  - TS-2's origin wording differs from §4.4. **Resolved in Phase 7, Batch 3 (design documents).**
  - The privacy review quotes AD-25's schema without its per-action parameters. **Resolved in Phase 7, Batch 1 (stale references).**
- **Findings of the Phase 5.1 adversarial review left open.** The correction round wrote the rules, but these parts wait for later work:
  - F2 and F3: bringing the rest of D14 into the PRD, and the FR-77 amendment (Phase 7). **Resolved in Phase 7, Batch 2 (PRD revision 8).**
  - F12: the per-action parameter definitions (PR-40).
  - F14: how a value's source travels with it (PR-40).
  - F18 and F19: the RP-18 gaps in the known-name set and the residual check (PR-40). They stay privacy and availability limitations.
- **Earlier human checklists.** The acceptance checklists in the Phase 2 and Phase 3 sections are not yet ticked.

My working approach for the remaining phases is to establish the existing work, identify the missing elements, make the design decisions, use Claude Code and BMAD for the relevant documentation and focused reviews, inspect the results and freeze each deliverable before moving forward.

The objective is not to produce the largest possible amount of documentation. It is to produce a coherent, technically justified and honest design proposal that addresses the requirements of the Orvex internship brief.

---

## Addendum: Phase 6 closure, 26 November 2026

I ran a final audit of the Phase 6 cost model. It was an AI audit run inside the same project, so it was not independent of the author.

The audit confirmed the arithmetic and the prices. It recomputed all eight FR-46 cells and found no mismatch against the research file.

The audit found traceability problems. The cost model cited audit IDs and a Draft 2 audit that were not kept in the repository. It also claimed that earlier drafts were in Git history, which was untrue.

The audit found two problems in Claude's own work on the validator. The docstring overstated how much the script reads from section 4. One check never read the document.

I decided each finding. I did not recreate the lost audit record, because a rebuilt record would be invented evidence. I replaced each audit ID with the plain decision it supported. I wrote that the record was not kept.

Claude Code then ran one bounded closure round. The validator went from 514 to 527 checks, with 0 failures. I added no price, input or formula change.

A last wording round corrected section 20 to say the validator reads most inputs. It also added a note to the Version row that the closure edits changed wording only.

The Draft 3 changelog and the Draft 5 corrections table were removed from the cost model in Draft 6. No copy of them is kept.

Phase 6 is closed as a CONDITIONAL PASS on documentation. Nothing is measured. Some card prices are unconfirmed. Staffing, payer, fleet mix and GPU choice stay open. Orvex has not validated any input.

The sections of this log are numbered 1 to 13, and the section titled Next steps is also numbered 13. I left the numbering as it was. In Phase 7 the Next steps section was renumbered to 14.

Items for the Phase 7 list:

1. `docs/COVERAGE.md` row 8 still says planned. **Resolved in Phase 7, Batch 1 (stale references).**
2. `docs/economics/assumptions.md` does not exist, because the assumptions live inside `cost-model.md`. **Resolved in Phase 7, Batch 1 (stale references).** The file will not be created, and COVERAGE row 8 points to `cost-model.md`.
3. Architecture section 15 lists central hosting as open, while the cost model uses a labelled proxy for it (CM-Q1). **Resolved in Phase 7, Batches 3 and 4.** The architecture owns central hosting, and the cost model uses the proxy only.
4. PR-34 audit volume now has a provisional estimate in the cost model.

---

## 15. Phase 7: Final consistency and delivery

Steps 1 and 2, edit batches 1 to 5, follow-on prompts A to E and closure batches CB-1 to CB-8 are done. Phase 7 stays in progress until the delivery steps below are finished.

### Step 1: contradiction inventory

Claude Code listed 67 findings and 28 possible findings across the package. It was an AI audit run in the same project, so it was not independent of the author. The Step 1 inventory itself was not kept in the repository. Only the Step 2 report and a summary of it remain.

### Step 2: verification

Claude Code then checked each quotation against the files with a script, and read the context of each finding. The report is `research/phase-7-audit-verification.md`. This was also an AI check, not a human review.

It confirmed 40 findings. It rejected 25 as not contradictions. It found 1 incorrect quotation, whose substance still held, and 1 finding with insufficient context. Of the 28 possible findings, it judged 10 genuine.

So the first audit overstated the number of contradictions by about a third. I fixed only the verified items and the work items I ruled on.

### My rulings

I ruled on the open questions the verification raised. The rulings are recorded in the documents they changed. Examples:
- AD-21, AD-18 and AD-19 decide DQ-1 to DQ-4 and DQ-6.
- AD-12 allows internal segment expiry.
- The architecture owns central hosting.
- CM-D1 becomes PRD clarification DC-9.
- The official overrule count is five.

### Edit batches

1. **Batch 1, stale references.** `COVERAGE.md`, `open-questions.md`, `technology-decisions.md`, `privacy-review.md`, `deployment-models.md`, `threat-model.md`, `safety-and-fleet-learning.md` and `product-brief.md`. "Planned" became "exists" for documents that exist. The DQ rows follow my ruling. "Entry 6" and "§10 D" became the correct pointers.
2. **Batch 2, PRD revision 8.**
   - DC-9 records CM-D1.
   - FR-68 lists the gate's assertion check (T2).
   - The rest of D14 sits under FR-32, FR-33, FR-77 and FR-82.
   - The trust table, SM-8, FR-11, PT-05, PT-23 and the FR-60 A-1 and A-4 rows carry notes from the failure catalogue.
   - §10 and R5-7 cite T6.
   - The consistency checks still show 104 requirements, 104 trace rows, 39 PT scenarios and 23 open questions.
3. **Batch 3, design documents.**
   - AD-6 lists the assertion check.
   - AD-12 allows internal expiry and records the durable flip buffer (D6, T7).
   - AD-3 points to IB-1.
   - AD-25 covers the HR-1 and HR-2 outputs.
   - The failure catalogue follows T4.
   - The threat model aligns origin pinning, TS-2, TS-8 and TS-11.
   - D10 no longer promises L1 diagnosis only.
   - `[RULING]` is defined.
   - OD-04 is updated.
   - The architecture owns central hosting.
4. **Batch 4, cost model.** Three wording fixes: the SM-4 threshold sentence, a traceability note on the Draft 2 audit figures, and the CM-Q1 owner. No number, price, input or formula changed. The validator still reports 527 checks, 527 PASS and 0 FAIL.
5. **Batch 5, delivery.** The README status line, a License section and a closing Open questions section.

### Follow-on batches

After these batches I ran five follow-on prompts, A to E. An earlier version of this sentence referred to a batch 6. No record confirms what that batch was, so the reference was removed at Phase 7 closure. Only the batches listed above are described.

- **A, PRD.** I added notes to the FR-60 introduction, acceptance criterion and A-6 row, to SM-8 and to the PT-23 premise. NFR-16 and PT-19 now say that internal segment expiry is not a delete through Nightshift's credentials. The revision stays 8. The PRD checks still give 104 requirements, 104 trace rows, 39 PT scenarios and 23 open questions.
- **B, design documents.** AD-20 and AD-8 now note that the gate's interim limit lasts until IB-1 and IB-2 are both solved. The per-entry safe states are proposed in failure-catalogue section 7. TD-12 and TD-14 follow my DQ ruling. The privacy review and the threat model mark each applied Phase 7 note. The failure catalogue names D1 to D9 for the senior review changes. I changed one note in `remediation-flow.mmd`, so I must render that diagram again.
- **C, revision 8 baseline.** COVERAGE has a revision 8 checks section and a note on A-2 and A-3. The open-questions blocker table header no longer says planned. The Sources rows and label definitions name PRD revision 8.
- **D, diagram links.** Claude Code stopped, because no rendered SVG or PNG file existed yet. Nothing changed. The renders existed by 28 November 2026, and closure batch CB-4 added the links.
- **E, this log.** I added notes for P-01, P-27 and D10, marked the follow-on items in section 14, and set Phase 7 to In progress.

### Closure audit and decisions, 28 November 2026

Claude Code ran a read-only audit of the whole package against the Orvex brief's requirements. It was an AI audit in the same project, so it was not independent of the author. The audit report was not saved in the repository.

- **What it checked.** It re-ran the cost validator: 527 checks, 0 failures. It re-ran the PRD consistency checks with a new script, and they passed. It also checked references to removed files, the diagram files and the Git working tree.
- **What it found.** Stale status statements, paths to removed files, one PRD finding that no document tracked (AR-M-1), small PNG renders, and unlinked diagrams. Most of the deliverables written since Phase 5 are not yet committed.
- **My decisions.** It listed ten points for my decision, C-1 to C-10. My answers:
  - C-1: a short v1 note in the product brief, keeping its examples.
  - C-2: keep "Copyright 2026 Orvex AI" under Apache-2.0, as the Orvex brief states.
  - C-3: embed the SVG diagrams and link the PNGs.
  - C-4: move the Phase 7 Step 2 summary to `_bmad-output/`.
  - C-5: add a new PRD checker, labelled as written in Phase 7.
  - C-6: no rewrite of this repository's history; a clean submission repository, with this one kept as a backup.
  - C-7: keep the BMAD and Claude tooling, but stop tracking `_bmad/config.user.toml`.
  - C-8: use `main` for the submission.
  - C-9: remove the unsupported batch 6 reference.
  - C-10: leave my Phase 2 and Phase 3 checklists for me to tick.

### Closure batches

Claude Code applied these, and I set their scope. No settled decision, limitation, requirement, ID, priority or PT scenario changed. The PRD stays at revision 8.

1. **CB-1, stale references.**
   - The paths to the removed copy of the Orvex brief now name the brief as supplied separately.
   - COVERAGE and open-questions name PRD revision 8.
   - The privacy review says that FR-77 names a gateway rejection.
   - The failure catalogue notes that PRD revision 8 carries TN-1 to TN-5 as proposals.
2. **CB-2, PRD checker.** `research/prd-checks/check_prd.py` is new. COVERAGE records its result: 0 errors, including the §13 to §9 comparison that had not been rerun.
3. **CB-3, PRD wording.**
   - §0 gives no repository path for the brief.
   - The §15 DQ lead sentence and the DQ-6 row match my DQ ruling.
   - The revision stays 8.
4. **CB-4, architecture.**
   - `architecture.md` §14 gains A-30 (AR-M-1, latency budget) and A-31 (central hosting).
   - The catalogue and the cost model point to A-31.
   - The cost model Version row records the Phase 7 wording edits.
   - The gate note in `remediation-flow.mmd` names IB-1 and IB-2 and all three unclaimed checks.
   - §2 embeds the diagrams.
5. **CB-5, product brief.** Two v1 notes. The examples are unchanged.
6. **CB-6, records.**
   - The Step 2 summary is copied to `_bmad-output/planning-artifacts/phase-7-step2-summary.md` with a historical header.
   - The audit report has a historical-record note.
   - `.gitignore` names `_bmad/config.user.toml`.
7. **CB-7, README.** Pointers to COVERAGE, open questions, this log, the diagrams, the planning record and the two check scripts. A note that the Orvex brief is supplied separately. The License line points to `LICENSE`.
8. **CB-8, this log.**

After these batches the cost validator reports 527 checks with 0 failures, and the PRD checker reports 0 errors. These are document checks only.

### Removed files

Before delivery I removed two files from the working tree:
- `CLAUDE.md`, the project instruction file that guided Claude Code throughout the project;
- `research/orvex-brief.pdf`, my copy of the Orvex brief.

Both remain in this repository's Git history up to commit `6e29775`. Delivery plan, 28 November 2026: I will copy the working project to my local machine, leave out `.git` and the local tooling that `.gitignore` names (`.venv/`, `_bmad/` and the Claude Code configuration in `.claude/`), and initialise a new Git repository there. Its history will not contain either file. This replaces the earlier plan to build a separate clean submission repository on `main` (C-6, C-8). I will keep this repository, with its original history, as a backup. Documents that gave the brief's path now name the brief as supplied separately. The Phase 5 correction report moved to `_bmad-output/planning-artifacts/` (section 9).

### What I do myself

These steps are mine, outside Claude Code:
- adding the `LICENSE` file. The file is now in the repository.
- rendering the five Mermaid diagrams to SVG and PNG. Done on 28 November 2026 on my local ASUS machine (Mermaid CLI 12.2.0, Puppeteer with Chrome Headless Shell 158.0.8127.88), and the files were copied to the VM. The latest audit verified all five PNGs at 2352 px wide and every render newer than its source. The right-most actuator note is still clipped at the edge of `remediation-flow.png`.
- a secrets scan of the repository before delivery. Claude Code ran it as part of the final read-only audit on 28 November 2026. It was a pattern scan of the working tree and of all 10 commits in this repository's history, for credentials, private keys, tokens, `.env` files, databases and kubeconfigs. It found none. It also found that the Orvex brief PDF and `CLAUDE.md` are still in this repository's history. This is an AI audit result, not a manual check by me, and a pattern scan can miss secrets.
- removing `research/phase-7-inventory-step1.md`, now copied to `_bmad-output/`. Done on 28 November 2026.
- building the submission repository by the delivery plan under *Removed files* above.
- ticking the Phase 2 and Phase 3 checklists for the steps I completed.

### Limits

- Nothing is built or tested. No prototype or PoC exists.
- Orvex has validated nothing, and no question was sent to Orvex.
- The audits and checks in Phase 7 are AI work in the same project. They show documentation consistency only, not technical correctness.
