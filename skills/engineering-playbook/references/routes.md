# Project duties

Select by the work the user asks to complete and the project's current evidence gap. A stage can have several duties, each with its own output.

| Stage | Duty | Select when the work item needs |
| --- | --- | --- |
| G1 | `requirements-analysis` | A scoped need and observable acceptance criteria. |
| G1 | `requirements-review` | An existing PRD needs review for conflicting behavior, missing product decisions or untestable acceptance criteria. |
| G2 | `technical-research` | Traceable sources, options and open questions. |
| G2 | `technical-evaluation` | A comparable experiment or a supported technical choice. |
| G3 | `architecture-design` | Component responsibilities, contracts and boundaries. |
| G3 | `design-walkthrough` | A walkthrough of a concrete path, including failures. |
| G3 | `architecture-review` | Findings against an identified design revision. |
| G3 | `implementation-planning` | Ordered tasks and their verification steps. |
| G3 | `test-strategy-design` | A risk-based plan for gathering evidence. |
| G1–G5 | `requirement-traceability` | Requirement-to-check linkage and missing evidence. |
| G4–G5 | `framework-validation` | Actual independent consumer or recovery evidence. |
| G4 | `engineering-review` | Implementation findings against a contract. |
| G1–G5 | `documentation-review` | Conflicting, stale or disconnected project materials. |
| G1–G5 | `stage-gate-review` | A decision-ready list of satisfied and open conditions. |
| G4–G5 | `acceptance-testing` | Current execution evidence against required checks. |

Use `engineering-handoff` when resuming paused work or judging whether an existing receipt still applies. For traceability followed by acceptance testing, pass the identified check IDs and evidence gaps into testing. For planning followed by test strategy, pass task IDs, dependencies and acceptance risks. Each following duty validates that its input still matches the candidate.

For a PRD review, `requirements-review` owns the findings. If the user also selects OpenSpec clarification, its optional handoff explores one still-open decision after the finding has been grounded in the PRD.

For the combined [review workflow](review-workflow.md), select `requirements-review` for PRD findings, `documentation-review` when claims span documents, and `architecture-review` or `requirement-traceability` only when the requested evidence calls for those duties. Load `engineering-handoff` when the request also asks how to continue the work. A score request by itself leaves the handoff optional.
