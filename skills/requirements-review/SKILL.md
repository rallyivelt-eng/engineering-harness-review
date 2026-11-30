---
name: requirements-review
description: Use when asked to review or score an existing PRD (需求评审、PRD 评审、PRD 打分), check whether its business rules and end-to-end flows hold, or re-review a revised PRD against earlier findings and decisions.
---

# Requirements Review

## First review

A request to review an existing PRD defaults to a complete first review, including a readiness score. Identify the PRD version, product outcome and scope. Inventory the referenced material that governs behavior or acceptance and use [the review rules](references/review-rules.md) to test the product logic, trace each material path end to end, and check that normal and exceptional paths reach an observable outcome.

Use the neighboring `engineering-playbook/references/review-workflow.md` to score the review from the same evidence. If Playbook already owns the report, supply the flow checks, findings and criterion evidence for that report. If the scoring package is unavailable, mark the score unverified, name the missing package and deliver the rest of the review. Follow an explicitly narrowed request such as findings-only or a review of one section.

Test each candidate finding with a concrete actor, input or state. Name the two incompatible outcomes, the missing decision, or the observation a tester cannot make. Look for text elsewhere in the PRD that resolves it before including it in the report.

Deliver the first report in the same turn, before asking for product decisions. Use this order for the full report:

1. **Summary.** Reviewed version, readiness score or evidence gap, delivery recommendation and highest-impact issues.
2. **Score breakdown.** One row per criterion with columns for criterion, earned/max points, deducted points and reason with source. Explain the specific outcome that supports the points or is still missing in each row. Include the relevant finding ID where there is one.
3. **Flow and acceptance checks.** Use the table in the review rules with a governing requirement locator in every row. For each material normal or exception scenario, give the concrete trigger, intended observable outcome, and acceptance status with its source or missing evidence.
4. **Issues to confirm.** Every substantiated problem in impact order. Use a stable ID, exact source, concrete trigger, possible outcomes or missing rule, impact, and a question the owner can answer. A review with zero substantiated findings is valid.

For a follow-up on a revised PRD, use [the revision review](references/revision-review.md) with the previous findings, the new text and any owner decisions. A full readiness re-review also rescans changed flows and recomputes the score. A request to verify specific earlier findings focuses on their decisions, revised rules and acceptance evidence. When the request also asks for implementation status or handoff, give the implementation findings their own section.

After the review, if the user has selected OpenSpec clarification and one grounded finding still needs an owner decision, use [the optional clarification handoff](references/clarification.md) for that finding. Otherwise deliver the review with its own question. A request to clarify an already reviewed finding can resume here using its source evidence.
