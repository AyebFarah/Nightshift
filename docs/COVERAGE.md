# Brief coverage map

| Status | |
|---|---|
| Proposed for production | Every requirement this map points to |
| Built | Nothing. No prototype or PoC is built in this package (PRD §0, *Scope decision: no prototype*) |
| Tested | Nothing. Every verification named here, including every verification scenario (PT-n), is planned for a future build. None has been executed |
| Still assumed | Every answer document exists as a design. None is built, tested or validated by Orvex. The mapping is only as good as PRD revision 8 |

This file maps the Orvex brief's eight questions and eight capabilities to the documents that answer them and to the PRD requirements that cover them. It is built from the Orvex brief (the Orvex AI Intern Design Brief, supplied separately and not kept in this repository) and `docs/product/PRD.md` (revision 8. Revision 3 applied the IR1 change set. Revision 4 added the AD-3 addendum. Revision 5 added ten design decisions. The Phase 1 closure added seven decisions. Revision 7 records the technology design decisions. Revision 8 records CM-D1 as DC-9 and the Phase 7 consistency changes).

- **Status.** *exists* means the answer document is in the repository. Each answer is a design, not a test. *Partly answered in PRD* means the PRD fixes the requirements, and the design answer lives in the named document. Phase 7 note, 26 November 2026: every row said *planned* before the answer documents were written.
- **Requirement IDs** refer to `docs/product/PRD.md`. The PRD groups requirements by capability (C01–C08), not by question, so one requirement can appear under more than one question.
- **Verification** of each requirement (verification scenario PT-n, or another method) is in PRD §9, and the scenarios are defined in PRD §10. They describe planned verification for a future build, not executed tests. No prototype is built in this package, so none has run.
- **Hosted-mode-only questions.** OQ-4 and OQ-10 are classified hosted mode only (PRD §13): v1 can ship in local and L1-only modes without an answer, but hosted mode remains disabled.

## The eight questions

| # | Brief question | What it asks | Where answered | Status | PRD requirements | Blocking open questions |
|---|---|---|---|---|---|---|
| 1 | Technology | Which open source projects to build on to collect, store, detect and act. What was rejected and why | `docs/architecture/technology-decisions.md` | exists, decisions accepted in the technology round | Collect: FR-1, FR-2, FR-4, FR-5. Store: NFR-15, NFR-16, NFR-18. Detect: FR-7, FR-8, FR-9. Act: FR-13, FR-68, FR-78. Signing and delivery: FR-41, FR-54, FR-57. Limits the choices must meet: NFR-5, NFR-6, NFR-9, NFR-21. Open-source reading: PRD §11 | OQ-19 |
| 2 | Architecture | What runs per node, per cluster and centrally. What changes between bare metal and EKS. What if Nightshift fails | `docs/architecture/architecture.md`, `docs/architecture/deployment-models.md` | exists (both). Partly answered in PRD §3 (components) and §4 C06 (trust boundaries) | Per node, cluster and centre: FR-1, FR-4, FR-6, FR-39, FR-52, FR-53, FR-57, FR-68, FR-71, FR-78, FR-79, NFR-5, NFR-6, NFR-8. Bare metal versus EKS: FR-2, FR-3, FR-30, FR-63, OOS-5, OOS-6. If Nightshift fails: NFR-10, NFR-11, NFR-12, NFR-13, NFR-14, NFR-21, NFR-22 | OQ-13, OQ-18, OQ-20 |
| 3 | Failures | Which twenty matter most. Which can be predicted, fixed or only reported | `docs/reliability/failure-catalogue.md` | exists. The initial allowlist candidates A-1 to A-6 are in PRD FR-60. Phase 7 note, 26 November 2026: A-2 and A-3 are not offered in v1 (`docs/reliability/failure-catalogue.md` §4). They stay FR-60 candidates | Signals: FR-2, FR-4, FR-5. Predicted: FR-8, FR-9, FR-11. Fixed: FR-14, FR-51, FR-60, FR-64, FR-38. Only reported: FR-3, FR-7, OOS-4, OOS-5, OOS-12 | OQ-5, OQ-11, OQ-12, OQ-15, OQ-16 |
| 4 | Intelligence | Where rules and statistics suffice. Where a model is worth its cost. How it works with and without a GPU | `docs/architecture/intelligence.md` | exists | Rules first: FR-28, FR-49, FR-77, NFR-4, NFR-12. Model use and its limits: FR-27, FR-35, FR-49, FR-50, FR-67. With and without a GPU: FR-31, FR-32, FR-36, FR-74, NFR-9. Prediction terms: PRD §3 (confidence, low confidence, severity, warning horizon) | OQ-6, OQ-8 |
| 5 | Privacy | How to limit what a hosted model sees, strip private data first and prove it to a customer | `docs/security/privacy-review.md` | exists | Limit: FR-31, FR-33, FR-35, FR-36, FR-71, FR-80, FR-82, OOS-10, OOS-11, OOS-17. Strip: FR-32, FR-39, FR-72. Prove: FR-34, FR-81, NFR-15, NFR-17, NFR-18, FR-70. Tenancy and consent: FR-37, FR-44, FR-73 | OQ-4, OQ-10, OQ-14 |
| 6 | Security | How to stop a crafted log line or a compromised agent from doing harm | `docs/security/threat-model.md` | exists. Trust boundaries are stated in PRD §4 C06 | Crafted log line: FR-13, FR-15, FR-35, FR-67, OOS-1. Compromised agent: FR-38, FR-52, FR-53, FR-54, FR-55, FR-57, FR-66, FR-68, FR-69, FR-78, NFR-20, NFR-22. Tampered rules and records: FR-41, FR-42, FR-73, NFR-16, NFR-19 | OQ-17, OQ-19, OQ-23 |
| 7 | Safety | How a repair avoids making things worse. What stops two fixes fighting. When to call a person | `docs/architecture/safety-and-fleet-learning.md` | exists | Not worse: FR-14, FR-15, FR-16, FR-17, FR-18, FR-20, FR-51, FR-58, FR-60, NFR-7, NFR-21. Fixes fighting: FR-19, FR-61, FR-62, FR-63, FR-42, FR-43, FR-56, NFR-22. Calling a person: FR-21 to FR-26, FR-59, FR-65, FR-66, FR-79. Fleet rollout safety: FR-40, FR-43, FR-45, FR-56 | OQ-2, OQ-9, OQ-11, OQ-16, OQ-18 |
| 8 | Cost | Cost per cluster per month at 100 and 10,000 clusters, with a GPU and with a hosted model. What moves it most | `docs/economics/cost-model.md`. Its assumptions and inputs are in §2 and §4 | exists | Eight cells and "sensible" share: FR-46. Inputs and sensitivity: FR-47. GPU sharing: FR-74. Operations overhead: FR-75. Break-even: FR-76. Measured inputs: FR-48, FR-49, FR-50, NFR-8, NFR-9. Accuracy and what a future build could measure: SM-3, SM-11 | OQ-3, OQ-7, OQ-20, OQ-21, OQ-22 |

