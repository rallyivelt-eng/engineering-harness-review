---
name: requirements-review
description: Review an existing PRD for conflicting behavior, missing decisions and untestable acceptance criteria. Use for 需求评审, PRD 评审 or 新版 PRD 复审, including checking which prior findings and owner decisions a revision addresses.
---

# Requirements Review

For a new review, identify the PRD version, product outcome and scope. Use [the review rules](references/review-rules.md) to walk the relevant flows. For a follow-up on a revised PRD, use [the revision review](references/revision-review.md) with the previous findings, the new text and any owner decisions. Read linked sources within the authorized scope.

Test each candidate finding with a concrete actor, input or state. Name the two incompatible outcomes, the missing decision, or the observation a tester cannot make. Look for text elsewhere in the PRD that resolves it before including it in the report.

Return findings in impact order. Identify the reviewed PRD revision or content digest and give each finding a stable ID unique within its work item. Cite the exact source, describe a realistic consequence and ask the owner a specific question. Clearly identify any conclusion that depends on material the reviewer could not verify. If all in-scope scenarios have a consistent and observable outcome, a review with zero findings is valid.

After the review, if the user has selected OpenSpec clarification and one grounded finding still needs an owner decision, use [the optional clarification handoff](references/clarification.md) for that finding. Otherwise deliver the review with its own question. A request to clarify an already reviewed finding can resume here using its source evidence.
