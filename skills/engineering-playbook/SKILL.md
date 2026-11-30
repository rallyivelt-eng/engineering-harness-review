---
name: engineering-playbook
description: Route an explicitly requested engineering work item through the necessary requirements, design, verification, or handoff steps. Use when asked to apply the engineering playbook, check a stage, or combine specific engineering duties on a project.
---

# Engineering Playbook

- Read the project entry named by the user, or `ENGINEERING.md` when present. Recover the current goal, applicable stage, authority, candidate and missing evidence from the project's source materials.
- Read [the routing table](references/routes.md) to select the smallest set of duties needed. For each selected duty, open only `skills/<id>/SKILL.md` from the project, or the matching installed Skill in `.agents/skills/`. An unneeded duty requires no body or reference reads.
- For a complete first PRD review, a requested scored review, or a combined document review and handoff, use [the review workflow](references/review-workflow.md). A first PRD review includes readiness scoring by default. Respect an explicitly narrower request such as findings-only or replay of selected earlier findings. Keep temporary validation paths internal and deliver the report in chat unless an export is requested.
- Run independent duties separately. For a dependent duty, carry forward the relevant requirement or check IDs, candidate identity, and the earlier duty's concrete result or artifact reference. Keep each duty's acceptance judgment attributable to its own evidence.
- Follow the user's execution scope and the project's designated verification entry. If a required Skill or authority is unavailable, use the project's applicable template or report the resulting gap.
- For other requests, return each selected duty's output, any remaining evidence gap, and the next executable action. Include a current stage and basis when the project's authorized state establishes them. Record formal decisions through the project's authorized interface when requested.