**Result.** All 8 questions have an answer document and requirements. Each answer is a design, not a test. Nothing is built or tested, and no answer is validated by Orvex. The PRD answers *what* must hold. The answer documents answer *how*.

## The eight capabilities

| # | Capability (Orvex brief) | PRD section | Requirements | Main verification (planned) |
|---|---|---|---|---|
| C01 | Watch the whole stack | §4 C01 | FR-1 to FR-6 | TC on OMK and on the supported EKS node types: managed node groups on EC2 with Amazon Linux. Fargate, EKS Auto Mode and Bottlerocket nodes are not supported in v1 and appear as *not available* (PRD §15 DC-2) |
| C02 | See trouble coming | §4 C02 | FR-7 to FR-12, NFR-1, NFR-2 | PT-01 to PT-03, PT-15, REPLAY |
| C03 | Fix what's safe | §4 C03 | FR-13 to FR-20, FR-58, FR-60 to FR-64, FR-78 | PT-04, PT-07 to PT-09, PT-12, PT-26, PT-29, PT-32, SEC |
| C04 | Ask before anything risky | §4 C04 | FR-21 to FR-26, FR-51, FR-52, FR-59, FR-65, FR-66, FR-79 | PT-05, PT-06, PT-14, PT-21, PT-23, PT-30, PT-31, SIM |
| C05 | Explain itself plainly | §4 C05 | FR-27 to FR-30, FR-77, FR-81 | PT-10, PT-16 |
| C06 | Protect customer data | §4 C06 | FR-31 to FR-38, FR-53 to FR-55, FR-67 to FR-72, FR-80, FR-82 | PT-11, PT-17, PT-18, PT-24, PT-25, SEC |
| C07 | Learn across the fleet | §4 C07 | FR-39 to FR-45, FR-56, FR-57, FR-73 | SIM, INS. A single-cluster future build could not show effectiveness (SM-5, SM-10) |
| C08 | Cost what it's worth | §4 C08 | FR-46 to FR-50, FR-74 to FR-76 | DOC, PT-18, PT-22 |
| — | Cross-cutting NFRs (latency, resources, availability, auditability) | §5 | NFR-1 to NFR-22. NFR-1 and NFR-2 serve C02. The rest serve every capability | PT-10, PT-13, PT-19, PT-22, PT-28, TC, SOAK, BENCH |

All 8 capabilities have requirements. Every FR and NFR in the PRD (82 FR and 22 NFR) has a row in PRD §9, with an architecture component and a named verification. The checks below were run by script against PRD revision 2, and re-run with a rebuilt script after the editorial cleanup (0 errors). They were not re-run against revision 3:
- Every defined FR and NFR has exactly one trace row, with the same priority.
- Every PT cited exists in PRD §10.
- The PTs an acceptance criterion cites match its trace row, in both directions.
- Every OQ cited exists in §13, and §13's "Blocks" column agrees with §9's "Blocked by" column.
- No ID is referenced without being defined.

**Re-check against revision 4.** An ad hoc script re-ran part of these checks. Results:
- **Passed, 0 errors:**
  - every FR and NFR (104) has exactly one trace row with the same priority;
  - every cited PT is defined in §10;
  - the PTs each acceptance criterion cites match its trace row in both directions;
  - every cited OQ is defined in §13.
