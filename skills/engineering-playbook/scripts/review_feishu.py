"""Normalize a saved Feishu DocxXML fetch response without accessing the network."""

from collections import Counter
import json
import re
import xml.etree.ElementTree as ET


BLOCK_ID = re.compile(r"[a-zA-Z0-9_-]+")
UNSAFE_XML = re.compile(r"<!\s*(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)
INLINE = {"a", "b", "code", "del", "em", "i", "latex", "span", "strong", "sub", "sup", "time", "u"}
CONTAINERS = {"blockquote", "callout", "checkbox", "column", "grid", "li", "ol", "p", "pre", "title", "ul",
              *(f"h{level}" for level in range(1, 10))}
EMBEDDED = {"bitable", "bookmark", "chat_card", "cite", "figure", "html5-block", "img",
            "sheet", "source", "sub-page-list", "synced_reference", "task", "vc-transcribe-tab", "whiteboard"}
TABLE_SECTIONS = {"thead", "tbody", "tfoot"}
TABLE_CELLS = {"td", "th"}


def unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON field")
        result[key] = value
    return result


def reject_json_constant(_value):
    raise ValueError("not a finite JSON number")


def unreadable(reason, revision=None):
    return None, [], "unreadable", revision, reason


def table_coordinates(rows):
    """Return source grid positions, accounting for spans from earlier rows."""
    occupied = []
    positions = {}
    for row_number, row in enumerate(rows, start=1):
        occupied = [span for span in occupied if span[2] >= row_number]
        column = 1
        for cell in row:
            try:
                width = int(cell.get("colspan", "1"))
                height = int(cell.get("rowspan", "1"))
            except ValueError:
                return {}
            if width < 1 or height < 1 or row_number + height - 1 > len(rows):
                return {}
            while end := next((end for start, end, _ in occupied if start <= column <= end), None):
                column = end + 1
            end_column = column + width - 1
            if any(column <= end and start <= end_column for start, end, _ in occupied):
                return {}
            positions[cell] = f"r{row_number}c{column}"
            if height > 1:
                occupied.append((column, end_column, row_number + height - 1))
            column = end_column + 1
    return positions


def table_rows(node):
    """Resolve rows only when the table's original structure is available."""
    row_nodes = []
    if (node.text or "").strip():
        return None
    for child in node:
        if (child.tail or "").strip():
            return None
        if child.tag == "tr":
            row_nodes.append(child)
        elif child.tag in TABLE_SECTIONS:
            if (child.text or "").strip() or any(
                row.tag != "tr" or (row.tail or "").strip() for row in child
            ):
                return None
            row_nodes.extend(child)
        elif child.tag not in {"colgroup", "col"}:
            return None
    if any((row.text or "").strip() or any(
        cell.tag not in TABLE_CELLS or (cell.tail or "").strip() for cell in row
    ) for row in row_nodes):
        return None
    return [list(row) for row in row_nodes]


class DocxText:
    def __init__(self, root):
        self.ids = Counter(node.get("id") for node in root.iter() if node.get("id"))
        self.lines = []
        self.locators = []
        self.gaps = set()

    def anchor(self, raw_id):
        if raw_id and BLOCK_ID.fullmatch(raw_id) and self.ids[raw_id] <= 1:
            return f"block:{raw_id}"
        return None

    def add_text(self, parts, locator):
        for line in "".join(parts).splitlines():
            if not line.strip():
                continue
            self.lines.append(line)
            self.locators.append(locator)
            if not locator:
                self.gaps.add("some text has no unique block ID")

    def inline_text(self, node):
        parts = [node.text or ""]
        for child in node:
            if child.tag in INLINE:
                parts.append(self.inline_text(child))
            else:
                if child.tag != "br":
                    self.gaps.add("some embedded or unsupported content was not captured")
                parts.append("\n")
            parts.append(child.tail or "")
        return "".join(parts)

    def contents(self, node, locator, *, cell=None, excerpt=False):
        parts = [node.text or ""]
        for child in node:
            if child.tag in INLINE:
                parts.append(self.inline_text(child))
            elif child.tag == "br":
                parts.append("\n")
            else:
                self.add_text(parts, locator)
                parts.clear()
                self.walk(child, locator, cell=cell, excerpt=excerpt)
            parts.append(child.tail or "")
        self.add_text(parts, locator)

    def table(self, node, anchor, own_anchor, *, excerpt):
        rows = table_rows(node)
        if rows is None:
            self.gaps.add("some embedded or unsupported content was not captured")
            self.contents(node, anchor, excerpt=True)
            return
        positions = table_coordinates(rows) if own_anchor and not excerpt else {}
        if not positions and rows and not excerpt:
            self.gaps.add("some table cells lack a reliable source position")
        for row in rows:
            for cell in row:
                coordinate = f"{own_anchor}/{positions[cell]}" if cell in positions else None
                self.walk(cell, anchor, cell=coordinate, excerpt=excerpt)

    def walk(self, node, anchor=None, *, cell=None, excerpt=False):
        tag = node.tag
        own_anchor = self.anchor(node.get("id"))
        locator = cell or own_anchor or anchor
        if tag in {"review-document", "fragment", "excerpt"}:
            if tag != "review-document":
                self.gaps.add("fetch scope was limited")
            if tag == "excerpt":
                locator = self.anchor(node.get("top-block-id")) or locator
            self.contents(node, locator, cell=cell, excerpt=excerpt or tag == "excerpt")
        elif tag == "table":
            self.table(node, locator, own_anchor, excerpt=excerpt)
        elif tag in EMBEDDED:
            self.gaps.add("some embedded or unsupported content was not captured")
        elif tag not in {"hr", "colgroup", "col"}:
            if tag not in CONTAINERS | TABLE_CELLS:
                self.gaps.add("some embedded or unsupported content was not captured")
            self.contents(node, locator, cell=cell, excerpt=excerpt)


def decode_feishu(
    raw: bytes, *, expected_document_id: str | None = None
) -> tuple[str | None, list[str | None], str, str | None, str | None]:
    """Return locally rendered text, per-line locators, coverage, revision and a gap reason."""
    try:
        response = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_json_object,
                              parse_constant=reject_json_constant)
    except (ValueError, RecursionError):
        return unreadable("invalid Feishu JSON fetch response")
    if not isinstance(response, dict):
        return unreadable("invalid Feishu JSON fetch response")
    if response.get("ok") is not True:
        return unreadable("Feishu fetch was rejected or did not report success")
    data = response.get("data")
    document = data.get("document") if isinstance(data, dict) else None
    if not isinstance(document, dict):
        return unreadable("Feishu fetch has no document")
    identity = document.get("document_id")
    if expected_document_id is not None and identity != expected_document_id:
        return unreadable("Feishu document identity does not match the expected source")

    raw_revision = document.get("revision_id")
    revision = raw_revision if isinstance(raw_revision, str) else str(raw_revision) if type(raw_revision) is int else ""
    revision = revision if re.fullmatch(r"[1-9][0-9]*", revision) else None
    content = document.get("content")
    if not isinstance(content, str) or not content.strip():
        return unreadable("Feishu fetch has no document text", revision)
    if UNSAFE_XML.search(content):
        return unreadable("unsafe DocxXML document or entity declaration", revision)
    try:
        # DocxXML can contain several adjacent top-level blocks.
        root = ET.fromstring(f"<review-document>{content}</review-document>")
        captured = DocxText(root)
        captured.walk(root)
    except (ET.ParseError, RecursionError, UnicodeError):
        return unreadable("invalid or excessively nested Feishu DocxXML", revision)
    if not captured.lines:
        return unreadable("Feishu fetch contains no reviewable text", revision)

    if not revision:
        captured.gaps.add("document revision is unavailable")
    if not isinstance(identity, str) or not identity.strip():
        captured.gaps.add("document identity is unavailable")
    if any(envelope.get(key) is True for envelope in (response, data, document)
           for key in ("has_more", "partial", "truncated")):
        captured.gaps.add("fetch scope was limited or truncated")
    reason = ". ".join(sorted(captured.gaps)) or None
    return "\n".join(captured.lines) + "\n", captured.locators, "partial" if reason else "complete", revision, reason
