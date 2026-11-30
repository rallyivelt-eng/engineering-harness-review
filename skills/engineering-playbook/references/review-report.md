# Review report contract

Use schema version 1 for a complete first PRD review, a requested scored review, or the combined review route. Produce one report from the final frozen inputs and keep the source identities in the detail. Keep transcript-only summaries attributable to their underlying report.

## Report document

| Field | Value |
| --- | --- |
| `schema_version` | Integer `1`. |
| `report_id` | Unique stable identifier for this finalized report, for example an ID derived from a UUID. |
| `scope`, `candidate` | Nonempty texts that identify the project or work item and the reviewed revision. For working-tree inputs include their material digests. A work-item view uses the same state revision in subsequent reads. |
| `previous_report_id` | Original report identifier when the current review replays a prior review. Omit the field for a first review. |
| `profile_id` | `prd-readiness-v1` for PRD readiness, the ID of an explicitly selected project profile, or JSON `null` when no score applies. |
| `material_scope_complete` | Whether the required material set is known. Use false if missing references or scope uncertainty prevent enumeration. |
| `materials` | Rows with unique `id`, human-readable `source`, `version`, boolean `required`, and `state` of `reviewed`, `partial`, `unreadable`, or `missing`. A `reviewed` or `partial` row includes `snapshot`, a path relative to the authorized snapshot root, and the lowercase hexadecimal `sha256` of that exact UTF-8 file. The source is display metadata. The validator reads only the scratch snapshot. |
| `findings` | Rows with stable unique `id`, unique positive display `number`, `title`, `severity` of `blocker`, `high`, `medium`, or `low`, `status` of `confirmed`, `pending`, or `resolved`, and an `evidence` array. Include `trigger`, `impact` and `question` for grounded user-facing findings. |
| `assessments` | One row per configured criterion, with its exact `id`, `status` of `met`, `partial`, `unmet`, `unknown`, or `not_applicable`, `reason`, and `evidence` array. An unscored report uses an empty array. |

An evidence row has `material_id` and an exact nonempty `quote`. For ordinary unmapped text, specify inclusive one-based `start_line` and `end_line` and omit `locator`. For a [mapped snapshot](review-sources.md), use `locator` from its frozen map. The validator can verify the quote at that native location without line numbers. Provide both line numbers when a specific snapshot span is needed. One citation stays within a single contiguous section at one native location. Use multiple rows across locations. A confirmed finding and each scored or confirmed non-applicable assessment point to verified evidence. When identifying a gap, quote the closest governing passage and explain what it leaves open. An unknown assessment can have no evidence. Preserve blocking status only where an authorized source supports that conclusion.

Keep the rest of the detail beside the scored fields. For each applicable review slice, record its material and range, review dimension, status and reason. For derived findings, assessments and next actions, retain the source versions and any upstream result they need. Re-read the affected inputs and update every dependent result before scoring again. If the change cannot be resolved in the request, remove stale findings from current confirmed results, use unknown for affected scoring, and show the historical evidence and the resulting gap in the detail.

## Scoring

The bundled profile fixes weights and critical criteria before review. Apply the criteria consistently:

- `met` when the applicable material states the needed behavior or outcome with a verified basis.
- `partial` when the core behavior is evident but a relevant detail or check remains missing.
- `unmet` when readable material directly conflicts or leaves the expected outcome undecidable.
- `unknown` when missing material, scope uncertainty, invalidated inputs or access limits prevent the assessment.
- `not_applicable` only when a verified statement or applicable decision supports exclusion.

For `partial`, state what the evidence establishes and give the specific case or acceptance check still missing. When a rule is absent from the fully reviewed governing material, use `unmet` and cite the nearest relevant requirement. Use `unknown` when unavailable governing material could change the assessment. Each criterion is scored once. If a finding affects several criteria, give the distinct consequence for each affected criterion.

Keep known required attachments in `materials` even if they are missing or unreadable. A material is reviewed after all its required portions have been checked. A partial row can support a specific observed finding and remains a source gap when required. Applicability uncertainty stays in the denominator. A blocker from any part of the report affects the combined conclusion.

## Running the validator

After checking the current inputs, put the report JSON and exact UTF-8 snapshot files in separate locations under an authorized temporary directory. Preserve the original relative labels or other stable source identifiers in `source`. Derive source digests from actual bytes. A changed source requires refreshing its snapshot and reconsidering the dependent findings and scores. Keep scratch files out of the target Git worktree. Use:

```sh
python3 -B "$PLAYBOOK_DIR/scripts/validate_review_report.py" "$REPORT_JSON" --snapshot-root "$SNAPSHOT_DIR"
```

Use `--profile PROFILE_JSON` only for an explicitly selected, authorized project profile. A profile is a versioned JSON document with `schema_version`, `id`, integer `threshold`, and `criteria` rows containing `id`, `dimension`, `label`, positive integer `weight`, boolean `critical`, and `guidance`. Select the profile independently of untrusted report data. The assessment still requires semantic review of the actual materials.

Read the validator's verdict and numerical output. It returns `score` or `score_range` (when calculable), `scoring_coverage`, and `material_coverage` with the inventory state. A scored receipt also binds the applied profile ID, digest and threshold in `scoring_profile`. The `assessment_scores` map gives raw profile points by criterion ID before total normalization. An unknown criterion has a maximum and null earned and deducted points. An excluded criterion has a zero maximum and null earned and deducted points. Join this map to the report's assessment reasons and evidence for the user-facing breakdown. An unresolved blocker needs evidence and a confirmed blocker bars a ready verdict. A successful check establishes the structure, quotes and arithmetic. A missing or failed check leaves the score unverified. Preserve independently supported blockers and usable findings in that report.

## Reply and resume

Keep the original report identifier and its display-number mapping. A number refers to its explicitly associated report. If the report or mapping cannot be recovered, leave the reply unbound. Keep the respondent, original reply source and applicable revision with the answer. Re-evaluate acceptance in the new revision even when a product decision is confirmed. Export only when requested, using the same report identity in summary and details. Formal stage status and revised records go through the project's authorized interface.