- **Not re-run:**
  - the comparison of §13's "Blocks" with §9's "Blocked by";
  - undefined FR, NFR or other IDs;
  - the PT-27 statement below.

PT-27 is the only verification scenario with no requirement, because it is optional (as of the revision 2 check above).

## Requirements that answer no question directly

These serve the capabilities but answer none of the eight questions directly. They are traced in PRD §9.

- Warnings and operator feedback: FR-10, FR-12, NFR-1, NFR-2, NFR-3.
- Plain explanations: FR-29.

## Verification-scenario coverage, honestly stated

No prototype or PoC is built in this package (PRD §0). The verification scenarios in PRD §10 are planned for a future build, which would cover one simulated disk-exhaustion scenario and its variants (PRD OOS-15). None has been executed. Of 104 requirements, 54 cite at least one verification scenario (PT-n) in the PRD §9 *Verification* column (counted by script from PRD revision 5, unchanged from revision 4; revision 3 had 53, and revision 4 added PT-39 to FR-78's row). The other 50 rely on test clusters, simulation, inspection, security review or document review, also all planned. Fleet learning, hardware explanation, multi-cluster load and production cost could not be shown by such a single-scenario build.

## PRD revision 4 closure checks

Automated checks reported:
- 104 requirements and 104 traceability rows, with matching priorities.
- Acceptance-criterion PT references match their traceability rows.
- No undefined ID references.
- No mismatches between §13 Blocks and §9 Blocked by.
- OQ-1 to OQ-23 match research/open-questions.md.

These are document consistency checks only. No implementation or PT-n scenario has been executed. The PRD remains CONDITIONAL PASS.

## PRD revision 5 checks

Revision 5 applies Farah's ten revision 5 design decisions (PRD §0). It changes requirement text in FR-14, FR-26, FR-40, FR-43, FR-56, FR-68, FR-81, NFR-15 and NFR-17, and acceptance criteria in FR-14, FR-40, FR-43, FR-56 and FR-81. No requirement ID, priority, §9 trace row, PT scenario or PT citation changed, so no row of the two tables above changed. The changed acceptance checks in FR-40, FR-43 and FR-56 are SIM cases, FR-14's is an INS case, and FR-81's is a TC case.

An ad hoc script ran against the working tree. 0 errors:
- 104 requirements (82 FR, 22 NFR) and 104 traceability rows, with matching priorities (85 Must, 18 Should, 1 Could);
- the PTs each acceptance criterion cites equal its trace-row PTs, in both directions;
- every cited PT is defined (39), and 54 of 104 requirements cite a PT;
- no undefined ID references (FR, NFR, PT, OQ, SM, OOS, US, A, DQ, IB, CL, V3, V4);
- no mismatch between §13 *Blocks* and §9 *Blocked by*;
- OQ-1 to OQ-23 rows identical in PRD §13 and `research/open-questions.md`;
- every Markdown table row has its header's cell count.

These are document consistency checks only. No implementation exists and no PT-n scenario has been executed. The PRD remains CONDITIONAL PASS and is not approved for v1.

## PRD revision 8 checks

The revision 8 batch of 26 November 2026 reran the PRD consistency checks with an ad hoc script. The revision 8 follow-on edit reran them with the same result. 0 errors:
- 104 requirements (82 FR, 22 NFR) and 104 traceability rows, with matching priorities (85 Must, 18 Should, 1 Could).
- 39 PT scenarios defined in PRD §10.
- OQ-1 to OQ-23 rows identical in PRD §13 and `research/open-questions.md`.
- No undefined FR, NFR, PT, OQ, SM, OOS, DQ, CL, DC or R5 reference.
- 0 Markdown table rows with a wrong cell count.

Not rerun: the comparison of §13 *Blocks* with §9 *Blocked by*. These are document checks only. Nothing was executed, and no PT-n scenario has run.

## Reproducible PRD checker (Phase 7)

The scripts behind the checks above were not kept. `research/prd-checks/check_prd.py` was written by Claude Code in Phase 7, on 28 November 2026, so that a reviewer can rerun the same kinds of checks. It is a new script, not the one used for the earlier checks, and it is not part of Nightshift. Run it with `python3 research/prd-checks/check_prd.py`.

Result on PRD revision 8, 28 November 2026, 0 errors:
- 104 requirements (82 FR, 22 NFR) and 104 traceability rows, with matching priorities (85 Must, 18 Should, 1 Could).
- 39 PT scenarios defined in §10. 54 of 104 requirements cite a PT in their trace row. The PTs each acceptance criterion cites equal its trace-row PTs.
- §13 *Blocks* agrees with §9 *Blocked by* for every OQ (66 links). This is the comparison not rerun above.
- No undefined FR, NFR, PT, OQ, SM or OOS reference.
- OQ-1 to OQ-23 rows identical in PRD §13 and `research/open-questions.md`.
- 0 Markdown table rows with a wrong cell count in either file.

These are document checks only. They show that the PRD's IDs and tables agree. They do not show that any requirement is correct, implemented or tested.
