# PRD review rules

## Walk the requirement as a scenario

Start from the stated user outcome, actors, scope and authoritative references. For each material flow, follow the actor's action through the precondition, decision, state change and visible result. Check the related acceptance criteria and any exceptions defined elsewhere in the document.

Inventory the rules supplied by the PRD, including applicable tables, prototypes, diagrams, attachments, decisions and external contracts. Record the version or digest, the part reviewed and each source's role in deciding the behavior or acceptance. If a required source cannot be checked, identify the scenarios it affects and the evidence needed to verify them. Keep reviewing cases that can be settled from the sources already read.

For a shared product object, compare who may perform each action on whose object at every relevant entry point. Follow side effects into the next user's workflow. Compare a universal restriction with every narrower grant; check for stated precedence or an explicit exception. For each suspected gap, try deriving one concrete acceptance case from the existing prose.

Trace the applicable steps from trigger and eligibility through each handoff between users, surfaces or systems, to the authoritative state change, downstream feedback and acceptance observation. At a handoff, check who owns the action, what data and scope transfer, and when the receiving side can observe success or failure. Replay plausible failures as well as the normal path. Where relevant, try a boundary value, an interrupted or partially successful action, a repeat, and two operations that cross in time. For each, find the resulting user and system state, how they reconcile, and whether a retry, cancellation or compensating action reaches a defined end state.

| Lens | Question to resolve |
| --- | --- |
| Goal and scope | Can the reader tell what problem is being solved, who benefits, what observable outcome counts as success and which cases the current release covers? If a metric or service level is promised, check the condition, measurement and threshold needed to judge it. |
| Authority and boundaries | Would the stated permissions, eligibility, limits or priorities give two different decisions for the same input? |
| Business logic | For the same actor, data, time and state, which branch wins? Check definitions, boundary comparisons, scope and precedence across prose, tables, diagrams and acceptance criteria. |
| End-to-end flow | Does each handoff provide the recipient everything needed to reach the stated result, including the responsible role, identifiers, time or scope where they change behavior? |
| Lifecycle | After success, failure, cancellation or retry, where relevant, is the resulting user-visible state defined? |
| Data and cross-system dependencies | Check the source of truth and responsible party where a handoff changes the result. Test data visibility, irreversible actions, compatibility or rollback when they can change an in-scope user's data, access or recovery. |
| Acceptance | Could two testers run the same case and reasonably disagree on pass or fail? Identify the missing observation, boundary, or measurement. |

## Substantiate a finding

Use the smallest concrete counterexample. Quote the exact text and locate it by clause ID, or by heading and paragraph when IDs are absent. For a table name the heading, relevant row and column. Physical line numbers help locate a passage within a specific revision. For a contradiction cite both governing passages and check for an explicit precedence rule. For a missing decision cite the closest relevant passage, check the rest of the supplied material, and describe which possible outcomes are still consistent with it.

For each supporting quotation, name the specific claim it establishes. Remove a quotation if the remaining evidence already establishes every claim and it adds only background. Put passages considered as possible exceptions in the countercheck, explaining whether they govern this scenario.

Classify a finding as a contradiction, ambiguous behavior, missing decision, or untestable criterion. Give the functional consequence and the smallest question or correction that would settle it. Assign blocking severity when the open point prevents a consistent implementation or acceptance decision. Use lower severity for narrower impacts and explain the affected case.

An explicit exclusion resolves a scope question. Apply global defaults and referenced decisions wherever they govern. If the answer depends on an unavailable referenced source, identify that source and the verification needed. Treat preferences about implementation, document layout and additional features as suggestions only when the user asks for them. Merge repeated symptoms of the same decision into one finding.

Probe latent faults by replaying a specific credible event order. For example, an item arrives after a user clicks “mark all read” and before the request completes. If the PRD says new arrivals remain unread and also uses the completion-time list, cite both rules and show what that item becomes under each. When the outcome depends on an unread source or a prerequisite you cannot verify, report a pending risk with its trigger, potential impact and evidence needed. A readable PRD that leaves the product outcome undecidable supports a confirmed finding for that gap.

Distinguish a product outcome that the text leaves undecidable from a missing example or a choice the implementer can safely make. For ambiguities, name competing observable outcomes still permitted after reading all applicable clauses. For conflicts, show the same case receiving incompatible mandatory outcomes. Preserve the reviewed revision and identify any later owner decision separately from the original evidence.

Before reporting, try to disprove each finding. Start at an exposed, in-scope entry and follow the documented guard order until an outcome is reached. A path that has already returned cannot also reach a later success rule. An excluded interaction needs a rejection contract only when the PRD actually exposes it or promises a specific response. When two wordings convey the same required outcome, identify what user-visible or acceptance decision would change. Keep the finding only if it survives this check, and identify the strongest passage considered in its defense.

## Report the review

When a field or implementation detail is unspecified, hold the actor, target, action and entry point fixed. If several implementations produce the same required outcome, engineering can choose among them. Report a product decision when the choices change the result for that same scenario or leave a promised outcome untestable.

Report in the user's language. In a full review, use the flow checks to show the requirement-to-acceptance chain for each material normal or exception scenario, including scenarios where the chain is complete.

| Requirement and location | Scenario | Observable result or gap | Acceptance evidence and status | Related finding or source needed |
| --- | --- | --- | --- | --- |

Give the requirement by its clause ID or source location and describe the scenario with the actor, precondition and event. In the acceptance column, use **covered** with the verifying statement, table or procedure, **missing** when all governing sources were checked and provide no applicable acceptance check, or **pending** with the source still needed. Cite the requirement as acceptance evidence when it expressly instructs how to verify the behavior. Label a reviewer-designed case as proposed.

For each finding include its location and quotation, the triggering scenario, the conflicting or missing outcome, impact, severity, and a decision question. Preserve product choices for the owner. Keep pending risks distinct from confirmed findings and indicate the missing evidence. If the supplied scope yields no substantiated findings, say so and identify what was reviewed.
