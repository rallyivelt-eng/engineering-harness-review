# PRD review rules

## Walk the requirement as a scenario

Start from the stated user outcome, actors, scope and authoritative references. For each material flow, follow the actor's action through the precondition, decision, state change and visible result. Check the related acceptance criteria and any exceptions defined elsewhere in the document.

For a shared product object, compare who may perform each action on whose object at every relevant entry point. Follow side effects into the next user's workflow. Compare a universal restriction with every narrower grant; check for stated precedence or an explicit exception. For each suspected gap, try deriving one concrete acceptance case from the existing prose.

| Lens | Question to resolve |
| --- | --- |
| Goal and scope | Can the reader tell who benefits, which outcome counts and which cases the current release covers? |
| Authority and boundaries | Would the stated permissions, eligibility, limits or priorities give two different decisions for the same input? |
| Lifecycle | After success, failure, cancellation or retry, where relevant, is the resulting user-visible state defined? |
| Acceptance | Could two testers run the same case and reasonably disagree on pass or fail? Identify the missing observation, boundary, or measurement. |

## Substantiate a finding

Use the smallest concrete counterexample. Quote the exact text and locate it by clause ID, or by heading and paragraph when IDs are absent. For a table name the heading, relevant row and column. Physical line numbers help locate a passage within a specific revision. For a contradiction cite both governing passages and check for an explicit precedence rule. For a missing decision cite the closest relevant passage, check the rest of the supplied material, and describe which possible outcomes are still consistent with it.

For each supporting quotation, name the specific claim it establishes. Remove a quotation if the remaining evidence already establishes every claim and it adds only background. Put passages considered as possible exceptions in the countercheck, explaining whether they govern this scenario.

Classify a finding as a contradiction, ambiguous behavior, missing decision, or untestable criterion. Give the functional consequence and the smallest question or correction that would settle it. Assign blocking severity when the open point prevents a consistent implementation or acceptance decision. Use lower severity for narrower impacts and explain the affected case.

An explicit exclusion resolves a scope question. Apply global defaults and referenced decisions wherever they govern. If the answer depends on an unavailable referenced source, identify that source and the verification needed. Treat preferences about implementation, document layout and additional features as suggestions only when the user asks for them. Merge repeated symptoms of the same decision into one finding.

Distinguish a product outcome that the text leaves undecidable from a missing example or a choice the implementer can safely make. For ambiguities, name competing observable outcomes still permitted after reading all applicable clauses. For conflicts, show the same case receiving incompatible mandatory outcomes. Preserve the reviewed revision and identify any later owner decision separately from the original evidence.

Before reporting, try to disprove each finding. Start at an exposed, in-scope entry and follow the documented guard order until an outcome is reached. A path that has already returned cannot also reach a later success rule. An excluded interaction needs a rejection contract only when the PRD actually exposes it or promises a specific response. When two wordings convey the same required outcome, identify what user-visible or acceptance decision would change. Keep the finding only if it survives this check, and identify the strongest passage considered in its defense.

## Report the review

When a field or implementation detail is unspecified, hold the actor, target, action and entry point fixed. If several implementations produce the same required outcome, engineering can choose among them. Report a product decision when the choices change the result for that same scenario or leave a promised outcome untestable.

Report in the user's language. For each finding include its location and quotation, the triggering scenario, impact, severity, and a decision question. Preserve product choices for the owner. If the supplied scope yields no substantiated findings, say so and identify what was reviewed. Keep any genuinely unverified external dependency separately identified.
