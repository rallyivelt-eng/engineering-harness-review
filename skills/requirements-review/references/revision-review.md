# Re-review a revised PRD

Identify the work item, the original review and the new PRD revision or digest. Bring forward each finding's ID, original revision, quoted passage, triggering case and question. Keep IDs across edits that move or rename clauses. When an older report lacks IDs, assign IDs once and show the mapping to the original findings. Allocate new IDs only for new issues, after checking existing IDs in this work item.

For each prior finding, record the decision and its source separately from the evidence in the revised PRD. An attributed owner answer or an approved decision can settle the product choice. An unattributed suggestion leaves that choice open. A later approved change supersedes the earlier choice only within its recorded scope.

Replay the original scenario against the current text. Quote the new behavior, then locate where the PRD calls for verifying that behavior with an actor, input and observable result. An acceptance table or explicit verification instruction can establish that evidence without an AC ID. A measurable product rule lets the reviewer design a test. If the PRD only states the rule, mark the document partial and present the test as a proposal. Cite the same paragraph in both roles only when it also specifies how acceptance is checked.

Report both observations for each finding:

| Field | Values and evidence |
| --- | --- |
| Owner decision | Pending, answered (cite who, where and what), or no separate decision needed when the original defect concerned only wording or testability. |
| Revised document | Implemented in the PRD when the cited behavior and acceptance criterion agree and settle the original scenario. Partial when one is missing. Unchanged when the original gap remains. Conflict when the new text contradicts the applicable decision or its own acceptance criterion. Unverified when evidence needed for comparison is unavailable. |

If a product choice is still pending, identify any rule and criterion already drafted in the revision and keep the finding open for owner confirmation. A removed flow needs a source explicitly approving its exclusion and a check of references that still promise it. A deleted paragraph alone cannot close a finding. Record the IDs of any new findings discovered during the replay and keep the previous review intact.

Return the old and new revision once, then one row per original finding: ID and original evidence, decision/source, new behavior and AC references, assessment, and the next missing evidence or action. Name the reviewed scope if the user selected only part of the earlier report. Write results or update formal project records only when requested.
