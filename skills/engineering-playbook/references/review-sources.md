# Capture structured or external review material

Capture only sources in the review scope. Use the installed Playbook directory for the adapter. Create a fresh task-private scratch directory outside the target worktree and an existing subdirectory for snapshots.

```sh
python3 -B "$PLAYBOOK_DIR/scripts/prepare_review_source.py" "$AUTHORIZED_INPUT" \
  --id "$MATERIAL_ID" --source-label "$ORIGINAL_SOURCE" \
  --snapshot-root "$SNAPSHOT_DIR" --format "$FORMAT" > "$MATERIAL_RECEIPT"
```

The adapter accepts an explicit local input file. Formats include `text`, `csv`, `json`, `pdf`, and `feishu`. Omit `--supporting` for required material. Use `--version` for a known source revision. Save each capture receipt to a separate scratch file. Open the captured text and its location map before assessing it. Build the report's `materials` array by loading those JSON receipts directly and updating the review state as applicable. Copy all versions, digests and paths from the receipt as a unit.

| Format | Available evidence and locator |
| --- | --- |
| Markdown and plain text | Use the existing exact snapshot for ordinary line citations. The optional text adapter produces `text:L<n>` locators for single-line citations. |
| CSV | A normalized line per cell with a logical row and column locator such as `csv:R2C3`. The header is row 1. A multiline field remains in its original cell. |
| JSON | Normalized values have percent-encoded RFC 6901 locators such as `json:/limits/concurrency`. The root locator is `json:`. |
| PDF | When the optional local PDF reader is installed, quote extractable text under its page locator. A scanned page, unresolved visual content or unreadable page requires visible evidence or an authorized excerpt. Use partial or unreadable status as appropriate. |
| Feishu | Supply the authorized document-read JSON with DocxXML and block IDs. Cite the captured revision and output locators. They may contain a block ID or a verified table cell. Report gaps for cropped columns, embedded resources, missing anchors or incomplete read scope. |

### Feishu read

When the requester authorizes a specific Feishu document, follow the host's `lark-doc` read instructions. Use a user identity and an explicit document URL or token. Keep the JSON response in the task-private scratch directory. A full read uses the following form. Respect any narrower scope in the request with the relevant read flags.

```sh
lark-cli docs +fetch --as user --doc "$AUTHORIZED_DOC" \
  --doc-format xml --detail with-ids --format json > "$FETCH_RESPONSE"
```

Pass that response as the local input to the adapter with `--format feishu` and the original authorized link as the source label. A direct `/docx/` link is checked against the response document ID. For a Wiki alias, use `--expected-document-id` when the resolved document ID is known from an authorized lookup. Use the actual response revision and keep a section or fragment as partial. A denied or failed read yields a missing or unreadable material. The adapter never follows links or reads a cloud resource itself. Link to a specific block when the document identity and captured block ID are verified.

### Coverage and validation

- Captured material starts as `partial`. Promote its report state to `reviewed` after actually reading its required portions and only when `capture_status` is `complete`. Preserve adapter gaps and any limits observed during reading. Keep required materials that could not be read in the inventory.
- The location map binds the source label, revision and digest to the snapshot digest and has one locator per snapshot line. Use the frozen native locator in each mapped evidence row. Use more than one citation for different cells, pages or blocks. Quote the normalized text verbatim and distinguish it from the source's Markdown or visual layout.
- Read lines and locators together before writing evidence. Prefer the native locator plus exact quote for mapped evidence. The validator finds the quote within that locator. If you provide line numbers, they are snapshot positions. A CSV row number, JSON array index, or PDF page number may differ from its snapshot position. Use the receipt paths to list the pairs for an authorized snapshot.

  ```sh
  python3 -B - "$SNAPSHOT_FILE" "$LOCATOR_MAP_FILE" <<'PY'
  import json
  from pathlib import Path
  import sys

  lines = Path(sys.argv[1]).read_bytes().decode("utf-8").splitlines()
  locators = json.loads(Path(sys.argv[2]).read_bytes())["locators"]
  for number, (line, locator) in enumerate(zip(lines, locators, strict=True), 1):
      print(number, locator or "(no source locator)", line, sep="\t")
  PY
  ```

- Add `--check-source MATERIAL_ID LOCAL_PATH` to the report validator for each readable local source whose full original bytes were captured. Use the explicitly authorized path from this run. The validator hashes only the paths passed in these arguments. Changed bytes stop the verdict. Checking a saved Feishu response establishes the identity of that response. To review the current cloud revision, use an authorized read of that revision. A changed native digest or cloud revision invalidates dependent conclusions. Recapture and re-evaluate, or preserve the stale result as historical and mark the affected current items pending.
- When a format, extraction dependency or source access is unavailable, continue with the readable materials and report the gap. An authorized text excerpt can provide limited evidence without a claim that the full original was read.
