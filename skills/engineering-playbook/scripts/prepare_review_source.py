"""Freeze one authorized local source as a review snapshot and source map."""

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import tempfile
from urllib.parse import quote


MAX_SOURCE_BYTES = 16 * 1024 * 1024
MAX_SNAPSHOT_BYTES = 8 * 1024 * 1024
MAX_LOCATOR_BYTES = 8 * 1024 * 1024
MAX_SNAPSHOT_LINES = 50_000
MAX_PDF_PAGES = 500
SAFE_ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}")
DOCX_LINK = re.compile(r"https?://[^\s/?#]+/docx/([a-zA-Z0-9_-]+)(?:[/?#].*)?")


class JsonNumber(str):
    """Retain the source spelling of a JSON number, including its precision."""


def json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def json_literal(value):
    if isinstance(value, JsonNumber):
        return value
    literal = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    for separator in ("\u0085", "\u2028", "\u2029"):
        literal = literal.replace(separator, f"\\u{ord(separator):04x}")
    return literal.encode("utf-8", errors="backslashreplace").decode("utf-8")


def escaped_pointer(token):
    return token.replace("~", "~0").replace("/", "~1")


def json_lines(value, pointer=""):
    if isinstance(value, dict) and value:
        for key, child in value.items():
            yield from json_lines(child, f"{pointer}/{escaped_pointer(key)}")
    elif isinstance(value, list) and value:
        for index, child in enumerate(value):
            yield from json_lines(child, f"{pointer}/{index}")
    else:
        yield json_literal(value) + "\n", "json:" + quote(pointer, safe="/~")


def csv_lines(text):
    for row_index, row in enumerate(csv.reader(io.StringIO(text, newline=""), strict=True), 1):
        for column, cell in enumerate(row, 1):
            yield json_literal(cell) + "\n", f"csv:R{row_index}C{column}"


def bounded_lines(lines):
    pieces = []
    locators = []
    size = 0
    locator_size = 0
    truncated = False
    for line, locator in lines:
        size += len(line.encode("utf-8"))
        locator_size += len(json.dumps(locator, ensure_ascii=True)) + 1
        if (size > MAX_SNAPSHOT_BYTES or locator_size > MAX_LOCATOR_BYTES
                or len(locators) == MAX_SNAPSHOT_LINES):
            truncated = True
            break
        pieces.append(line)
        locators.append(locator)
    return "".join(pieces), locators, truncated


def decode_pdf(raw):
    try:
        from pypdf import PdfReader
        from pypdf.errors import PdfReadError
    except ImportError:
        return None, [], "unreadable", None, "PDF text extraction requires optional pypdf."

    gaps = []
    unreadable_page = (PdfReadError, ValueError, TypeError, KeyError, IndexError, NotImplementedError, RecursionError)

    def page_lines(reader, page_count):
        for index in range(min(page_count, MAX_PDF_PAGES)):
            page_number = index + 1
            try:
                page = reader.pages[index]
                lines = (page.extract_text() or "").splitlines()
                has_images = bool(len(page.images))
            except unreadable_page:
                gaps.append(f"page {page_number} could not be fully extracted")
                continue
            if not any(line.strip() for line in lines):
                gaps.append(f"page {page_number} has no extractable text")
                continue
            if has_images:
                gaps.append(f"page {page_number} contains images that need separate review")
            for line in lines:
                yield line + "\n", f"pdf:page-{page_number}"

    try:
        with PdfReader(io.BytesIO(raw), strict=True) as reader:
            if reader.is_encrypted:
                return None, [], "unreadable", None, "Encrypted PDF needs authorized extracted text."
            page_count = len(reader.pages)
            text, locators, truncated = bounded_lines(page_lines(reader, page_count))
    except unreadable_page:
        return None, [], "unreadable", None, "PDF metadata or page tree could not be read."
    if page_count > MAX_PDF_PAGES or truncated:
        gaps.append("PDF extraction exceeds the snapshot limit")
    reason = ". ".join(gaps) + "." if gaps else None
    if not text:
        return None, [], "unreadable", None, reason or "PDF has no extractable text."
    return text, locators, "partial" if gaps else "complete", None, reason


def decode(raw, source_format, expected_document_id=None):
    if source_format == "pdf":
        return decode_pdf(raw)
    if source_format == "feishu":
        from review_feishu import decode_feishu

        return decode_feishu(raw, expected_document_id=expected_document_id)
    if source_format == "text":
        lines = ((line, f"text:L{index}") for index, line in
                 enumerate(raw.decode("utf-8").splitlines(keepends=True), 1))
    elif source_format == "csv":
        lines = csv_lines(raw.decode("utf-8-sig"))
    else:
        value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=json_object,
                           parse_int=JsonNumber, parse_float=JsonNumber, parse_constant=reject_constant)
        lines = json_lines(value)
    text, locators, truncated = bounded_lines(lines)
    return text, locators, "partial" if truncated else "complete", None, (
        "Capture exceeds the snapshot limit." if truncated else None
    )


