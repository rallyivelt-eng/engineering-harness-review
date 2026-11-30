---
name: engineering-handoff
description: Use when asked to resume paused engineering work, check implementation progress or applicable test evidence, or carry forward numbered replies from an existing review.
license: MIT
---

# Engineering Handoff

Produce a handoff that lets the next person continue the task and audit its evidence. Use the available materials and read-only project checks by default. A review report is optional.

When the request asks to assess a PRD's content, use an available PRD review Skill (`requirements-review`, or `reviewing-prds` for a Feishu PRD) for the document findings and score. Add the handoff when the request also asks about implementation progress, evidence or resuming work.

## Establish the current state

- Read the current request and the latest applicable task plan or decision. Extract the goal, the next acceptance condition, and the actions the user has authorized.
- Inspect the current branch, `HEAD`, staged and unstaged changes, and relevant untracked inputs. Preserve in-progress changes and identify which ones the pending task uses.
- Locate the current candidate or preview environment if it is part of acceptance. Record the checked-out commit, built artifact digest, or deployed version that actually applies.
- Identify the scope and version of each material used for a decision or finding. Use the recorded content digest when available and call out missing or unreadable inputs.

## Review the evidence

- Match each required check to a result. Verify the command or job, source revision, relevant working-tree inputs, and environment. Use the artifact digest when the requirement concerns a packaged build.
- Count a success only when the required checks ran and their results support it. Preserve explicit failures, skipped required cases, and unresolved findings. Label results from a mock, sandbox, or different target with the scope they actually cover.
- Keep an older result as background when a relevant input, requirement, or environment differs. Identify the smallest check that can provide evidence for the current condition. A green check on a branch does not establish the outcome for a different merge commit.
- For an interrupted run, look up its status and receipts before launching another. If an external effect is uncertain, identify the evidence needed to reconcile it before a retry that could duplicate it.

## Resume an existing review

- Identify the original report by its `report_id`, project or work item, candidate, and evaluated material versions. Use the explicitly referenced report in the conversation, a supplied report, or an accessible export. With only a summary, carry forward the findings whose identities and evidence are visible and list the rest as missing context.
- A display number belongs to one report. Bind a reply to a stable finding ID only when the report and mapping are unambiguous. If two reports are possible, the mapping is unavailable, or the reply has no usable report context, list it as unassigned. Preserve stable finding IDs when carrying findings forward.
- Record who replied, the source, and the version and scope the reply addresses. Keep the reply pending when its author or decision authority is unclear. Confirm whether an authorized decision still applies and whether the current material reflects it. Keep these as separate facts.
- When a candidate, material, or decision changes, check the findings and next actions that rely on it. Carry forward unaffected items with their evidence. List each affected finding and action with the changed input and the verification needed, even when a reply is still unassigned. Keep the prior conclusion as historical evidence until the affected item has current support.

## Deliver the handoff

Start with the current goal, candidate, and next executable step or specific blocker. Include work supported by evidence, required checks with their observed results, and outstanding decisions. When resuming a review, include the original report ID, carried-forward stable finding IDs, and any unassigned replies or items needing current evidence. Link to source files, reports, or run records using verified destinations. For local files, use the exact repository-relative or absolute path. When the destination is unavailable, name the source in plain text. Leave the handoff in chat unless the user requests an authorized destination. Updating formal project records requires the existing project authorization.