def read_source(path):
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("Input must be a regular file.")
        data = stream.read(MAX_SOURCE_BYTES + 1)
    if len(data) > MAX_SOURCE_BYTES:
        raise ValueError("Source exceeds the capture size limit.")
    return data


def write_private_file(root, prefix, suffix, data):
    output = tempfile.NamedTemporaryFile(dir=root, prefix=prefix, suffix=suffix, delete=False)
    path = Path(output.name)
    try:
        with output:
            output.write(data)
    except OSError:
        path.unlink(missing_ok=True)
        raise
    return path


def write_capture(snapshot_root, item, payload, locators, capture_status):
    digest = hashlib.sha256(payload).hexdigest()
    sidecar = json.dumps({
        "schema_version": 1,
        "snapshot_sha256": digest,
        "source_sha256": item["source_sha256"],
        "source_version": item["version"],
        "source_label": item["source"],
        "capture_status": capture_status,
        "locators": locators,
    }, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
    prefix = f"{item['id']}-"
    snapshot = write_private_file(snapshot_root, prefix, ".txt", payload)
    try:
        locator_map = write_private_file(snapshot_root, prefix, ".locators.json", sidecar)
    except OSError:
        snapshot.unlink()
        raise
    return {
        "snapshot": snapshot.name,
        "sha256": digest,
        "locator_map": locator_map.name,
        "locator_sha256": hashlib.sha256(sidecar).hexdigest(),
        "capture_status": capture_status,
    }


def capture(args, snapshot_root):
    item = {"id": args.id, "source": args.source_label, "version": args.version or "unknown",
            "required": not args.supporting, "state": "unreadable"}
    try:
        raw = read_source(args.input)
    except FileNotFoundError:
        return dict(item, state="missing", reason="Source file not found.")
    except PermissionError:
        return dict(item, reason="Source file cannot be opened with current permissions.")
    except (OSError, ValueError) as error:
        return dict(item, reason=str(error))

    source_digest = hashlib.sha256(raw).hexdigest()
    item["source_sha256"] = source_digest
    if args.format != "feishu":
        item["version"] = args.version or f"sha256:{source_digest}"
    try:
        text, locators, status, version, reason = decode(raw, args.format, args.expected_document_id)
    except (ValueError, csv.Error, ImportError, RecursionError) as error:
        return dict(item, reason=f"Source format could not be captured: {error}")

    if version is not None:
        item["version"] = version
        if args.version and args.version != version:
            return dict(item, reason="Captured revision does not match the requested source revision.")
    if not text or not text.strip() or status == "unreadable":
        return dict(item, reason=reason or "Source has no capturable text.")
    lines = text.splitlines(keepends=True)
    if len(lines) != len(locators):
        return dict(item, reason="Source locator count does not match snapshot lines.")
    text, locators, truncated = bounded_lines(zip(lines, locators))
    if not text.strip():
        return dict(item, reason="No text fits within the snapshot limit.")
    if truncated:
        status = "partial"
        reason = "Capture exceeds the snapshot limit."
    item.update(state="partial")
    item.update(write_capture(snapshot_root, item, text.encode("utf-8"), locators, status))
    if reason:
        item["reason"] = reason
    return item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--id", required=True)
    parser.add_argument("--source-label", required=True)
    parser.add_argument("--snapshot-root", required=True, type=Path)
    parser.add_argument("--format", required=True, choices=("text", "csv", "json", "pdf", "feishu"))
    parser.add_argument("--version")
    parser.add_argument("--expected-document-id", help="expected identity for a Feishu response with a known docx ID")
    parser.add_argument("--supporting", action="store_true")
    args = parser.parse_args()
    if not SAFE_ID.fullmatch(args.id):
        parser.error("id must be a safe file identifier")
    if not args.source_label.strip() or (args.version is not None and not args.version.strip()):
        parser.error("source label and any supplied version must be nonempty")
    if args.expected_document_id is not None and (
        args.format != "feishu" or not re.fullmatch(r"[a-zA-Z0-9_-]+", args.expected_document_id)
    ):
        parser.error("--expected-document-id requires a valid Feishu document ID and --format feishu")
    if args.format == "feishu" and (direct_link := DOCX_LINK.fullmatch(args.source_label)):
        if args.expected_document_id not in (None, direct_link[1]):
            parser.error("--expected-document-id disagrees with the direct docx source link")
        args.expected_document_id = direct_link[1]
    try:
        snapshot_root = args.snapshot_root.resolve(strict=True)
        if not snapshot_root.is_dir():
            parser.error("snapshot root must be an existing directory")
        result = capture(args, snapshot_root)
    except OSError as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
